"""Hybrid retrieval over the public corpus. No LLM or user record lookups."""
import logging
import re
from sys import intern
from collections import Counter
from functools import lru_cache
from django.conf import settings
from . import storage, embeddings

ALIASES = {
    "उल्टा":"reverse","उलट":"reverse","शोध":"search","क्रमवारी":"sorting","जटिलता":"complexity",
    "पंक्ति":"queue","पुनरावर्तन":"recursion","संगणक":"programming",
    "bfs":"breadth first search", "dfs":"depth first search", "kmp":"knuth morris pratt",
    "shodhaycha":"search","shodha":"search","ulta":"reverse","dp":"dynamic programming","bst":"binary search tree","lcs":"longest common subsequence",
    "kadane":"kadanes algorithm", "द्विआधारी खोज":"binary search","बाइनरी सर्च":"binary search",
    "बायनरी सर्च":"binary search","आवर्तन":"recursion","रिकर्शन":"recursion",
    "पुनरावृत्ती":"recursion","लिंक्ड लिस्ट":"linked list","स्टैक":"stack","स्टॅक":"stack",
    "क्यू":"queue","सरणी":"array","ऐरे":"array","अॅरे":"array","ग्राफ":"graph",
    "ट्री":"tree","सॉर्ट":"sort","सर्च":"search","हैशिंग":"hashing","पॉइंटर":"pointer",
    "क्रमबद्ध":"sorted","मर्ज":"merge","स्लाइडिंग विंडो":"sliding window",
}
TOPIC=re.compile(r"\b(?:arrays?|strings?|sort(?:ing|ed)?|search(?:ing)?|recurs\w*|dsa|algorithms?|structures?|coding|code|pointer\w*|index\w*|memory allocation|program\w*|syntax|loops?|conditions?|functions?|operators?|variables?|complexity|log n|binary|subarrays?|subsequences?|substrings?|contiguous|two sum|linked list\w*|stacks?|queues?|fifo|lifo|trees?|heap\w*|graphs?|vertices|hash\w*|bfs|dfs|kmp|dp|bst|lcs|dijkstra|bellman ford|kruskal|prim|knapsack|sliding window|prefix sum|kadane\w*|matrix|matrices|palindrome|anagram|bitwise|gcd|factorial|sieve|lower bound|upper bound|fibonacci|memoization|tabulation|visualiz\w*|roadmap|python|java|cplusplus|algosys)\b")
FOLLOW=re.compile(r"\b(?:its|that|this|above|same|it|tyacha|tyachi|iska|uska)\b|^(?:give me |show )?(?:code|complexity|another example|dry run)|इसका|त्याची|त्याचा",re.I)
STOP=set("a an the on in for of with to by from where which how me i is its it this that do does what why can you explain learn study give find show using use get are about and or my mhanje chalte chalto work difference between explain show me for using algosys please code program example examples implementation easy medium hard practice problem problems exercise exercises questions mala madhe kasa kase kay samjat nahi samja samjha sanga de hai kya ka ki hai mujhe tell work works".split())
DISCOVER=re.compile(r"\b(?:where|practice|problems?|exercises?|lessons?|resources?|algosys|visualiz\w*|roadmap)\b",re.I)


def normalize(text):
    return re.sub(r"\s+"," ",re.sub(r"[-_()/.,?!]+"," ",text.casefold().replace("c++","cplusplus"))).strip()


def expanded(text):
    text=normalize(text)
    for key,value in ALIASES.items():
        if key in text and (not key.isascii() or re.search(r"\b"+key+r"\b",text)):
            text+=" "+value
    if "sorted array" in text and re.search(r"\b(search|find|lookup)\b",text):
        text+=" binary search"
    if re.search(r"\bcollisions?\b",text) and "hash" in text:
        text+=" chaining probing open addressing"
    if "negative" in text and "shortest" in text:
        text+=" bellman ford"
    if re.search(r"\bo\s+log n\b",text):
        text+=" logarithmic"
    return text


def resolve(text,history=()):
    if len(text)>1800 or "\n" in text and len(text)>600:
        return ""
    s=expanded(text)
    if FOLLOW.search(s) and not TOPIC.search(re.sub(r"\b(?:code|complexity|python|java)\b","",s)):
        for role,previous in reversed(history):
            if role=="user" and len(previous)<500 and TOPIC.search(expanded(previous)) and not FOLLOW.search(previous):
                # Keep instructions about output format out of the topic search.
                return re.split(r"\s+(?:in \w+ sentences?|and cite|briefly)\b",previous,flags=re.I)[0]
    return text if TOPIC.search(s) else ""


def terms(s):
    return list(dict.fromkeys(w for w in re.findall("[a-z0-9]+",s) if w not in STOP and len(w)>1))[:16]


@lru_cache(maxsize=5000)
def fields(title,heading,body):
    head=normalize(title+" "+heading)
    full=normalize(body)
    exact = normalize(title)
    return head, frozenset(head.split()), frozenset(map(intern, full.split())), exact, frozenset(exact.split())


def search(text,mode="hybrid",diagnostics=None):
    if not text:
        return []
    provider = settings.KNOWLEDGE_PROVIDER
    if provider == "keyword-only":
        mode = "keyword"
    if mode != "keyword":
        try:
            vec = embeddings.encode([text], query=True)[0]
        except Exception as exc:
            if provider != "onnx-e5":
                raise
            logging.getLogger(__name__).warning("ONNX unavailable (%s), using keyword-only", type(exc).__name__)
            mode = "keyword"
    if diagnostics is not None:
        diagnostics["mode"] = mode
    records,matrix=storage.current(semantic=mode != "keyword")
    if not records:
        return []
    query=expanded(text)
    tokens=terms(query)
    practice=bool(re.search(r"\b(?:problems?|practice|exercises?|challenges?)\b",query))
    level=re.search(r"\b(easy|medium|hard)\b",query)
    array_filter=practice and re.search(r"\barrays?\b",query)
    visual="visualiz" in query
    keyword={}
    semantic={}
    names={}
    coverage={}
    # Broad verbs alone (e.g. sort, code) match unrelated questions.
    generic={"sort","code","program","search","algorithm","example","python","java"}
    specific=set(tokens)-generic
    if mode!="semantic":
        weights=storage.keyword(tokens)
    if mode!="keyword":
        sims=storage.cosine(matrix,vec)
    phrase=" ".join(terms(normalize(text)))
    conceptual=bool(re.search(r"\b(?:learn|explain|study|samjat|teach|how|understand|concept|complexity)\b",query))
    if "sorted array" in query and "binary search" in query:
        phrase="binary search"
    if not phrase:
        phrase=" ".join(tokens)
    proximity={}
    floor=0.79

    token_set = set(tokens)
    for i,(pk,(source,title,kind,module,difficulty,body,heading)) in enumerate(records.items()):
        if practice and kind not in ("practice","problem"):
            continue
        if practice and level and level[0]!=difficulty.lower():
            continue
        if array_filter and module!="arrays" and not (kind=="practice" and "arrays" in heading.lower()):
            continue
        if visual and kind!="visualizer" and kind!="lesson":
            continue
        if not practice and kind=="problem" and not DISCOVER.search(query):
            continue
        if mode!="keyword":
            semantic[pk]=float(sims[i])
        if mode!="semantic" and tokens:
            head,head_words,body_words,exact_title,title_words=fields(title,heading,body)
            matches=sum(w in head_words for w in tokens)
            hits=sum(w in body_words for w in tokens)
            coverage[pk]=len(specific & body_words)
            # Prefer explicit technical names, topic matches and primary lessons.
            title_hits=len(token_set & title_words)
            proximity[pk]=0
            if kind=="lesson":
                proximity[pk]+=.012*title_hits/max(1,len(tokens))
                if phrase and (exact_title==phrase or exact_title.startswith(phrase+" ")):
                    proximity[pk]+=.045
                if source.split("/")[-1] in tokens:
                    proximity[pk]+=.035
                if module in tokens and "/fundamentals/" in source:
                    proximity[pk]+=.022
                if "logarithmic" in tokens and "logarithmic" in head_words:
                    proximity[pk]+=.028
                if "complexity" in tokens and "time complexity" in normalize(source):
                    proximity[pk]+=.018
            if phrase and exact_title==phrase and (not conceptual or kind=="lesson"):
                names[pk]=True
            if hits or pk in weights:
                keyword[pk]=(matches*2+hits)/len(tokens)+min(weights.get(pk,0),1)+(
                    5 if phrase and phrase in head else 0)+(1 if kind=="lesson" else 0)+(
                    5 if visual and kind=="visualizer" else 0)+80*proximity[pk]
    best_keyword = max(keyword.values(),default=0)
    if diagnostics is not None:
        diagnostics.update(semantic=max(semantic.values(),default=0),keyword=best_keyword)
    # Calibration: multilingual positives started at .798, a generic code
    # distractor scored .818. Require lexical support for ambiguous terms.
    best=max(semantic.values(),default=0)
    if mode!="keyword" and best<floor:
        return []
    if mode!="semantic" and not keyword:
        return []
    if mode!="semantic" and specific and not max(coverage.values(),default=0):
        return []
    if mode=="hybrid" and best<.83 and best_keyword<2:
        return []
    fused=Counter()
    for pool,limit in [(semantic,settings.KNOWLEDGE_SEMANTIC),(keyword,settings.KNOWLEDGE_KEYWORD)]:
        unique={}
        for pk in sorted(pool,key=pool.get,reverse=True):
            unique.setdefault(records[pk][0],pk)
            if len(unique)>=limit:
                break
        for rank,pk in enumerate(unique.values(),1):
            fused[pk]+=1/(20+rank)
    if mode=="hybrid":
        for pk in fused:
            fused[pk]+=proximity.get(pk,0)
    for pk in names:
        fused[pk]+=0.1
    selected=[]
    seen=set()
    for pk,_ in fused.most_common():
        source,title,kind,module,difficulty,body,heading=records[pk]
        if mode!="keyword" and semantic.get(pk,0)<max(.78,best-.05) and pk not in names:
            continue
        if mode!="semantic" and pk not in keyword and specific:
            continue
        if mode!="semantic" and specific and not coverage.get(pk) and pk not in names:
            continue
        if mode!="semantic" and keyword.get(pk,0)<best_keyword*.32 and pk not in names:
            continue
        if source in seen:
            continue
        seen.add(source)
        selected.append((pk,source,body))
        if len(selected)>=min(5,settings.KNOWLEDGE_RESULTS):
            break
    return selected
