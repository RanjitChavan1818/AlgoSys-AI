"""Live interpreter regression matrix. Only public fixtures reach the API."""
import uuid
from unittest.mock import patch
from rest_framework.test import APITestCase
from django.test import SimpleTestCase
from .models import User
from .practice import evaluate, Unavailable, ConfigurationError
from .practice_cases import SAMPLES, hidden, equal, check, oracle

# Independent implementations for the student entry points.
PY={
"two-sum":"""a=list(map(int,lines[0].split()))
t=int(lines[1])
seen={}
for i,v in enumerate(a):
    if t-v in seen:
        return [i,seen[t-v]]
    seen[v]=i""",
"max-subarray":"""a=list(map(int,lines[0].split()))
best=end=a[0]
for x in a[1:]:
    end=max(x,x+end)
    best=max(best,end)
return best""",
"valid-anagram":"return sorted(lines[0])==sorted(lines[1])",
"longest-substring":"""window=''
best=0
for c in lines[0]:
    if c in window:
        window=window[window.index(c)+1:]
    window+=c
    best=max(best,len(window))
return best""",
"binary-search":"""a=list(map(int,lines[0].split()))
l=0
r=len(a)
t=int(lines[1])
while l<r:
    m=(l+r)//2
    if a[m]<t:
        l=m+1
    else:
        r=m
return l if l<len(a) and a[l]==t else -1""",
"sort-colors":"""a=list(map(int,lines[0].split()))
l=i=0
r=len(a)-1
while i<=r:
    if a[i]==2:
        a[r],a[i]=a[i],a[r]
        r-=1
    else:
        if a[i]==0:
            a[l],a[i]=a[i],a[l]
            l+=1
        i+=1
return a""",
"reverse-list":"return [int(s) for s in reversed(lines[0].split())]",
"valid-parentheses":"""d={'(':')','[':']','{':'}'}
stack=[]
for c in lines[0]:
    if c in d:
        stack.append(d[c])
    elif not stack or c!=stack.pop():
        return False
return len(stack)==0""",
"merge-k-lists":"return sorted([int(x) for line in lines for x in line.split()])",
"climbing-stairs":"""a=b=1
for i in range(int(lines[0])):
    a,b=b,a+b
return a"""
}
JS={
"two-sum":"let m=new Map();for(let i=0;i<a.length;i++){if(m.has(t-a[i]))return [m.get(t-a[i]),i];m.set(a[i],i)}",
"max-subarray":"let best=a[0],v=0;for(let x of a){v=Math.max(v+x,x);best=Math.max(best,v)}return best",
"valid-anagram":"let sort=s=>s.split('').sort().join('');return sort(l[0])===sort(l[1])",
"longest-substring":"let w='',n=0;for(let c of input){w=w.slice(w.indexOf(c)+1)+c;n=Math.max(n,w.length)}return n",
"binary-search":"let i=0,j=a.length-1;while(i<=j){let m=(i+j)>>1;if(a[m]===t)return m;if(a[m]<t)i=m+1;else j=m-1}return -1",
"sort-colors":"let i=0,j=0,k=a.length-1;while(j<=k){if(a[j]===2){[a[j],a[k]]=[a[k],a[j]];k--}else{if(a[j]===0){[a[i],a[j]]=[a[j],a[i]];i++}j++}}return a",
"reverse-list":"return a.reverse()",
"valid-parentheses":"let s=[];for(let c of input){let k='([{'.indexOf(c);if(k>=0)s.push(')]}'[k]);else if(s.pop()!==c)return false}return !s.length",
"merge-k-lists":"return input.split(/\\s+/).filter(Boolean).map(Number).sort((x,y)=>x-y)",
"climbing-stairs":"let x=1,y=1;while(a[0]-->0)[x,y]=[y,x+y];return x",
}


def solution(k):
    return "def solve(lines):\n    "+PY[k].replace("\n","\n    ")


def js(k):
    return r"function solve(input){let l=input.split('\n'),t=Number(l[1]),a=l[0].split(/\s+/).filter(Boolean).map(Number);"+JS[k]+"}"


class LiveMatrix(SimpleTestCase):
    def test_real_execution(self):
        for k,visible in SAMPLES.items():
            for language,source in [("python",solution(k)),("javascript",js(k))]:
                with self.subTest(problem=k,language=language):
                    r=evaluate(k,language,source,True)
                    self.assertEqual((r["status"],r["passed"]),("Accepted",16),str(r["tests"][0])[:240])
                    self.assertEqual(len(r["tests"]),4)
                    wrong="def solve(lines):\n    return -99" if language=="python" else "function solve(){return -99}"
                    self.assertEqual(evaluate(k,language,wrong,True)["status"],"Wrong Answer")
            import json
            mapping=json.dumps({t:oracle(k,t) for t in visible})
            for verdict,program in [
                ("Wrong Answer","function solve(){return "+json.dumps(oracle(k,visible[0]))+"}"),
                ("Wrong Answer",js(k).replace("{let l=", "{if(input.length>="+str(max(map(len,hidden()[k])))+")return -99;let l=",1)),
                ("Compilation Error","function {"),("Runtime Error","function solve(){throw Error('bad')}"),
                ("Time Limit Exceeded","while(true){}"),("Runtime Error",""),
                ("Wrong Answer","function solve(input){return "+mapping+"[input]??-99}")]:
                with self.subTest(problem=k,js=program[:36]):
                    r=evaluate(k,"javascript",program,True)
                    self.assertEqual(r["status"],verdict)
                    if "??" in program or "input.length" in program:
                        self.assertTrue(r["hiddenFailure"] and all(t["passed"] for t in r["tests"]))
            samples={tuple(t.split("\n")):oracle(k,t) for t in visible}
            large=max(hidden()[k],key=len)
            for expected,source in [
              ("Wrong Answer","def solve(lines):\n    return "+repr(oracle(k,visible[0]))),
              ("Wrong Answer",solution(k).replace("    ","    if "+("len(lines)>100" if k=="merge-k-lists" else "int(lines[0])==45" if k=="climbing-stairs" else f"len(lines[0])>={len(large.splitlines()[0])}")+": return -99\n    ",1)),
              ("Compilation Error","def :"),
              ("Runtime Error","def solve(lines):\n    return 1/0"),
              ("Time Limit Exceeded","while True: pass"),
              ("Runtime Error",""),
              ("Wrong Answer","def solve(lines):\n    return "+repr(samples)+".get(tuple(lines),-99)")]:
                with self.subTest(problem=k,scenario=source[:40]):
                    result=evaluate(k,"python",source,True)
                    self.assertEqual(result["status"],expected)
                    if "return {" in source or "return -99\n" in source:
                        self.assertTrue(result["hiddenFailure"])
                        self.assertTrue(all(t["passed"] for t in result["tests"]))

    def test_strict(self):
        self.assertFalse(equal([1],[True]))
        self.assertFalse(equal([[2,1]],[[1,2]]))
        self.assertTrue(equal([2,1],[1,2],unordered=True))
        self.assertTrue(equal(1.001,1.0,tolerance=.002))
        self.assertFalse(equal(" a","a"))
        for invalid in [[0,0],[1,2],[0,True],[-1,0],[1,0,0],"[0,1]"]:
            self.assertFalse(check("two-sum","3 3\n6",invalid,[0,1]))
        for bad in [[],[{}],[dict(exitCode=0,actual="3",stdout="",stderr="")],None]:
            with patch("api.practice.execute",return_value=bad),self.assertRaises(Unavailable):
                evaluate("climbing-stairs","python","",True)
        with patch("api.practice.hidden",return_value={}),self.assertRaises(ConfigurationError):
            evaluate("climbing-stairs","python","",True)

    def test_native_outage_and_malformed_results(self):
        for lang in ("java","cpp"):
            with patch.dict("os.environ",{"PRACTICE_JUDGE_URL":""}),self.assertRaises(Unavailable):
                evaluate("climbing-stairs",lang,"test",True)
            with patch.dict("os.environ",{"PRACTICE_JUDGE_URL":"http://localhost"}),patch("api.practice_runner.urlopen") as runner:
                runner.return_value.__enter__.return_value.read.return_value=b'{"status":{"id":3},"stdout":"3","stderr":null}'
                with self.assertRaises(Unavailable):
                    evaluate("climbing-stairs",lang,"test",True)

    def test_return_channel_and_limits(self):
        for lang,source in [("python","def solve(lines):\n    print(3)\n    return 0"),
                            ("javascript","function solve(){console.log(3);return 0}")]:
            result=evaluate("climbing-stairs",lang,source,False,"3")
            self.assertEqual(result["status"],"Wrong Answer")
            self.assertEqual(result["tests"][0]["stdout"],"3\n")
        for source,verdict in [("print('x'*40000)","Output Limit Exceeded"),
                               ("def solve(lines): return [0]*100000000","Memory Limit Exceeded")]:
            self.assertEqual(evaluate("climbing-stairs","python",source,False)["status"],verdict)

    def test_js_errors(self):
        for code,status in [("function {","Compilation Error"),("function solve(){throw Error('oops')}","Runtime Error"),
                            ("while(true){}","Time Limit Exceeded"),("function solve(){return '3'}","Wrong Answer")]:
            self.assertEqual(evaluate("climbing-stairs","javascript",code,True)["status"],status)


class PracticeAPI(APITestCase):
    def test_run_and_rewards(self):
        user=User.objects.create(username="one",email="one@example.org")
        self.client.force_authenticate(user)
        prefix="/api/problems/climbing-stairs/"
        data=dict(code=solution("climbing-stairs"),language="python")
        def post(action,**kw):
            return self.client.post(prefix+action+"/",{**data,**kw},format="json")
        self.assertEqual(post("run",outcome="Accepted").status_code,400)
        self.assertEqual(post("run").json()["status"],"All sample test cases passed.")
        self.assertEqual(post("run",stdin="45").json()["tests"][0]["actual"],"1836311903")
        self.assertEqual(post("run",stdin="46").status_code,400)
        with patch("api.practice.execute",return_value=[]):
            self.assertEqual(post("submit",requestId=str(uuid.uuid4())).status_code,503)
        self.assertFalse(user.activity_set.exists())
        self.assertEqual(post("submit",requestId=str(uuid.uuid4()),code="def solve(lines): return 0").json()["xpEarned"],0)
        self.assertEqual(self.client.get("/api/users/me/summary/").json()["stats"]["solved"]["total"],0)
        rid=str(uuid.uuid4())
        for request_id,xp in [(rid,15),(rid,0),(str(uuid.uuid4()),0)]:
            self.assertEqual(post("submit",requestId=request_id).json()["xpEarned"],xp)
        self.assertEqual(user.activity_set.count(),3)
        dashboard=self.client.get("/api/dashboard/").json()
        self.assertEqual(dashboard["user"]["xp"],15)
        self.assertEqual([r["status"] for r in dashboard["recentSubmissions"]],["Accepted","Accepted","Wrong Answer"])
        self.assertEqual(self.client.get("/api/progress/").json()["xpHistory"][0]["xp"],15)
        problems=self.client.get("/api/problems/").json()
        self.assertEqual(len(problems),10)
        self.assertTrue(all(len(p["examples"])==4 and "tests" not in p for p in problems))
        self.assertEqual(next(p for p in problems if p["id"]=="climbing-stairs")["status"],"solved")
        stats=self.client.get("/api/users/me/summary/").json()["stats"]
        self.assertEqual((stats["solved"]["total"],stats["xp"]),(1,15))
        self.assertEqual(self.client.get(prefix+"submissions/").json()[0]["code"],data["code"])
        self.client.force_authenticate(User.objects.create(username="two",email="two@example.org"))
        self.assertEqual(self.client.get(prefix+"submissions/").json(),[])
