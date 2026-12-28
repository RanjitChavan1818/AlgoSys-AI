"""Standalone search demonstrations with the same inputs in all four languages."""
from api.management.variables import program
from api.management.control_flow import display

INPUTS = {
    "linear": ("15, 8, 23, 4, 19",4),
    "binary": ("2, 5, 8, 12, 16, 23, 38, 56",23),
    "descending": ("56, 38, 23, 16, 12, 8, 5, 2",23),
    "bounds": ("1, 2, 4, 4, 4, 6, 8",4),
    "answer": ("3, 6, 7, 11",8),
}
OUTPUT = {"linear":"3\n4","linear-rec":"3","binary":"5","binary-rec":"5","descending":"2",
          "lower":"2","upper":"5","range":"2\n4\n3","sqrt":"4","answer":"4"}


def sample(key,lang):
    py,java=lang=="Python",lang=="Java"
    if key=="sqrt":
        body="""x = 19
low, high = 0, x
while low < high:
    mid = low + (high-low+1)//2
    if mid <= x//mid:
        low = mid
    else:
        high = mid-1
print(low)""" if py else """int x = 19, low = 0, high = x;
while (low < high) {
    int mid = high - (high-low)/2;
    if (mid <= x/mid) low = mid;
    else high = mid-1;
}
"""+display(lang,"low")
        return program(lang,body),OUTPUT[key]

    mode=key.split("-")[0]
    values,x=INPUTS.get(mode,INPUTS["bounds"])
    target="hours" if key=="answer" else "target"
    if py:
        head=f"a = [{values}]\n{target} = {x}\nn = len(a)\n"
    else:
        decl="int[] a" if java else "int a[]"
        size="a.length" if java else "(int)(sizeof a / sizeof a[0])"
        head=f"{decl} = {{{values}}};\nint {target} = {x}, n = {size};\n"
    array="int[] a" if java else "const int a[]"
    function=("static " if java else "")+"int "
    outer=""
    if key=="linear":
        body="""index = -1
checked = 0
for i in range(n):
    checked += 1
    if a[i] == target:
        index = i
        break
print(index)
print(checked)""" if py else """int index = -1, checked = 0;
for (int i = 0; i < n; i++) {
    checked++;
    if (a[i] == target) {
        index = i;
        break;
    }
}
"""+display(lang,"index")+"\n"+display(lang,"checked")
    elif key.endswith("-rec"):
        if mode=="linear":
            outer=function+"find("+array+""", int n, int x, int i) {
    if (i == n) return -1;
    if (a[i] == x) return i;
    return find(a, n, x, i+1);
}
"""
            body="""def find(i):
    if i == n:
        return -1
    if a[i] == target:
        return i
    return find(i+1)

print(find(0))""" if py else display(lang,"find(a, n, target, 0)")
        else:
            outer=function+"find("+array+""", int x, int low, int high) {
    if (low > high) return -1;
    int mid = low + (high-low)/2;
    if (a[mid] == x) return mid;
    if (a[mid] < x) return find(a, x, mid+1, high);
    return find(a, x, low, mid-1);
}
"""
            body="""def find(low, high):
    if low > high:
        return -1
    mid = low + (high-low)//2
    if a[mid] == target:
        return mid
    if a[mid] < target:
        return find(mid+1, high)
    return find(low, mid-1)

print(find(0, n-1))""" if py else display(lang,"find(a, target, 0, n-1)")
    elif key in ("binary","descending"):
        body="""low, high = 0, n-1
index = -1
while low <= high:
    mid = low + (high-low)//2
    if a[mid] == target:
        index = mid
        break
    if a[mid] < target:
        low = mid+1
    else:
        high = mid-1
print(index)""" if py else """int low = 0, high = n-1, index = -1;
while (low <= high) {
    int mid = low + (high-low)/2;
    if (a[mid] == target) {
        index = mid;
        break;
    }
    if (a[mid] < target) low = mid+1;
    else high = mid-1;
}
"""+display(lang,"index")
        if key=="descending":
            body=body.replace("a[mid] < target","a[mid] > target")
    elif key=="answer":
        body="""low, high = 1, max(a)
while low < high:
    speed = low + (high-low)//2
    used = 0
    for pile in a:
        used += 1 + (pile-1)//speed
    if used <= hours:
        high = speed
    else:
        low = speed+1
print(low)""" if py else """int low = 1, high = a[0];
for (int i = 1; i < n; i++)
    if (a[i] > high) high = a[i];
while (low < high) {
    int speed = low + (high-low)/2;
    WIDE used = 0;
    for (int i = 0; i < n; i++)
        used += 1 + (a[i]-1)/speed;
    if (used <= hours) high = speed;
    else low = speed+1;
}
""".replace("WIDE","long" if java else "long long")+display(lang,"low")
    else:
        def bound(upper):
            op="<=" if upper else "<"
            name="upper" if upper else "lower"
            if py:
                return f"""def {name}(a, x):
    low, high = 0, len(a)
    while low < high:
        mid = low + (high-low)//2
        if a[mid] {op} x:
            low = mid+1
        else:
            high = mid
    return low

"""
            return function+name+"("+array+""", int n, int x) {
    int low = 0, high = n;
    while (low < high) {
        int mid = low + (high-low)/2;
        if (a[mid] OP x) low = mid+1;
        else high = mid;
    }
    return low;
}
""".replace("OP",op)
        outer=bound(False)+bound(True) if key=="range" else bound(key=="upper")
        if key=="range":
            body="""left = lower(a, target)
right = upper(a, target)
print(left if left < right else -1)
print(right-1 if left < right else -1)
print(right-left)""" if py else """int left = lower(a, n, target);
int right = upper(a, n, target);
"""+"\n".join(display(lang,v) for v in ("left < right ? left : -1","left < right ? right-1 : -1","right-left"))
        else:
            body=f"print({key}(a, target))" if py else display(lang,key+"(a, n, target)")
        if py:
            body=outer+body
    return program(lang,head+body,outer=outer),OUTPUT[key]
