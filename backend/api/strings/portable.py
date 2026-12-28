"""Small ASCII demonstrations shared by the three compiled languages."""
# text, comparison text, algorithm body, result expression, expected integer
DEMOS = {
    "index": ("cat", "", "", "s[1]", 97),
    "walk": ("banana", "", "int count=0; for(int i=0;i<n;i++) if(s[i]=='a') count++;", "count", 3),
    "slice": ("banana", "", "int start=1,end=4;", "end-start", 3),
    "reverse": ("abc", "", "for(int i=0;i<n/2;i++){char t=s[i];s[i]=s[n-1-i];s[n-1-i]=t;}", "s[0]", 99),
    "concat": ("cat", "dog", "for(int i=0;i<m;i++) s[n+i]=p[i]; s[n+m]=0;", "s[3]", 100),
    "edit": ("cat", "", "s[0]='b';", "s[0]", 98),
    "pal": ("radar", "", "int ok=1; for(int i=0;i<n/2;i++) if(s[i]!=s[n-1-i]) ok=0;", "ok", 1),
    "anagram": ("tea","eat","int d[128]={0}; int ok=1; for(int i=0;i<n;i++) d[s[i]]++; for(int i=0;i<m;i++) d[p[i]]--; for(int i=0;i<128;i++) if(d[i]!=0) ok=0;", "ok",1),
    "freq": ("apple","","int d[128]={0}; for(int i=0;i<n;i++) d[s[i]]++;","d['p']",2),
    "subs": ("abcde","ace","int j=0; for(int i=0;i<n && j<m;i++) if(s[i]==p[j]) j++;","j",3),
    "fixed": ("aaaba","","int count=0; for(int i=0;i<n;i++){if(s[i]=='a') count++; if(i>=3 && s[i-3]=='a') count--;}","count",2),
    "variable": ("abbba","","int left=0,count=0,best=0; for(int i=0;i<n;i++){if(s[i]=='a') count++; while(count>1){if(s[left]=='a') count--;left++;} if(i-left+1>best) best=i-left+1;}","best",4),
    "unique": ("abba","","int next[128]={0}; int left=0,best=0; for(int i=0;i<n;i++){if(next[s[i]]>left) left=next[s[i]]; next[s[i]]=i+1; if(i-left+1>best) best=i-left+1;}","best",2),
    "naive": ("ababa","aba","int hits=0; for(int i=0;i<=n-m;i++){int j=0; while(j<m && s[i+j]==p[j]) j++; if(j==m) hits++;}","hits",2),
    "hash": ("abc","","int h=0; for(int i=0;i<n;i++) h=(h*31+s[i])%101;","h",((97*31+98)*31+99)%101),
    "z": ("ababa","","int z[16]={0}; int l=0,r=0; for(int i=1;i<n;i++){if(i<r) z[i]=z[i-l]<r-i?z[i-l]:r-i; while(i+z[i]<n && s[z[i]]==s[i+z[i]]) z[i]++; if(i+z[i]>r){l=i;r=i+z[i];}}","z[2]",3),
    "center": ("abba","","int l=1,r=2; while(l>=0 && r<n && s[l]==s[r]){l--;r++;}","r-l-1",4),
    "trie": ("cart","car","int edge[16][128]={0}; int v=0; for(int i=0;i<n;i++){edge[v][s[i]]=i+1;v=i+1;} v=0; for(int i=0;i<m;i++){v=edge[v][p[i]];if(v==0) break;}","v",3),
    "dp": ("abcde","ace","int d[16][16]={0}; for(int i=1;i<=n;i++){for(int j=1;j<=m;j++){d[i][j]=s[i-1]==p[j-1]?1+d[i-1][j-1]:(d[i-1][j]>d[i][j-1]?d[i-1][j]:d[i][j-1]);}}","d[n][m]",3),
}
BORDER = "int b[16]={0}; int j=0; for(int i=1;i<m;i++){while(j>0 && p[i]!=p[j]) j=b[j-1]; if(p[i]==p[j]) j++; b[i]=j;}"
DEMOS["lps"] = ("","abab",BORDER,"b[m-1]",2)
DEMOS["kmp"] = ("ababa","aba",BORDER+" int hits=0; j=0; for(int i=0;i<n;i++){while(j>0 && s[i]!=p[j]) j=b[j-1]; if(s[i]==p[j]) j++; if(j==m){hits++;j=b[j-1];}}","hits",2)


def portable(key):
    s,p,body,result,value=DEMOS[key]
    body=f"int n={len(s)},m={len(p)}; "+body
    native=f'char s[32]="{s}", p[32]="{p}";\n'+body
    java=f'char[] s=java.util.Arrays.copyOf("{s}".toCharArray(),32);\nchar[] p="{p}".toCharArray();\n'+body
    for name in ("d","next","z","b","edge"):
        for size in ("[128]","[16]","[16][128]","[16][16]"):
            java=java.replace(f"int {name}{size}={{0}}","int"+"[]"*size.count("[")+" "+name+"=new int"+size)
    if key=="concat":
        java='StringBuilder text=new StringBuilder("cat");\ntext.append("dog");\nchar[] s=text.toString().toCharArray();'
    def wrap(code):
        return code.replace("; ",";\n    ").replace("){","){\n    ").replace("} ","}\n    ")
    return {
        "C": '#include <stdio.h>\nint main(void){\n'+wrap(native)+f'\nprintf("%d\\n",(int)({result}));\n}}',
        "C++": '#include <iostream>\nint main(){\n'+wrap(native)+f'\nstd::cout << (int)({result}) << "\\n";\n}}',
        "Java": 'class Main {\npublic static void main(String[] args){\n'+wrap(java)+f'\nSystem.out.println((int)({result}));\n}}}}',
        "output": str(value),
    }
