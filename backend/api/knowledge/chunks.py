import re
from .embeddings import tokenizer
from .sources import digest, MODULES

TARGET={"concept":300,"code":350,"complexity":180,"problem":300,"algorithm":390,"interview":220}


def count(text):
    return len(tokenizer().encode("passage: "+text).ids)


def split(text,limit,code):
    # Slice original text via tokenizer offsets, keeping punctuation and indentation.
    while text:
        offsets=tokenizer().encode(text,add_special_tokens=False).offsets
        if len(offsets)<=limit:
            yield text
            break
        end=offsets[limit-1][1]
        low=offsets[limit//2][0]
        breaks=[m.end() for m in re.finditer(r"\n|(?<=\.) ",text[:end]) if m.end()>=low]
        stop=breaks[-1] if breaks else end
        yield text[:stop]
        if code:
            text=text[stop:]
        else:
            start=next((i for i,p in enumerate(offsets) if p[1]>=stop),limit)
            text=text[max(1,offsets[max(0,start-36)][0]):]


def chunks(doc,stats):
    seen=set()
    for kind,heading,text,language in doc.sections:
        title=" · ".join(dict.fromkeys(x for x in [MODULES.get(doc.module),doc.title,heading,language] if x))
        prefix=title+"\n"
        limit=506-count(prefix)
        if limit<70:
            raise ValueError("Oversized heading in "+doc.source)
        n=count(text)
        target=limit if kind=="code" and n<=limit else min(limit,TARGET.get(kind,240))
        for part in split(text,target,kind=="code"):
            full=prefix+part
            tokens=count(full)
            if tokens>512:
                raise ValueError("Oversized chunk in "+doc.source)
            fingerprint=digest(part if kind!="code" else full)
            if fingerprint in seen:
                stats["duplicates"]+=1
                continue
            seen.add(fingerprint)
            stats["max_tokens"]=max(stats["max_tokens"],tokens)
            stats["passage_tokens"]+=tokens
            yield dict(text=full,kind=kind,language=language,difficulty=doc.difficulty,
                       metadata={"section":heading,"tokens":tokens},content_hash=digest(full))
