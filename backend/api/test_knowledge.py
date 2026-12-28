from collections import Counter
import json
from unittest.mock import patch
import uuid

import numpy as np
from django.core.cache import cache
from django.test import override_settings
from rest_framework.test import APITransactionTestCase

from . import mentor
from .knowledge import citations, chunks, embeddings, grounding, indexing, retrieval, sources, storage
from .mentor_context import context, cost
from .mentor_tokens import estimate, input_limit
from .models import (AIConversation, AIMessageSource, Chapter, KnowledgeDocument,
                     KnowledgeChunk, KnowledgeIndexRun, Lesson, User)


class KnowledgeTests(APITransactionTestCase):
    def setUp(self):
        cache.clear()
        storage.snapshot.cache_clear()
        self.owner=User.objects.create(username="knowledge",email="knowledge@example.org")
        self.client.force_authenticate(self.owner)
        self.chat=AIConversation.objects.create(user=self.owner)
        self.url=f"/api/ai/conversations/{self.chat.pk}/"
        self.chapter=Chapter.objects.create(module="searching",slug="binary-search",title="Binary Search",position=1)
        self.lesson=Lesson.objects.create(chapter=self.chapter,title="Binary Search Algorithm",
            slug="binary-search-algorithm",position=1,minutes=0,
            content={"theory":"Search a sorted array", "examples":[{"code":"print( 42 )"},{"code":"print(1)"}]},
            problems=[dict(id="example",title="Find",statement="Find the first item",solution="print(42)",
                           tests=[dict(input="private")],sample=dict(input="shown",output="ok"))],
            questions=[{"answer":"private answer"}])
        self.doc=sources.lesson_document(self.lesson,{"print(42)"},Counter())
        self.addCleanup(storage.snapshot.cache_clear)

    def index(self):
        with patch.object(indexing,"expected_sources",return_value={self.doc.source}):
            return self.publish()

    def publish(self):
        def vectors(texts):
            return np.tile([1.]+[0.]*383,(len(texts),1))
        with patch.object(indexing,"documents",return_value=[self.doc]),patch.object(indexing,"encode",side_effect=vectors) as encode:
            indexing.index(lambda line:None)
        return encode.call_count

    def test_allowlist_and_composite_keys(self):
        self.chapter.module="searching-v1"
        self.chapter.save()
        with patch.object(sources,"MODULES",{"searching":"Searching"}):
            with self.assertRaises(ValueError):
                list(sources.documents(Counter()))
            self.chapter.module="searching"
            self.chapter.save()
            self.lesson.pk=None
            self.lesson.slug="other"
            self.lesson.position=2
            self.lesson.save()
            stats=Counter()
            docs=list(sources.documents(stats))
        self.assertEqual(stats["solution_examples_excluded"],2)
        text=str([d.sections for d in docs])
        self.assertNotIn("private",text)
        self.assertNotIn("print( 42 )",text)
        self.assertIn("shown",text)
        self.assertIn("print(1)",text)
        tasks=[d for d in docs if d.kind=="problem"]
        self.assertEqual(len({d.source for d in tasks}),2)
        self.assertTrue(all(d.url().startswith("/learn/searching/") for d in tasks))
        self.assertFalse(sources.route("practice","practice/example"))

    def test_token_limits_and_prefixes(self):
        self.doc.add("algorithm","Steps",("A sentence. "*1000)+"final value")
        rows=list(chunks.chunks(self.doc,Counter()))
        self.assertTrue(all(chunks.count(p["text"])<=512 for p in rows))
        self.assertIn("final value",rows[-1]["text"])
        with patch.object(embeddings,"encoder") as factory:
            factory.return_value.encode.return_value=np.array([[1.]+[0.]*383])
            for query,prefix in [(True,"query: "),(False,"passage: ")]:
                embeddings.encode(["BFS"],query=query)
                self.assertEqual(factory.return_value.encode.call_args.args[0],[prefix+"BFS"])
            with self.assertRaises(ValueError):
                embeddings.encode(["hello "*1000])

    def test_incremental_and_failed_publish(self):
        self.assertEqual(self.index(),1)
        self.assertEqual(self.index(),0)
        with self.assertRaisesRegex(ValueError,"Incomplete"):
            self.publish()
        self.doc.add("algorithm","Halve","Compare the midpoint first.")
        with patch.object(indexing,"documents",return_value=[self.doc]),patch.object(indexing,"encode",side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                indexing.index(lambda line:None)
        self.assertEqual(KnowledgeIndexRun.objects.last().status,"failed")
        self.assertEqual(KnowledgeChunk.objects.filter(active=True).count(),2)
        self.assertEqual(self.index(),1)
        self.assertEqual(KnowledgeChunk.objects.filter(active=True).count(),3)
        self.doc.sections.pop()
        self.index()
        self.assertEqual(KnowledgeChunk.objects.filter(active=False).count(),1)

    @patch("api.knowledge.embeddings.encode",return_value=np.array([[1.]+[0.]*383],dtype=np.float32))
    def test_hybrid_persistence_and_isolation(self,_):
        self.index()
        self.assertTrue(storage.keyword(["binary"]))
        self.assertEqual(retrieval.search("Explain Binary Search")[0][1],self.doc.source)
        with patch("api.mentor.stream",return_value=["Use the middle [S1] [S99] [bad](/learn/fake)"]):
            result=self.client.post(self.url+"send/",dict(message="Explain Binary Search",requestId=str(uuid.uuid4())),format="json")
            events=[json.loads(b) for b in result.streaming_content]
        link=AIMessageSource.objects.get()
        self.assertEqual(events[-1]["sources"][0]["route"],self.doc.url())
        self.assertNotIn("S99",link.message.content)
        self.assertNotIn("/learn/fake",link.message.content)
        self.assertEqual(self.client.get(self.url).json()["items"][-1]["sources"][0]["label"],"S1")
        link.route="//untrusted.invalid"
        self.assertFalse(citations.verified(link))
        KnowledgeDocument.objects.update(active=False)
        self.assertEqual(self.client.get(self.url).json()["items"][-1]["sources"],[])
        self.client.force_authenticate(User.objects.create(username="another",email="another@example.org"))
        self.assertEqual(self.client.get(self.url).status_code,404)

    @override_settings(AI_INPUT_TOKENS=1550,KNOWLEDGE_TOKENS=400)
    def test_budget_fallback_and_followup(self):
        self.assertEqual(citations.sanitize("See /learn/fake [S999]",set()).strip(),"See")
        self.index()
        prompt=self.chat.messages.create(role="user",content="Explain Binary Search")
        self.chat.messages.create(role="assistant",content="Use the midpoint.",prompt=prompt)
        next_turn=self.chat.messages.create(role="user",content="Give me its code.")
        row=KnowledgeChunk.objects.first()
        with patch.object(retrieval,"search",return_value=[(row.pk,self.doc.source,row.text)]) as search:
            meta={}
            turns=context(next_turn,meta)
            self.assertIn("Binary Search",search.call_args.args[0])
            self.assertTrue(meta["_references"])
            self.assertEqual(str(turns).count(next_turn.content),1)
            self.assertLessEqual(cost(turns)+estimate(mentor.SYSTEM)+16,input_limit())
        with patch.object(retrieval,"search",side_effect=RuntimeError):
            self.assertEqual(context(prompt,{}),[("user",prompt.content)])
        with patch.object(retrieval,"search") as search:
            for q in ("Hello","How are you?","Thank you","How many coding problems have I solved?"):
                context(self.chat.messages.create(role="user",content=q),{})
            search.assert_not_called()

    def test_keyword_and_onnx_fallback_use_public_index_without_vectors(self):
        self.index()
        with override_settings(KNOWLEDGE_PROVIDER="keyword-only"), patch.object(embeddings, "encode") as encode:
            hits = retrieval.search("Explain Binary Search")
            self.assertEqual(hits[0][1], self.doc.source)
            self.assertIsNone(storage.current()[1])
            encode.assert_not_called()
            with self.assertRaises(ValueError):
                indexing.index(print)
        with override_settings(KNOWLEDGE_PROVIDER="onnx-e5"), patch.object(
            embeddings, "_session", side_effect=FileNotFoundError("private path")
        ), self.assertLogs(retrieval.__name__, level="WARNING") as logs:
            self.assertEqual(retrieval.search("Explain Binary Search"), hits)
            self.assertNotIn("private path", str(logs.output))

    def test_snapshot_refreshes_after_publish(self):
        self.index()
        old, matrix = storage.current(True)
        self.assertEqual(matrix.dtype, np.float32)
        self.assertFalse(matrix.flags.writeable)
        self.doc.add("algorithm", "Halve", "Compare the midpoint first.")
        self.index()
        new, matrix = storage.current(True)
        self.assertGreater(len(new), len(old))
        self.assertEqual(matrix.shape, (len(new), 384))
