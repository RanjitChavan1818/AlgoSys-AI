"""Annotated fixed examples. The same integer algorithms work in Java, C and C++."""
SCAN="int ans=-1;~Start with the absent index.|for(int i=0;i<n;i++){~Visit positions in order.|  if(a[i]==x){ans=i;break;}~Save the first equal index and stop.|}~Finish the scan."
CLOSED="int l=0,h=n-1,ans=-1;~Include both endpoints and initialize failure.|while(l<=h){~Continue while a candidate remains.|  int m=l+(h-l)/2;~Probe the lower middle safely.|  if(a[m]==x){ans=m;break;}~Return a matching index immediately."
END="}~The interval has shrunk or a match was recorded."
BOUND="int l=0,h=n;~Use a half-open interval with an insertion slot at n.|while(l<h){~Stop when both boundaries agree.|  int m=l+(h-l)/2;~Probe a real element.|  if(a[m]<x) l=m+1;~Discard smaller values.|  else h=m;~Keep the earliest qualifying position.|"+END
UPPER=BOUND.replace("<x","<=x").replace("smaller values","values at most x")
DATA="2,4,4,7,9"
DEMOS=[
("scan","Basic linear search",DATA,7,SCAN,"ans","3","2 misses → 4 misses twice → 7 matches at index 3."),
("repeat","First occurrence",DATA,4,SCAN,"ans","1","Index 0 misses → index 1 matches → stop."),
("repeat","Last occurrence",DATA,4,SCAN.replace("break;","").replace("first equal index and stop","latest equal index and continue"),"ans","2","Save 1 → overwrite with 2 → 7 and 9 miss."),
("repeat","All occurrences",DATA,4,"int hits[5],k=0;~Reserve space for up to five hits.|for(int i=0;i<n;i++) if(a[i]==x) hits[k++]=i;~Append every equal index and increase the hit count.","all","1 2","Skip 2 → store indices 1 and 2 → print the two saved positions."),
("repeat","Count occurrences",DATA,4,"int count=0;~No matches have been seen yet.|for(int i=0;i<n;i++) if(a[i]==x) count++;~Increment once per matching position.","count","2","The counter progresses through 0, 1, 2, 2, 2."),
("recursive","Recursive linear search",DATA,7,"int ans=find(a,0,n-1,x);~Search from index zero through the final position.","ans","3","Call at 0 → 1 → 2 → 3 → return 3 through all callers."),
("recursive","Sentinel linear search",DATA,8,"int ans=-1;~Assume absence.|if(n>0){~Only borrow an existing slot.|  int last=a[n-1],i=0;~Save the original tail.|  a[n-1]=x;~Guarantee a stopping point.|  while(a[i]!=x) i++;~Advance until equality.|  a[n-1]=last;~Restore the original array.|  if(i<n-1 || last==x) ans=i;~Reject an artificial final hit.|}~Leave empty input unchanged.","ans","-1","Save 9 → place 8 → stop at index 4 → restore 9 → reject the synthetic hit."),
("grid","2D row-major scan","8,5,2,1,9,6",9,"int ans=-1,cols=3;~Interpret the buffer as two rows of three.|for(int r=0;r<2 && ans<0;r++){~Visit rows until a hit.|  for(int c=0;c<cols;c++){~Visit each column.|    if(a[r*cols+c]==x){ans=r*cols+c;break;}~Store the flat offset of the first match.|  }~Finish this row.|}~End the matrix scan.","ans","4","Row 0 misses → row 1 column 0 misses → column 1 matches at offset 1×3+1=4."),
("halves","Iterative binary search",DATA,7,CLOSED+"|  if(a[m]<x) l=m+1; else h=m-1;~Discard the side excluded by ordering.|"+END,"ans","3","Probe 2 (4) → keep [3,4] → probe 3 (7)."),
("directions","Recursive binary search",DATA,7,"int ans=find(a,0,n-1,x);~Start with all indices eligible.","ans","3","Call [0,4] → midpoint 2 is small → call [3,4] → return 3."),
("directions","Descending search","9,7,4,4,2",7,CLOSED+"|  if(a[m]>x) l=m+1; else h=m-1;~Larger keys lie to the left.|"+END,"ans","1","Probe 2 → keep [0,1] → probe 0 → keep [1,1] → hit."),
("bounds","Lower bound",DATA,4,BOUND,"l","1","[0,5) → [0,2) → [0,1) → [1,1)."),
("bounds","Upper bound",DATA,4,UPPER,"l","3","[0,5) → [3,5) → [3,4) → [3,3)."),
("bounds","Search insert position",DATA,6,BOUND,"l","3","4 is too small → 9 qualifies → 7 qualifies → insert at 3."),
("duplicates","First sorted occurrence",DATA,4,BOUND,"l<n && a[l]==x ? l : -1","1","Probe 2 → 1 → 0 → confirm 4 at 1."),
("duplicates","Last sorted occurrence",DATA,4,UPPER,"l>0 && a[l-1]==x ? l-1 : -1","2","Probe 2 → 4 → 3 → upper bound 3 → confirm index 2."),
("neighbors","Floor",DATA,6,UPPER,"l>0 ? a[l-1] : -1","4","Upper bound 3 → predecessor index 2 → value 4. Here −1 denotes absence for positive inputs."),
("neighbors","Ceiling",DATA,6,BOUND,"l<n ? a[l] : -1","7","Lower bound 3 → value 7. Here −1 denotes absence for positive inputs."),
("rotation","Rotated search","6,7,9,1,3",1,CLOSED+"|  if(a[l]<=a[m]){~The left half is sorted.|    if(a[l]<=x && x<a[m]) h=m-1; else l=m+1;~Keep the left side only if it brackets the target.|  }else{~The right half is sorted.|    if(a[m]<x && x<=a[h]) l=m+1; else h=m-1;~Check the right interval instead.|  }~Complete the ordered-half test.|"+END,"ans","3","Probe 9 → 1 lies outside [6,9] → probe at 3 → hit."),
("structure","Peak index","2,4,8,7,5",0,"int l=0,h=n-1;~All positions are candidates.|while(l<h){~Keep at least one candidate.|  int m=l+(h-l)/2;~The next position exists because m is below h.|  if(a[m]<a[m+1]) l=m+1; else h=m;~Follow the uphill direction.|"+END,"l","2","8 exceeds 7 → keep [0,2] → 4 below 8 → keep [2,2]."),
("virtual","Integer square root","19",19,"int l=1,h=x,ans=0;~Zero is always feasible for nonnegative x.|while(l<=h){~Check positive candidates only.|  int m=l+(h-l)/2;~Halve the candidate interval.|  if(m<=x/m){ans=m;l=m+1;}~Record a feasible root and try larger.|  else h=m-1;~Discard roots that are too large.|"+END,"ans","4","10 fails → 5 fails → 2 passes → 3 passes → 4 passes."),
("capacity","First feasible speed","3,6,7,11",8,"int l=1,h=11;~The maximum pile is a feasible speed for eight hours.|while(l<h){~Stop at one speed.|  int m=l+(h-l)/2,hours=0;~Reset the cost for the new speed.|  for(int i=0;i<n;i++) hours+=(a[i]+m-1)/m;~Add each rounded-up pile time.|  if(hours<=x) h=m; else l=m+1;~Keep feasible speeds while seeking a smaller one.|"+END,"l","4","Speed 6 needs 6 hours → 3 needs 10 → 5 needs 8 → 4 needs 8."),
]
# A comparison and a last-feasible example for the remaining lessons.
DEMOS.append(("frequency","First unique value","4,2,4",0,"int ans=-1;~Assume every value repeats.|for(int i=0;i<n;i++){~Consider each original position.|  int count=0;~Start a new frequency.|  for(int j=0;j<n;j++) if(a[j]==a[i]) count++;~Count equal items by a second scan.|  if(count==1){ans=a[i];break;}~Stop at the earliest unique value.|}~Finish the outer scan.","ans","2","4 occurs twice → 2 occurs once → stop. This baseline uses quadratic time."))
DEMOS.append(("partition","Last feasible gap","1,2,4,8,9",3,"int l=0,h=a[n-1]-a[0];~Bound the separation by the entire span.|while(l<h){~Maintain a feasible lower bound.|  int m=l+(h-l+1)/2;~Round up so l can advance.|  int used=1,last=a[0];~Place the first cow.|  for(int i=1;i<n;i++) if(a[i]-last>=m){used++;last=a[i];}~Place each further cow as early as possible.|  if(used>=x) l=m; else h=m-1;~Retain the greatest feasible gap.|"+END,"l","3","Gap 4 fails → gap 2 fits → gap 3 fits at 1,4,8."))


def portable(key):
    result=[]
    for lesson,title,values,x,body,expr,output,run in DEMOS:
        if lesson!=key:
            continue
        code={}
        for language in ("C","C++","Java"):
            java=language=="Java"
            lines=[]
            notes=[]
            def emit(line,note):
                lines.append(line)
                notes.append(note)
            emit("class Main {" if java else "#include <stdio.h>","Declare the class." if java else "Import standard output.")
            if title.startswith("Recursive"):
                emit("static int find("+("int[] a" if java else "int a[]")+",int l,int h,int x){","Accept the array, endpoints and key.")
                emit("  if(l>h) return -1;","Reject an exhausted interval before reading data.")
                emit("  int m="+("l" if key=="recursive" else "l+(h-l)/2")+";","Probe the first candidate." if key=="recursive" else "Probe the midpoint.")
                emit("  if(a[m]==x) return m;","Return the matching index.")
                if key!="recursive":
                    emit("  if(a[m]>x) return find(a,l,m-1,x);","Recur left for smaller keys.")
                emit("  return find(a,m+1,h,x);","Return the remaining search result.")
                emit("}","End the recursive helper.")
            emit("public static void main(String[] args){" if java else "int main(void){","Begin execution.")
            emit("  "+("int[] a" if java else "int a[]")+"={"+values+"};","Initialize the demonstration input.")
            emit(f"  int n={len(values.split(','))},x={x};","Store the length and query parameter.")
            for part in body.replace("||","OR_SYMBOL").split("|"):
                line,note=part.replace("OR_SYMBOL","||").split("~")
                emit("  "+(line.replace("int hits[5],k=0;","int[] hits=new int[5]; int k=0;") if java else line),note)
            if expr=="all":
                emit('  for(int j=0;j<k;j++) '+('System.out.print((j==0?"":" ")+hits[j]);' if java else 'printf("%s%d",j==0?"":" ",hits[j]);'),"Print each saved index separated by spaces.")
            else:
                emit("  "+("System.out.println("+expr+");" if java else 'printf("%d\\n",'+expr+');'),"Display the result after applying any boundary guard.")
            emit("}}" if java else "}","Finish execution.")
            code[language]="\n".join(lines)
        result.append(dict(title=title,output=output,run=run,code=code,notes=notes))
    return result
