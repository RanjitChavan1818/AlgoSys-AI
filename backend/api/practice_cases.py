"""Private judge data. Only public_problem() may enter a catalog response."""
import json
import math
import re
from collections import Counter
from functools import lru_cache

MODULE = dict(zip(("two-sum","max-subarray","valid-anagram","longest-substring","binary-search",
                   "sort-colors","reverse-list","valid-parentheses","merge-k-lists","climbing-stairs"),
                  ("arrays","arrays","strings","strings","searching","sorting","linked-lists","stack","linked-lists","dp")))
SAMPLES = {
 "two-sum":["2 7 11 15\n9","3 2 4\n6","3 3\n6","-4 0 8 2\n-2"],
 "max-subarray":["-2 1 -3 4 -1 2 1 -5 4","-5 -2 -8","1","5 4 -1 7 8"],
 "valid-anagram":["anagram\nnagaram","rat\ncar","aab\naba","a\naa"],
 "longest-substring":["abcabcbb","bbbbb","pwwkew","a A"],
 "binary-search":["-1 0 3 5 9 12\n9","1 3 5\n2","-3 0 6\n-3","5\n5"],
 "sort-colors":["2 0 2 1 1 0","1","2 1 0","0 0 2"],
 "reverse-list":["1 2 3 4 5","-1 4","8","1 1 3"],
 "valid-parentheses":["()[]{}","(]","([{}])","([)]"],
 "merge-k-lists":["1 4 5\n1 3 4\n2 6","1 2","-3 0\n-3 5","1\n\n2"],
 "climbing-stairs":["3","1","2","5"],
}

def series(seq):
    return " ".join(map(str,seq))

@lru_cache(maxsize=1)
def hidden():
    return {
     "two-sum":["0 0\n0","1 2 3 4\n7","-1 -3 -7\n-8","2 5 2 9\n14","1 1 6 3\n2",
       "5 0 -5 3\n0","10 -1 4 6\n5","1000000000 -1000000000\n0","2 2 3 7\n10","7 1 8 2 4\n11",
       "1  4  5\n9",series(range(10000))+"\n19997"],
     "max-subarray":["-10000","0","0 0 0","-9 -8 -7","-2 -1 4","4 -1 -9","1 2 3 4","1 -1 1 -1","2 -3 4 -1 2 1 -5 4",
       "5 -100 5 5","-1 0 -2",series([10000]*100000)],
     "valid-anagram":["a\na","b\na","aaaa\naaaa","aaab\nabbb","abcd\ndcba","zzzy\nyzzz","ab\nabc","abcdef\nabcdeg",
       "aba\nabb","xyz\nzyx","a"*50000+"\n"+"a"*49999+"b","ab"*25000+"\n"+"ba"*25000],
     "longest-substring":[""," ","  ","a","abba","dvdf","tmmzuxt","AabA","a b c","ab!@ab","x"*50000,"abcde"*10000],
     "binary-search":["1\n0","1 2\n2","-5 -4 -1\n-1","0 2 4 6\n4","1 3 7\n8","1 2 3\n-1","-1 0 1\n0",
       "-1000000000 1000000000\n1000000000","0 5\n3","1  3\n1",series(range(10000))+"\n9999",series(range(0,20000,2))+"\n9999"],
     "sort-colors":["0","2","1 1 1","2 2 2","0 0 0","0 1 2","2 0","0 2 1","1 2 0 0","2 1 2 1","2 2 0 0",series([2,1,0]*100)],
     "reverse-list":["","0","1 2","0 0 0","-3 -2 -1","4 3 2 1","1 2 1","0 -1 0 2","1000000000 -1000000000",
       "2  3 4","1 2 2 2",series(range(5000))],
     "valid-parentheses":["(",")","][","{}","(())","((((())","(){[]}","]()","((()))()","{[}]","("*5000+")"*5000,"()"*4999+"(]"],
     "merge-k-lists":["","\n\n","0","\n-4 2\n","1\n1\n1","-3 -2\n-1 0","1 1 3\n2 2 3","-1000000000\n1000000000",
        "10\n2\n-4","2 4 6\n1 3 5","0 0\n\n0","\n".join(map(str,range(9999,-1,-1)))],
     "climbing-stairs":list(map(str,[4,6,7,8,9,10,12,18,25,35,44,45])),
    }

def require(ok):
    if not ok:
        raise ValueError("Input does not match the problem constraints.")

def numbers(line,maximum=10000,minimum=1,bound=10**9):
    words=line.split()
    require(minimum<=len(words)<=maximum and all(re.fullmatch(r"-?[0-9]{1,10}",w) for w in words))
    values=list(map(int,words))
    require(all(abs(n)<=bound for n in values))
    return values

def oracle(key,text):
    lines=text.split("\n")
    if key!="merge-k-lists":
        require(len(lines)==(2 if key in ("binary-search","two-sum","valid-anagram") else 1))
    if key=="two-sum":
        nums=numbers(lines[0],minimum=2)
        target=numbers(lines[1],1)[0]
        positions={}
        pair=None
        for i,x in enumerate(nums):
            if target-x in positions:
                require(pair is None and positions[target-x]!=-1)
                pair=[positions[target-x],i]
            positions[x]=-1 if x in positions else i
        require(pair is not None)
        return pair
    if key=="binary-search":
        nums=numbers(lines[0])
        require(all(x<y for x,y in zip(nums,nums[1:])))
        t=numbers(lines[1],1)[0]
        return nums.index(t) if t in nums else -1
    if key=="max-subarray":
        low=prefix=0
        best=-10000
        for x in numbers(text,100000,bound=10000):
            prefix+=x
            best=max(best,prefix-low)
            low=min(low,prefix)
        return best
    if key=="valid-anagram":
        require(all(re.fullmatch("[a-z]{1,50000}",s) for s in lines))
        return Counter(lines[0])==Counter(lines[1])
    if key=="longest-substring":
        require(len(text)<=50000 and all(32<=ord(c)<=126 for c in text))
        left=best=0
        last={}
        for i,c in enumerate(text):
            left=max(left,last.get(c,-1)+1)
            best=max(best,i-left+1)
            last[c]=i
        return best
    if key=="sort-colors":
        nums=numbers(text,300)
        require(set(nums)<={0,1,2})
        return sorted(nums)
    if key=="reverse-list":
        return numbers(text,5000,0)[::-1]
    if key=="valid-parentheses":
        require(1<=len(text)<=10000 and set(text)<=set("()[]{}"))
        stack=[]
        for c in text:
            if c in "([{":
                stack.append(c)
            elif not stack or stack.pop()!={")":"(","]":"[","}":"{"}[c]:
                return False
        return not stack
    if key=="merge-k-lists":
        require(len(lines)<=10000)
        values=[]
        for line in lines:
            row=numbers(line,10000,0)
            require(row==sorted(row))
            values.extend(row)
        require(len(values)<=10000)
        return sorted(values)
    require(key=="climbing-stairs")
    n=numbers(text,1)[0]
    require(1<=n<=45)
    return sum(math.comb(n-i,i) for i in range(n//2+1))

def equal(actual,expected,*,unordered=False,tolerance=None):
    if tolerance is not None and type(actual) in (float,int) and type(expected) in (float,int):
        return math.isfinite(actual) and math.isclose(actual,expected,abs_tol=tolerance,rel_tol=tolerance)
    if type(actual)!=type(expected):
        return False
    if isinstance(expected,list):
        if len(actual)!=len(expected):
            return False
        if unordered:
            return Counter(map(json.dumps,actual))==Counter(map(json.dumps,expected))
        return all(equal(x,y,tolerance=tolerance) for x,y in zip(actual,expected))
    return type(actual) in (int,bool,str,float) and actual==expected

def check(key,text,actual,expected):
    if key=="two-sum":
        if type(actual)!=list or len(actual)!=2 or any(type(i)!=int for i in actual):
            return False
        a,b=actual
        line,target=text.split("\n")
        nums=list(map(int,line.split()))
        return a!=b and min(a,b)>=0 and max(a,b)<len(nums) and nums[a]+nums[b]==int(target)
    return equal(actual,expected)

def render(value):
    return json.dumps(value,separators=(",",":"),allow_nan=False)

def public_problem(p):
    key=p["id"]
    examples=[dict(input=t,output=render(oracle(key,t))) for t in SAMPLES[key]]
    for example,original in zip(examples,p["examples"]):
        if example["input"]==original["input"] and original.get("explanation"):
            example["explanation"]=original["explanation"]
    starter=dict(p["starter"],python="def solve(lines):\n    # lines is a list of input strings. Return the answer.\n    raise NotImplementedError('Implement solve')\n",
                 javascript="function solve(input) {\n  // input is the raw input string. Return the answer.\n  throw new Error('Implement solve');\n}\n")
    extra=[]
    if key in ("reverse-list","merge-k-lists","binary-search"):
        extra=["Values and target where applicable are between −10⁹ and 10⁹."]
    if key=="longest-substring":
        extra=["Printable ASCII, including spaces. Case matters."]
    return dict(p,examples=examples,starter=starter,constraints=p["constraints"]+extra)
