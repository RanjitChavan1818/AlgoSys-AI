"""Runnable examples for the three Strings pages. All algorithm inputs are ASCII."""
from api.management.variables import program
from api.management.control_flow import display

# Expected output, Python, C, C++, Java
SAMPLES = {
    "declare": ("Ada",
        'name = "Ada"\nprint(name)',
        'char name[] = "Ada";\nputs(name);',
        'std::string name = "Ada";\nstd::cout << name << "\\n";',
        'String name = "Ada";\nSystem.out.println(name);'),
    "index": ("4\no",
        's = "code"\nprint(len(s))\nprint(s[1])',
        'char s[] = "code";\nprintf("%zu\\n%c\\n", strlen(s), s[1]);',
        'std::string s = "code";\nstd::cout << s.size() << "\\n" << s[1] << "\\n";',
        'String s = "code";\nSystem.out.println(s.length());\nSystem.out.println(s.charAt(1));'),
    "walk": ("3",
        'count = 0\nfor ch in "banana":\n    if ch == "a":\n        count += 1\nprint(count)',
        """char s[] = "banana";
int count = 0;
for (int i = 0; s[i] != '\\0'; ++i)
    if (s[i] == 'a') count++;
printf("%d\\n", count);""",
        """std::string s = "banana";
int count = 0;
for (char ch : s)
    if (ch == 'a') ++count;
std::cout << count << "\\n";""",
        """String s = "banana";
int count = 0;
for (int i = 0; i < s.length(); i++)
    if (s.charAt(i) == 'a') count++;
System.out.println(count);"""),
    "edit": ("bat",
        's = "cat"\nletters = list(s)\nletters[0] = "b"\nprint("".join(letters))',
        'char s[] = "cat";\ns[0] = \'b\';\nputs(s);',
        'std::string s = "cat";\ns[0] = \'b\';\nstd::cout << s << "\\n";',
        'String s = "cat";\nchar[] letters = s.toCharArray();\nletters[0] = \'b\';\nSystem.out.println(new String(letters));'),
    "codes": ("65",
        'print(ord("A"))',
        'printf("%d\\n", (int)\'A\');',
        'std::cout << static_cast<int>(\'A\') << "\\n";',
        'System.out.println("A".codePointAt(0));'),
    "concat": ("rainbow",
        'print("rain" + "bow")',
        'char word[8] = "rain";\nstrcat(word, "bow");\nputs(word);',
        'std::string word = "rain";\nword += "bow";\nstd::cout << word << "\\n";',
        'String word = "rain" + "bow";\nSystem.out.println(word);'),
    "compare": ("before",
        'if "car" < "cat":\n    print("before")',
        'if (strcmp("car", "cat") < 0) puts("before");',
        'if (std::string("car") < "cat") std::cout << "before\\n";',
        'if ("car".compareTo("cat") < 0) System.out.println("before");'),
    "slice": ("lan",
        'print("planet"[1:4])',
        'char s[] = "planet";\nprintf("%.3s\\n", s + 1);',
        'std::string s = "planet";\nstd::cout << s.substr(1, 3) << "\\n";',
        'System.out.println("planet".substring(1, 4));'),
    "replace": ("blue sky",
        's = "grey sky"\nif "grey" in s:\n    print(s.replace("grey", "blue", 1))',
        'char s[] = "grey sky";\nchar *hit = strstr(s, "grey");\nif (hit) memcpy(hit, "blue", 4);\nputs(s);',
        'std::string s = "grey sky";\nauto i = s.find("grey");\nif (i != std::string::npos) s.replace(i, 4, "blue");\nstd::cout << s << "\\n";',
        'String s = "grey sky";\nif (s.contains("grey")) System.out.println(s.replace("grey", "blue"));'),
    "case": ("Ab",
        'print("a".upper() + "B".lower())',
        'printf("%c%c\\n", toupper(\'a\'), tolower(\'B\'));',
        'std::cout << char(std::toupper(\'a\')) << char(std::tolower(\'B\')) << "\\n";',
        'System.out.println("a".toUpperCase(java.util.Locale.ROOT) + "B".toLowerCase(java.util.Locale.ROOT));'),
    "split": ("red-blue",
        's = "  red   blue  "\nprint("-".join(s.split()))',
        """char s[] = "  red   blue  ";
char *word = strtok(s, " ");
while (word) {
    printf("%s", word);
    word = strtok(NULL, " ");
    if (word) putchar('-');
}
putchar('\\n');""",
        """std::istringstream input("  red   blue  ");
std::string word, result;
while (input >> word) {
    if (!result.empty()) result += '-';
    result += word;
}
std::cout << result << "\\n";""",
        'String s = "  red   blue  ";\nString[] words = s.strip().split("\\\\s+");\nSystem.out.println(String.join("-", words));'),
    "reverse": ("pots",
        'print("stop"[::-1])',
        """char s[] = "stop";
for (int l = 0, r = (int)strlen(s)-1; l < r; l++, r--) {
    char saved = s[l];
    s[l] = s[r];
    s[r] = saved;
}
puts(s);""",
        'std::string s = "stop";\nstd::reverse(s.begin(), s.end());\nstd::cout << s << "\\n";',
        'System.out.println(new StringBuilder("stop").reverse());'),
    "number": ("43",
        'print(int("042") + 1)',
        'char *end;\nlong value = strtol("042", &end, 10);\nif (*end == \'\\0\') printf("%ld\\n", value + 1);',
        'std::cout << std::stoi("042") + 1 << "\\n";',
        'System.out.println(Integer.parseInt("042") + 1);'),
    "prefix": ("fl",
        """words = ["flower", "flow", "flight"]
i = 0
while i < len(words[0]):
    if any(i >= len(w) or w[i] != words[0][i] for w in words):
        break
    i += 1
print(words[0][:i])""",
        """const char *words[] = {"flower", "flow", "flight"};
int i = 0;
while (words[0][i] && words[1][i] == words[0][i]
       && words[2][i] == words[0][i]) i++;
printf("%.*s\\n", i, words[0]);""",
        """std::string words[] = {"flower", "flow", "flight"};
size_t i = 0;
while (i < words[0].size()) {
    bool equal = true;
    for (const auto& w : words)
        if (i >= w.size() || w[i] != words[0][i]) equal = false;
    if (!equal) break;
    i++;
}
std::cout << words[0].substr(0, i) << "\\n";""",
        """String[] words = {"flower", "flow", "flight"};
int i = 0;
while (i < words[0].length()) {
    boolean equal = true;
    for (String w : words)
        if (i >= w.length() || w.charAt(i) != words[0].charAt(i)) equal = false;
    if (!equal) break;
    i++;
}
System.out.println(words[0].substring(0, i));"""),
}

PY_LPS = """lps = [0] * len(p)
j = 0
for i in range(1, len(p)):
    while j and p[i] != p[j]:
        j = lps[j-1]
    if p[i] == p[j]:
        j += 1
    lps[i] = j"""
LPS = """int j = 0;
for (int i = 1; i < m; i++) {
    while (j > 0 && p[i] != p[j]) j = lps[j-1];
    if (p[i] == p[j]) j++;
    lps[i] = j;
}"""
ALGORITHMS = {
    "subs": ("abcde","ace","1","""j = 0
for ch in s:
    if j < len(p) and ch == p[j]:
        j += 1
print(int(j == len(p)))""","""int j = 0;
for (int i = 0; i < n && j < m; i++)
    if (s[i] == p[j]) j++;""","j == m ? 1 : 0"),
    "pal": ("radar","","1","""l, r = 0, len(s)-1
while l < r and s[l] == s[r]:
    l += 1
    r -= 1
print(int(l >= r))""","""int l = 0, r = n-1;
while (l < r && s[l] == s[r]) {
    l++;
    r--;
}""","l >= r ? 1 : 0"),
    "freq": ("banana","","3","""counts = {}
for ch in s:
    counts[ch] = counts.get(ch, 0) + 1
print(counts.get("a", 0))""","""COUNTS
for (int i = 0; i < n; i++) counts[s[i]]++;""","counts['a']"),
    "anagram": ("listen","silent","1","""balance = {}
for ch in s:
    balance[ch] = balance.get(ch, 0) + 1
for ch in p:
    balance[ch] = balance.get(ch, 0) - 1
print(int(all(x == 0 for x in balance.values())))""","""COUNTS
for (int i = 0; i < n; i++) counts[s[i]]++;
for (int i = 0; i < m; i++) counts[p[i]]--;
int ok = 1;
for (int i = 0; i < 128; i++)
    if (counts[i] != 0) ok = 0;""","ok"),
    "unique": ("abba","","2","""after = {}
left = best = 0
for i, ch in enumerate(s):
    left = max(left, after.get(ch, 0))
    after[ch] = i+1
    best = max(best, i-left+1)
print(best)""","""COUNTS
int left = 0, best = 0;
for (int i = 0; i < n; i++) {
    if (counts[s[i]] > left) left = counts[s[i]];
    counts[s[i]] = i+1;
    if (i-left+1 > best) best = i-left+1;
}""","best"),
    "naive": ("ababa","aba","2","""hits = 0
for i in range(len(s)-len(p)+1):
    j = 0
    while j < len(p) and s[i+j] == p[j]:
        j += 1
    if j == len(p):
        hits += 1
print(hits)""","""int hits = 0;
for (int i = 0; i <= n-m; i++) {
    int j = 0;
    while (j < m && s[i+j] == p[j]) j++;
    if (j == m) hits++;
}""","hits"),
    "lps": ("","ababaca","0\n0\n1\n2\n3\n0\n1",PY_LPS+"\nfor x in lps:\n    print(x)",LPS+"\nfor (int i = 0; i < m; i++)","lps[i]"),
    "kmp": ("ababa","aba","2",PY_LPS+"""
hits = j = 0
for ch in s:
    while j and ch != p[j]:
        j = lps[j-1]
    if ch == p[j]:
        j += 1
    if j == len(p):
        hits += 1
        j = lps[j-1]
print(hits)""",LPS+"""
int hits = 0;
j = 0;
for (int i = 0; i < n; i++) {
    while (j > 0 && s[i] != p[j]) j = lps[j-1];
    if (s[i] == p[j]) j++;
    if (j == m) {
        hits++;
        j = lps[j-1];
    }
}""","hits"),
}


def sample(key,lang):
    headers = {"Python":"","Java":"","C":"string.h","C++":"string"}[lang]
    if key in SAMPLES:
        out,*examples = SAMPLES[key]
        body = examples[["Python","C","C++","Java"].index(lang)]
        headers += {"C":{"number":" stdlib.h","case":" ctype.h"},"C++":{"case":" cctype","split":" sstream","reverse":" algorithm"}}.get(lang,{}).get(key,"")
    else:
        s,p,out,py,typed,expr = ALGORITHMS[key]
        lines = []
        for name,value,size in (("s",s,"n"),("p",p,"m")):
            if not value:
                continue
            lines.append({
                "Python":f'{name} = "{value}"',
                "Java":f'char[] {name} = "{value}".toCharArray();\nint {size} = {name}.length;',
                "C":f'const char {name}[] = "{value}";\nint {size} = (int)strlen({name});',
                "C++":f'std::string {name} = "{value}";\nint {size} = static_cast<int>({name}.size());',
            }[lang])
        if lang=="Python":
            lines.append(py)
        else:
            if key in ("kmp","lps"):
                if lang=="C++":
                    headers+=" vector"
                lines.append({"C":"int lps[sizeof p] = {0};","C++":"std::vector<int> lps(m);","Java":"int[] lps = new int[m];"}[lang])
            lines.append(typed.replace("COUNTS","int[] counts = new int[128];" if lang=="Java" else "int counts[128] = {0};"))
            lines.append(("    " if key=="lps" else "")+display(lang,expr))
        body="\n".join(lines)
    return program(lang,body,headers),out
