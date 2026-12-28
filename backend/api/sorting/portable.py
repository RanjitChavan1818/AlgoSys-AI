"""Line-aligned Java, C and C++ demonstrations on the same four keys."""
BODIES={
"bubble":"""for(int end=n-1;end>0;end--){|Shrink the active prefix by one each pass.
  int changed=0;|Start this pass with no swaps.
  for(int j=0;j<end;j++){|Visit adjacent pairs whose right index stays within the prefix.
    if(a[j]>a[j+1]){|Only exchange a strict inversion.
      int t=a[j]; a[j]=a[j+1]; a[j+1]=t;|Save the left value while reversing the pair.
      changed=1;|Remember that this pass moved an item.
    }|Finish the inversion test.
  }|The maximum is now at end.
  if(changed==0) break;|A clean pass proves order.
}|Finish the outer loop.""",
"selection":"""for(int i=0;i<n-1;i++){|Choose the next prefix position.
  int b=i;|Treat the first suffix item as the minimum.
  for(int j=i+1;j<n;j++){|Inspect each remaining position.
    if(a[j]<a[b]) b=j;|Remember the first smaller candidate.
  }|The minimum index is now known.
  if(i!=b){int t=a[i]; a[i]=a[b]; a[b]=t;}|Exchange only distinct slots.
}|The final item is already in place.""",
"insertion":"""for(int i=1;i<n;i++){|Extend the sorted prefix by one.
  int key=a[i],j=i;|Save the incoming key and its slot.
  while(j>0 && a[j-1]>key){|Look left only if a predecessor exists.
    a[j]=a[j-1];|Shift the larger predecessor right.
    j--;|Move the empty slot left.
  }|All earlier keys are at most the saved key.
  a[j]=key;|Fill the slot without crossing ties.
}|Finish all insertions.""",
"merge":"""int tmp[4];|Allocate a reusable buffer for this four-item example.
sort(a,tmp,0,n);|Sort the full half-open interval.""",
"quick":"""sort(a,0,n-1);|Pass inclusive endpoints to the recursive sorter.""",
"heap":"""for(int i=n/2-1;i>=0;i--) sift(a,i,n);|Restore subtrees from the last parent up to the root.
for(int end=n-1;end>0;end--){|Reserve one more suffix slot per extraction.
  int t=a[end]; a[end]=a[0]; a[0]=t;|Put the maximum in the reserved slot.
  sift(a,0,end);|Repair only the remaining live heap.
}|The final root is the smallest key.""",
}
HELPERS={
"merge":"""static void sort(int a[],int tmp[],int l,int r){|Accept a shared scratch buffer and a half-open range.
  if(r-l<=1) return;|Stop with fewer than two items.
  int m=l+(r-l)/2;|Choose a midpoint within the range.
  sort(a,tmp,l,m);|Order the left run.
  sort(a,tmp,m,r);|Order the right run.
  int i=l,j=m,k=l;|Initialize both readers and the buffer writer.
  while(i<m && j<r){|Compare heads while both exist.
    if(a[i]<=a[j]) tmp[k++]=a[i++];|Copy the left key on ties and advance.
    else tmp[k++]=a[j++];|Otherwise take the smaller right key.
  }|At least one run is exhausted.
  while(i<m) tmp[k++]=a[i++];|Drain any left tail.
  while(j<r) tmp[k++]=a[j++];|Drain any right tail.
  for(k=l;k<r;k++) a[k]=tmp[k];|Copy the merged range back.
}|Return to the parent merge.""",
"quick":"""static void sort(int a[],int l,int r){|Accept an inclusive range.
  if(l>=r) return;|Stop on empty ranges and singletons.
  int p=a[r],b=l;|Use the final pivot and start the accepted region empty.
  for(int j=l;j<r;j++){|Probe every non-pivot item.
    if(a[j]<=p){|Accept an item on the left side.
      int t=a[b]; a[b]=a[j]; a[j]=t;|Move it to the next accepted slot.
      b++;|Advance the partition boundary.
    }|Leave larger values on the other side.
  }|All non-pivot keys are classified.
  int t=a[b]; a[b]=a[r]; a[r]=t;|Place the pivot permanently.
  sort(a,l,b-1);|Sort only the left partition.
  sort(a,b+1,r);|Sort only the right partition.
}|Return after both sides are ordered.""",
"heap":"""static void sift(int a[],int i,int n){|Repair a subtree inside a heap of size n.
  while(2*i+1<n){|Continue while at least a left child exists.
    int c=2*i+1;|Start with the left child.
    if(c+1<n && a[c+1]>a[c]) c++;|Choose the larger existing child.
    if(a[i]>=a[c]) break;|Stop if both child relations already hold.
    int t=a[i]; a[i]=a[c]; a[c]=t;|Promote the larger child.
    i=c;|Follow the displaced key downward.
  }|The displaced item has settled.
}|Return to heap construction or extraction.""",
}
RUN={
"bubble":"4 1 3 2 → 1 3 2 4 → 1 2 3 4 → clean pass.",
"selection":"Minimum 1 at index 1 → 1 4 3 2 → minimum 2 at index 3 → 1 2 3 4 → leave 3 in place.",
"insertion":"Insert 1 before 4 → 1 4 3 2. Insert 3 before 4 → 1 3 4 2. Shift 4 and 3 for 2 → 1 2 3 4.",
"merge":"Split [4,1] and [3,2] to singletons → merge into [1,4] and [2,3] → take 1, 2, 3 then drain 4.",
"quick":"Pivot 2 accepts 1 → 1 4 3 2 → place 2 at index 1 → 1 2 3 4. Pivot 4 accepts 3 in the right range.",
"heap":"Build 4 2 3 1 → extract 4 and restore 3 2 1 → extract 3 and restore 2 1 → extract 2, leaving 1.",
}


def portable(key):
    programs={}
    for lang in ("Java","C","C++"):
        java=lang=="Java"
        lines=[]
        notes=[]
        def emit(code,note):
            lines.append(code)
            notes.append(note)
        emit("class Main {" if java else "#include <stdio.h>","Declare the program class." if java else "Make formatted output available.")
        for line in HELPERS.get(key,"").splitlines():
            emit(*line.split("|"))
        emit("public static void main(String[] args){" if java else "int main(void){","Start the program.")
        emit("  int a[]={4,1,3,2};","Create the four input values.")
        emit("  int n=4;","Set the number of elements.")
        for line in BODIES[key].splitlines():
            code,note=line.split("|")
            if java:
                code=code.replace("int tmp[4];","int[] tmp=new int[4];")
            emit("  "+code,note)
        emit("  for(int k=0;k<n;k++){","Visit the resulting keys in order.")
        emit('    System.out.print((k==0?"":" ")+a[k]);' if java else '    printf("%s%d",k==0?"":" ",a[k]);',"Print one value with a separator after the first.")
        emit("  }","End the output loop.")
        emit("}}" if java else "}","End the program.")
        programs[lang]="\n".join(lines)
    return dict(code=programs,notes=notes,run=RUN[key],output="1 2 3 4",title=key.title()+" Sort")
