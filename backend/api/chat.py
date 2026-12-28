import json
from datetime import timedelta
from django.db import transaction
from django.http import StreamingHttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from . import mentor, learning_memory, mentor_intent, account_answers
from .mentor_context import context
from .knowledge import citations
from .agent import activities, routing, workflow
from .models import AIConversation, AIMessage, AIConversationSummary

PAGE = 30


def conversation(request, pk, lock=False):
    rows = AIConversation.objects.filter(user=request.user)
    return get_object_or_404(rows.select_for_update() if lock else rows, pk=pk)


def summary(chat):
    return dict(id=str(chat.pk), title=chat.title, updated=chat.updated)


def message(row):
    return dict(cards=[activities.serialize(card) for card in row.cards.all()] if row.role=="assistant" else [],sources=citations.public(row.sources.all()) if row.role=="assistant" else [],id=row.id, role=row.role, content=row.content, created=row.created,
                status=row.status, requestId=str(row.request_id), prompt=None if row.model=='memory' else row.prompt_id)


def number(request, name, default):
    value = request.query_params.get(name)
    if value is None:
        return default
    return serializers.IntegerField(min_value=0, max_value=2**63-1).run_validation(value)


class Conversations(APIView):
    def get(self, request):
        start = number(request, "offset", 0)
        rows = AIConversation.objects.filter(user=request.user)
        search = request.query_params.get("search", "").strip()[:120]
        if search:
            rows = rows.filter(title__icontains=search)
        page = list(rows.order_by("-updated", "-id")[start:start+PAGE+1])
        return Response(dict(items=[summary(c) for c in page[:PAGE]], more=len(page)>PAGE))

    def post(self, request):
        return Response(summary(AIConversation.objects.create(user=request.user)), status=201)


class Conversation(APIView):
    def get(self, request, pk):
        chat = conversation(request, pk)
        rows = chat.messages.prefetch_related("sources__document__lesson__chapter","cards__quiz").order_by("-id")
        before = number(request, "before", None)
        if before is not None:
            rows = rows.filter(id__lt=before)
        page = list(rows[:PAGE+1])
        return Response(dict(chat=summary(chat), items=[message(m) for m in reversed(page[:PAGE])],
                             more=len(page)>PAGE))

    @transaction.atomic
    def patch(self, request, pk):
        chat = conversation(request, pk, True)
        chat.title = serializers.CharField(max_length=120).run_validation(request.data.get("title"))
        chat.save(update_fields=["title", "updated"])
        return Response(summary(chat))

    @transaction.atomic
    def delete(self, request, pk):
        chat = conversation(request, pk, True)
        chat.delete()
        return Response(dict(deleted=True))


class Control(APIView):
    @transaction.atomic
    def post(self, request, pk, action):
        chat = conversation(request, pk, True)
        if action == "clear":
            AIConversationSummary.objects.filter(conversation=chat).delete()
            chat.messages.all().delete()
            chat.title = "New chat"
            chat.save(update_fields=["title", "updated"])
        else:
            rid = serializers.UUIDField().run_validation(request.data.get("requestId"))
            chat.messages.filter(status="pending", request_id=rid).update(status="stopped")
        return Response(summary(chat))


def event(**values):
    return json.dumps(values, ensure_ascii=False) + "\n"


def generate(answer, route):
    text, metadata = "", {}
    pending = AIMessage.objects.filter(pk=answer.pk, status="pending")
    try:
        yield event(start=answer.pk)
        if routing.tools(answer.prompt.content,route):
            yield from workflow.stream(answer,route)
            return
        if route.kind in ("USER_PROFILE","LEARNING_PROGRESS","LEARNING_RECOMMENDATION","CLARIFY") and route.field!="analysis":
            reply,refs=account_answers.answer(answer.prompt,route)
            metadata["model"]="account:"+route.field
            pieces=[reply]
        else:
            turns=context(answer.prompt,metadata,route)
            refs=metadata.pop("_references",[])
            pieces=mentor.stream(turns, metadata)
        for piece in pieces:
            if not pending.exists():
                return
            text += piece
            yield event(delta=piece)
        if not text.strip():
            raise mentor.TutorError("Gemini returned an empty reply. Please retry.")
        with transaction.atomic():
            if not pending.select_for_update().exists():
                return
            text,links=citations.attach(answer,refs,text)
            if not pending.update(content=text, status="complete", **metadata):
                return
            AIConversation.objects.filter(pk=answer.conversation_id).update(updated=timezone.now())
        yield event(done=True,sources=links) if links else event(done=True)
    except InterruptedError:
        if not pending.exists():
            return
        pending.update(status="failed",content=text,**metadata)
        yield event(error="The activity was interrupted. Please retry.")
    except Exception as exc:
        pending.update(status="failed", content=text, **metadata)
        yield event(error=str(mentor.failure(exc)))
    finally:
        pending.update(status="stopped", content=text, **metadata)
        AIMessage.objects.filter(pk=answer.pk, status="stopped", content="").update(content=text)


class Send(APIView):
    throttle_scope = "ai"

    @transaction.atomic
    def post(self, request, pk, action):
        chat = conversation(request, pk, True)
        if not isinstance(request.data, dict):
            raise serializers.ValidationError()
        rid = serializers.UUIDField().run_validation(request.data.get("requestId"))
        chat.messages.filter(status="pending", created__lt=timezone.now()-timedelta(minutes=5)).update(status="failed")
        existing = chat.messages.filter(request_id=rid, role="assistant").first()
        if existing and existing.status == "complete":
            return StreamingHttpResponse([event(delta=existing.content),event(done=True,sources=citations.public(existing.sources.all()))],
                                         content_type="application/x-ndjson")
        if chat.messages.filter(status="pending").exists():
            return Response({"detail":"A reply is already in progress."}, status=409)
        latest = chat.messages.order_by("-id").first()
        if existing:
            if existing != latest:
                return Response({"detail":"This turn has been superseded."},status=409)
            answer = existing
            answer.status, answer.content = "pending", ""
            answer.save(update_fields=["status","content"])
        else:
            if action == "regenerate":
                prompt = chat.messages.filter(role="user").order_by("-id").first()
                if not prompt or request.data.get("prompt") != prompt.pk:
                    raise serializers.ValidationError("Select the latest question.")
                prior=prompt.responses.filter(cards__isnull=False,status="complete").first()
                if prior:
                    return StreamingHttpResponse([event(delta=prior.content),event(done=True)],
                                                 content_type="application/x-ndjson")
                if prompt.responses.filter(model="memory").exists():
                    raise serializers.ValidationError("Memory changes cannot be regenerated.")
                AIConversationSummary.objects.filter(conversation=chat,last_message_id__gte=prompt.id).delete()
            else:
                text = serializers.CharField(max_length=12000).run_validation(request.data.get("message"))
                if latest is None and chat.title == "New chat":
                    chat.title = " ".join(text.split())[:80]
                prompt = chat.messages.create(role="user", content=text, request_id=rid)
            answer = chat.messages.create(role="assistant", status="pending", prompt=prompt, request_id=rid)
        chat.save(update_fields=["title","updated"])
        route=mentor_intent.classify(answer.prompt)
        if (latest and latest.model=="agent:interview-details" and len(answer.prompt.content)<90
                and routing.topic_of(answer.prompt.content) and not routing.tools(answer.prompt.content,route)
                and route.kind not in ("MEMORY_OPERATION","USER_PROFILE","LEARNING_PROGRESS")):
            route=mentor_intent.Route("INTERVIEW_DETAILS")
        if action == "send":
            intent = route.operation
            if intent:
                answer.content = learning_memory.operate(request.user.pk,answer.prompt.content,intent)
                answer.status, answer.model = "complete", "memory"
                answer.save(update_fields=["status","content","model"])
                return StreamingHttpResponse([event(delta=answer.content),event(done=True)],
                    content_type="application/x-ndjson",headers={"Cache-Control":"no-store"})
        return StreamingHttpResponse(generate(answer,route), content_type="application/x-ndjson",
                                     headers={"Cache-Control":"no-store","X-Accel-Buffering":"no"})
