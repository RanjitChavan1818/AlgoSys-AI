"""Independent sequence models for the 50 practice contracts."""


def show(a):
    return " ".join(map(str,a)) or "EMPTY"


def expected(task,raw):
    lines=[[] if line=="EMPTY" else list(map(int,line.split())) for line in raw.split("/")]
    a=lines[0]
    n=len(a)
    args=lines[1] if len(lines)>1 else []
    i=args[0] if args else 0
    if task in (1,19): return show(a)
    if task==2: return str(n)
    if task==3: return show([a[0],a[-1]]) if n else "EMPTY"
    if task==4: return show([min(a),max(a),sum(a)]) if n else "EMPTY"
    if task==5: return show(a)+"\n"+show([a[0]+1]+a[1:] if n else [])
    if task==6: return str(a.index(i) if i in a else -1)
    if task in (7,8,18,28):
        if not 0<=i<n: return "INVALID"
        if task==7: return str(a[i])
        if task==8:
            a[i]=args[1]
            return show(a)
        a.pop(i)
        return show(a[::-1] if task==18 else a[:1]+a[1:][::-1])
    if task==9: return show([i]+a)
    if task==10: return show(a+[i])
    if task in (11,24,27):
        if not 0<=i<=n: return "INVALID"
        a.insert(i,args[1])
        if task==24: return show(a)+"\n"+show(a[::-1])
        if task==27: return show(a[-1:]+a[:-1])
        return show(a)
    if task==12: return show(a[1:])
    if task==13: return show(a[:-1])
    if task==14:
        if i in a: a.remove(i)
        return show(a)
    if task in (15,16,20): return show(a[::-1])
    if task==17: return str(n-1-a[::-1].index(i) if i in a else -1)
    if task==21: return show(sorted(a+[i]))
    if task==22: return show(x for x in a if x!=i)
    if task==23: return show(a[::-1])+"\n"+(str(a[0]) if n else "EMPTY")
    if task==25: return show(list(dict.fromkeys(a))[::-1])
    if task==26: return show(a[::-1])+"\n"+show(a)
    if task==29: return show((a*i)[:i])
    if task==30: return str(a[n//2]) if a else "EMPTY"
    if task in (31,32):
        if not 1<=i<=n: return "INVALID"
        if task==31: return str(a[-i])
        a.pop(-i)
        return show(a)
    if task==33: return str(n-i if i>=0 else 0)
    if task in (34,43):
        k=2 if task==34 else i
        return show(sum([a[j:j+k][::-1] if j+k<=n else a[j:] for j in range(0,n,k)],[]))
    if task==35:
        j=args[1]
        if not 0<=i<=j<n: return "INVALID"
        return show(a[:i]+a[i:j+1][::-1]+a[j+1:])
    if task==36: return show(sorted(a+args))
    if task==37: return show([v for v in a if v<i]+[v for v in a if v>=i])
    if task==38:
        k=i%n if n else 0
        return show(a[-k:]+a[:-k])
    if task==39: return str(n if lines[2] else -1)
    if task==40: return show(str(int(show(a[::-1]).replace(" ",""))+int(show(args[::-1]).replace(" ","")))[::-1])
    if task==41:
        order=[]
        pos=0
        while a:
            pos=(pos+i-1)%len(a)
            order.append(a.pop(pos))
        return show(order)
    if task==42: return str(i)+"\n"+show(a)
    if task==44: return ("YES" if a==a[::-1] else "NO")+"\n"+show(a)
    if task==45: return show(sorted(sum(lines[1:],[])))
    if task==46: return show(sorted(a))
    if task==47: return show(a[j//2] if j%2==0 else a[-1-j//2] for j in range(n))
    if task==48: return show(a)+"\n"+show(args)+"\n"+show("NULL" if j<0 else a[j] for j in args)
    if task==49:
        children={lines[j][0]:lines[j+1] for j in range(2,len(lines),2)}
        out=sum([[v]+children.get(j,[]) for j,v in enumerate(a)],[])
        return show(out)+"\n"+show(out[::-1])
    if task==50: return show(list(dict.fromkeys(a[::-1]))[:i])
    raise ValueError(task)
