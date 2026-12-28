"""Small executable examples. The displayed inputs are literals, not submitted code."""
from api.management.variables import program
from api.management.control_flow import display

# key, input, output, Python body, typed body, result expression
DATA = {
"memory": ("12, 8, 15", 10, """a[1] += 2
print(a[1])""","""a[1] += 2;""","a[1]"),
"update": ("4, 7, 9",4,"""b = a.copy()
b[0] = 99
print(a[0])""","","a[0]"),
"insert": ("5, 8, 8, -1",5,"""first = second = None
for x in a:
    if first is None or x > first:
        second, first = first, x
    elif x != first and (second is None or x > second):
        second = x
print(second if second is not None else "NONE")""","""int first = 0, second = 0, have = 0, two = 0;
for (int i = 0; i < n; ++i) {
    int x = a[i];
    if (have == 0 || x > first) {
        second = first;
        two = have;
        first = x;
        have = 1;
    } else if (x != first && (two == 0 || x > second)) {
        second = x;
        two = 1;
    }
}
if (two == 0) { NONE } else { PRINT }""","second"),
"rotate": ("1, 2, 3, 4, 5","3\n4\n5\n1\n2","""k = 7
if n:
    k %= n
    for left, right in [(0,k-1), (k,n-1), (0,n-1)]:
        while left < right:
            a[left], a[right] = a[right], a[left]
            left += 1
            right -= 1
for x in a:
    print(x)""","""if (n > 0) {
    int k = 7 % n;
    for (int pass = 0; pass < 3; pass++) {
        int l = pass == 1 ? k : 0;
        int r = pass == 0 ? k-1 : n-1;
        while (l < r) {
            int tmp = a[l];
            a[l++] = a[r];
            a[r--] = tmp;
        }
    }
}
for (int i = 0; i < n; i++) { PRINT }""","a[i]"),
"ranges": ("2, -1, 4","2\n1\n5\n-1\n3\n4","""for left in range(n):
    total = 0
    for right in range(left, n):
        total += a[right]
        print(total)""","""for (int l = 0; l < n; l++) {
    int total = 0;
    for (int r = l; r < n; r++) {
        total += a[r];
        PRINT
    }
}""","total"),
"kadane": ("-2, 1, -3, 4, -1, 2, 1, -5, 4","6\n3\n6","""if n:
    cur = best = a[0]
    start = left = right = 0
    for i in range(1, n):
        if cur < 0:
            cur, start = a[i], i
        else:
            cur += a[i]
        if cur > best:
            best, left, right = cur, start, i
    print(best)
    print(left)
    print(right)""","""if (n > 0) {
    int cur = a[0], best = cur, start = 0, left = 0, right = 0;
    for (int i = 1; i < n; i++) {
        if (cur < 0) {
            cur = a[i];
            start = i;
        } else cur += a[i];
        if (cur > best) {
            best = cur;
            left = start;
            right = i;
        }
    }
    PRINT
    LEFT
    RIGHT
}""","best"),
"prefix": ("2, 1, 3, 3","4\n2","""p = [0] * (n+1)
s = [0] * (n+1)
for i in range(n):
    p[i+1] = p[i] + a[i]
for i in range(n-1, -1, -1):
    s[i] = s[i+1] + a[i]
print(p[3] - p[1])
for i in range(n):
    if p[i] == s[i+1]:
        print(i)""","""BUFFERS
for (int i = 0; i < n; i++) p[i+1] = p[i] + a[i];
for (int i = n-1; i >= 0; i--) s[i] = s[i+1] + a[i];
PRINT
for (int i = 0; i < n; i++)
    if (p[i] == s[i+1]) { INDEX }""","p[3] - p[1]"),
"difference": ("0, 0, 0, 0, 0","2\n5\n5\n3","""# Four cells plus a cancellation slot
for l, r, delta in [(0,3,2), (1,4,3)]:
    a[l] += delta
    a[r] -= delta
total = 0
for i in range(n-1):
    total += a[i]
    print(total)""","""// Four cells plus a cancellation slot
a[0] += 2;
a[3] -= 2;
a[1] += 3;
a[4] -= 3;
int total = 0;
for (int i = 0; i < n-1; ++i) {
    total += a[i];
    PRINT
}""","total"),
"pair": ("1, 3, 4, 6, 7", "1\n4","""left, right = 0, n-1
while left < right:
    total = a[left] + a[right]
    if total == 10:
        break
    if total < 10:
        left += 1
    else:
        right -= 1
if left < right:
    print(left)
    print(right)
else:
    print(-1)""","""int left = 0, right = n-1;
while (left < right) {
    int sum = a[left] + a[right];
    if (sum == 10) break;
    if (sum < 10) left++;
    else right--;
}
if (left < right) {
    LEFT
    RIGHT
} else { PRINT }""","-1"),
"window": ("-5, -2, -3, -6",-5,"""k = 2
if 1 <= k <= n:
    total = 0
    for i in range(k):
        total += a[i]
    best = total
    for i in range(k, n):
        total += a[i] - a[i-k]
        best = max(total, best)
    print(best)
else:
    print("INVALID")""","""int k = 2;
if (k >= 1 && k <= n) {
    int sum = 0;
    for (int i = 0; i < k; i++) sum += a[i];
    int best = sum;
    for (int i = k; i < n; i++) {
        sum += a[i] - a[i-k];
        if (sum > best) best = sum;
    }
    PRINT
} else { INVALID }""","best"),
"variable": ("2, 3, 1, 2, 4, 3",2,"""left = total = 0
best = n + 1
for right in range(n):
    total += a[right]
    while total >= 7:
        best = min(best, right-left+1)
        total -= a[left]
        left += 1
print(best if best <= n else 0)""","""int l = 0, sum = 0, best = n+1;
for (int r = 0; r < n; ++r) {
    sum += a[r];
    while (sum >= 7) {
        if (r-l+1 < best) best = r-l+1;
        sum -= a[l++];
    }
}""","best <= n ? best : 0"),
"frequency": ("4, 2, 4, 1, 2, 4",3,"""counts = {}
for x in a:
    counts[x] = counts.get(x, 0) + 1
print(counts.get(4, 0))""","",""),
"flag": ("2, 0, 1, 2, 0","0\n0\n1\n2\n2","""low = mid = 0
high = n-1
while mid <= high:
    if a[mid] == 0:
        a[low], a[mid] = a[mid], a[low]
        low += 1
        mid += 1
    elif a[mid] == 2:
        a[mid], a[high] = a[high], a[mid]
        high -= 1
    else:
        mid += 1
for x in a:
    print(x)""","""int lo = 0, mid = 0, hi = n-1;
while (mid <= hi) {
    int x = a[mid];
    if (x == 0) {
        a[mid] = a[lo];
        a[lo] = x;
        lo++;
        mid++;
    } else if (x == 2) {
        a[mid] = a[hi];
        a[hi--] = x;
    } else mid++;
}
for (int i = 0; i < n; i++) { PRINT }""","a[i]"),
"product": ("-2, 3, -4",24,"""if n:
    lo = hi = best = a[0]
    for i in range(1, n):
        x = a[i]
        lo, hi = min(x, x*lo, x*hi), max(x, x*lo, x*hi)
        best = max(best, hi)
    print(best)""","""if (n > 0) {
    int lo = a[0], hi = a[0], best = hi;
    for (int i = 1; i < n; i++) {
        int x = a[i], u = x*lo, v = x*hi;
        lo = u < v ? u : v;
        hi = u > v ? u : v;
        if (x < lo) lo = x;
        if (x > hi) hi = x;
        if (hi > best) best = hi;
    }
    PRINT
}""","best"),
}

def matrix(mode, lang):
    sums = mode == "matrix"
    output = "6\n15" if sums else "1\n2\n3\n6\n5\n4"
    if lang == "Python":
        return "a = [[1, 2, 3], [4, 5, 6]]\n"+("""for row in a:
    print(sum(row))""" if sums else """top, bottom = 0, len(a)-1
left, right = 0, len(a[0])-1
while top <= bottom and left <= right:
    for j in range(left, right+1):
        print(a[top][j])
    top += 1
    for i in range(top, bottom+1):
        print(a[i][right])
    right -= 1
    if top <= bottom:
        for j in range(right, left-1, -1):
            print(a[bottom][j])
        bottom -= 1
    if left <= right:
        for i in range(bottom, top-1, -1):
            print(a[i][left])
        left += 1"""),output
    decl = ("int[][] a" if lang=="Java" else "int a[2][3]")+" = {{1,2,3},{4,5,6}};\n"
    if sums:
        code = """for (int i = 0; i < 2; i++) {
    int sum = 0;
    for (int j = 0; j < 3; j++) sum += a[i][j];
    """+display(lang,"sum")+"\n}"
    else:
        code = """int t = 0, b = 1, l = 0, r = 2;
while (t <= b && l <= r) {
    for (int j = l; j <= r; j++) { TOP }
    t++;
    for (int i = t; i <= b; i++) { RIGHT }
    r--;
    if (t <= b) {
        for (int j = r; j >= l; j--) { BOTTOM }
        b--;
    }
    if (l <= r) {
        for (int i = b; i >= t; i--) { LEFT }
        l++;
    }
}"""
        for name,expr in zip(("TOP","RIGHT","BOTTOM","LEFT"),("a[t][j]","a[i][r]","a[b][j]","a[i][l]")):
            code = code.replace(name,display(lang,expr))
    return program(lang,decl+code),output


def demo(mode,lang):
    if mode in ("matrix","spiral"):
        return matrix(mode,lang)
    values,out,py,body,expr = DATA[mode]
    if lang=="Python":
        return f"a = [{values}]\nn = len(a)\n"+py,str(out)
    decl = {"Java":"int[] a","C":"int a[]","C++":"std::vector<int> a"}[lang]
    size = {"Java":"a.length","C":"sizeof a / sizeof a[0]","C++":"static_cast<int>(a.size())"}[lang]
    header = "vector" if lang=="C++" else ""
    if mode=="update":
        body = {"C":"int b[3];\nfor (int i = 0; i < n; i++) b[i] = a[i];",
                "Java":"int[] b = a.clone();","C++":"auto b = a;"}[lang]+"\nb[0] = 99;"
    if mode=="frequency":
        if lang=="C++":
            header+=" unordered_map"
        body,expr = {
            "C":("int counts[5] = {0};\nfor (int i = 0; i < n; i++) counts[a[i]]++;","counts[4]"),
            "C++":("std::unordered_map<int,int> counts;\nfor (int x : a) ++counts[x];","counts[4]"),
            "Java":("java.util.Map<Integer,Integer> counts = new java.util.HashMap<>();\nfor (int x : a) counts.merge(x, 1, Integer::sum);","counts.getOrDefault(4, 0)")
        }[lang]
    body = body.replace("BUFFERS",{"C":"int p[5] = {0}, s[5] = {0};","C++":"std::vector<int> p(n+1), s(n+1);","Java":"int[] p = new int[n+1], s = new int[n+1];"}[lang])
    if "PRINT" not in body:
        body+="\nPRINT"
    for name,val in (("PRINT",expr),("LEFT","left"),("RIGHT","right"),("INDEX","i"),("NONE",'"NONE"'),("INVALID",'"INVALID"')):
        body=body.replace(name,display(lang,val,val.startswith('"')))
    return program(lang,decl+" = {"+values+"};\nint n = "+size+";\n"+body,header),str(out)
