"""Small, equivalent integer examples, compiled from shared C-family statements."""
SAMPLES = [
("8,3,8","a[1]=6;","a[1]",6),
("4,7,9,2,6,5","int row=1,col=2,width=3;","a[row*width+col]",5),
("1,4,5,0","for(int i=3;i>1;i--) a[i]=a[i-1];\na[1]=7;","a[2]",4),
("-4,-3,-7","int best=a[0];\nfor(int i=1;i<3;i++) if(a[i]>best) best=a[i];","best",-3),
("1,3,6,8","int lo=0,hi=4;\nwhile(lo<hi){int m=lo+(hi-lo)/2; if(a[m]<6) lo=m+1; else hi=m;}","lo",2),
("4,1,3","for(int i=0;i<2;i++){if(a[i]>a[i+1]){int x=a[i];a[i]=a[i+1];a[i+1]=x;}}","a[2]",4),
("1,2,3,4","for(int i=0;i<2;i++){int x=a[i];a[i]=a[3-i];a[3-i]=x;}","a[0]",4),
("2,-1,3","int total=0;\nfor(int l=0;l<3;l++){int s=0;for(int r=l;r<3;r++){s+=a[r]; total+=s;}}","total",11),
("3,-2,5,4","for(int i=1;i<4;i++) a[i]+=a[i-1];","a[3]-a[0]",7),
("1,3,5,8","int l=0,r=3;\nwhile(l<r && a[l]+a[r]!=11){if(a[l]+a[r]<11) l++; else r--;}","l<r?l:-1",1),
("-3,5,2,-1","int s=a[0]+a[1],best=s;\nfor(int i=2;i<4;i++){s+=a[i]-a[i-2]; if(s>best) best=s;}","best",7),
("4,-6,3,5","int cur=a[0],best=cur;\nfor(int i=1;i<4;i++){cur=(cur>0?cur:0)+a[i]; if(cur>best) best=cur;}","best",8),
("2,1,3,2","int n=0;\nfor(int i=0;i<4;i++) if(a[i]==2)n++;","n",2),
("1,2,3,4","int sum=0;\nfor(int i=0;i<2;i++) sum+=a[2*i+i];","sum",5),
("2,1,2,3,2","int votes=0,c=0;\nfor(int i=0;i<5;i++){if(votes==0)c=a[i];votes+=(a[i]==c?1:-1);}\nint count=0;for(int i=0;i<5;i++)if(a[i]==c)count++;","count>2?c:-1",2),
("2,4,6,8,10","int cap=1,copies=0;\nfor(int i=0;i<5;i++){if(i==cap){copies+=cap;cap*=2;}}","copies",7),
]


def portable(position):
    values,steps,out,answer=SAMPLES[position-1]
    body="int a[]={"+values+"};\n    "+steps.replace("\n","\n    ")
    return {
        "C":'#include <stdio.h>\nint main(void){\n    '+body+'\n    printf("%d\\n", '+out+');\n    return 0;\n}',
        "C++":'#include <iostream>\nint main(){\n    '+body+'\n    std::cout << ('+out+') << "\\n";\n}',
        "Java":'class Main {\n  public static void main(String[] args){\n    '+body+'\n    System.out.println('+out+');\n  }\n}',
        "output":str(answer)
    }

