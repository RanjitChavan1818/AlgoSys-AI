"""Conservative local estimate; provider token counts are stored separately."""
import re
from django.conf import settings


def estimate(text):
    return sum((len(s)+2)//3 if s.isascii() and s.isalpha() else
               (len(s)+1)//2 if s.isdigit() else len(s.encode("utf8")) if not s.isascii() else 1
               for s in re.findall(r"[a-zA-Z]+|[0-9]+|[^\x00-\x7f]+|[^\w ]|_", text))


def output_limit():
    return settings.AI_OUTPUT_TOKENS


def input_limit():
    return min(settings.AI_INPUT_TOKENS,settings.AI_CONTEXT_TOKENS-output_limit())


def clip(text,limit):
    if limit<=0:
        return ""
    if estimate(text)<=limit:
        return text
    lo,hi=0,len(text)
    while lo<hi:
        mid=(lo+hi+1)//2
        if estimate(text[:mid])<=limit:
            lo=mid
        else:
            hi=mid-1
    return text[:lo]
