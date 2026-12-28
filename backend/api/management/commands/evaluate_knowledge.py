from django.conf import settings
import statistics
from collections import defaultdict
from time import perf_counter
from django.core.management.base import BaseCommand,CommandError
from api.knowledge.benchmark import CASES
from api.knowledge import retrieval,storage
from api.learning_memory import parse
from api.student_snapshot import INTENT


class Command(BaseCommand):
    help="Run local retrieval checks without Gemini or student data."

    def handle(self,**opts):
        records,_=storage.current()
        keys={r[0] for r in records.values()}
        cases=[]
        for line in CASES.splitlines():
            lang,q,targets,*prior=line.split("|")
            expected=set(targets.split())
            if q=="Give me easy problems on arrays":
                expected.update(r[0] for r in records.values() if r[4]=="Easy" and (
                    r[2]=="problem" and r[3]=="arrays" or r[2]=="practice" and "Arrays" in r[6]))
            if expected-keys:
                raise CommandError(str(expected-keys))
            query="" if parse(q) or INTENT.search(q) else retrieval.resolve(q,[("user",p) for p in prior])
            cases.append((lang,q,expected,query))
        provider = settings.KNOWLEDGE_PROVIDER
        self.stdout.write(f"Provider: {provider}")
        modes = ["keyword"] if provider == "keyword-only" else ["keyword","semantic","hybrid"]
        for mode in modes:
            latency=[]
            scores=defaultdict(list)
            bad=[]
            for i,(lang,q,expected,query) in enumerate(cases,1):
                start=perf_counter()
                diag={}
                hits=retrieval.search(query,mode,diag)
                if query and diag.get("mode") != mode:
                    raise CommandError("Provider fell back during evaluation")
                elapsed=1000*(perf_counter()-start)
                if not expected:
                    bad.append(bool(hits))
                else:
                    latency.append(elapsed)
                    rr=next((1/i for i,(_,key,_) in enumerate(hits,1) if key in expected),0)
                    scores[lang].append(rr)
                    scores["all"].append(rr)
                if mode=="hybrid":
                    self.stdout.write(f"{i} {lang} {rr if expected else 0:.2f} {diag.get('semantic',0):.3f} {diag.get('keyword',0):.2f} {hits[0][1] if hits else '-'}")
            for language,values in scores.items():
                self.stdout.write(f"{mode} {language} n={len(values)} Hit@3={sum(x>=1/3 for x in values)/len(values):.3f} MRR@5={statistics.mean(values):.3f}")
            self.stdout.write(f"{mode} mean={statistics.mean(latency):.1f}ms median={statistics.median(latency):.1f}ms irrelevant={sum(bad)}/{len(bad)}")
