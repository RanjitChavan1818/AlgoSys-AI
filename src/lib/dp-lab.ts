import {integer,numbers,words,recorder,row,type Spec,type Vertex} from "./structure-lab"
export const dpChoices:Record<string,Spec>={
 "Call tree":["Call tree","5"],Memoization:["Memoization","6"],Tabulation:["Tabulation","7"],
 "House robber":["House robber","2 7 9 3 1"],"Decode ways":["Decode ways","226"],
 "Grid cost":["Grid cost","123 4#1 111"],"Grid paths":["Grid paths","111 1#1 111"],"Rolling row":["Rolling row","123 4#1 111"],
 Knapsack:["Knapsack","2 3 4 / 3 5 6",5],"Unbounded knapsack":["Unbounded knapsack","2 3 4 / 3 5 6",6],
 "Subset sum":["Subset sum","2 3 7 8",10],"Coin change":["Coin change","1 2 5",8],
 LCS:["LCS","abcde ace"],LIS:["LIS","3 1 4 2 5"],"Edit distance":["Edit distance","kitten sitting"],
 "Matrix chain":["Matrix chain","10 20 5 30"],"Stock states":["Stock states","2 5 1 4",0],
 "Tree rewards":["Tree rewards","3 2 3 1 3 1 1"],"Bitmask TSP":["Bitmask TSP","024 203 430"]
}
export function dpTrace(m:string,text:string,k:number){
 const {frames,push}=recorder(),tokens=words(text)
 if(!tokens.length||text.length>80)throw Error("Enter up to 80 characters.")
 const fmt=(x:number)=>Number.isFinite(x)?x:"∞"
 const table=(d:number[][],i:number,j:number,dep:number[][]=[],path:number[][]=[])=>d.map((r,y)=>row("Row "+y,r.map(fmt),Object.fromEntries(r.map((_,x)=>[x,i===y&&j===x?"now":dep.some(([a,b])=>a===y&&b===x)?"→":path.some(([a,b])=>a===y&&b===x)?"path":""]))))
 if(["Call tree","Memoization","Tabulation"].includes(m)){
 const n=integer(text.trim())
 if(n<0||n>8)throw Error("Fibonacci index 0–8 for the call comparison.")
 const memo=Array<number|string>(n+1).fill("·"),stack:number[]=[],nodes:Vertex[]=[],seen=new Set<number>()
 let calls=0
 function solve(i:number,parent?:number):number{
 const id=nodes.length;calls++;stack.push(i)
 nodes.push({id,parent,label:"F"+i,x:40+id*55,y:stack.length*58,visited:seen.has(i)})
 const log=(line:string,action:string,count:string,out="")=>push(line,action,[row("Active arguments",stack),row("Memo",memo)],out,count,nodes.map(x=>({...x,active:x.id===id})))
 log("call F(i)",seen.has(i)?"Repeated subproblem "+i:"First visit to "+i,"calls");seen.add(i)
 let v:number
 if(m==="Memoization"&&typeof memo[i]==="number"){v=Number(memo[i]);log("return memo[i]","Reuse "+v,"hits")}
 else{if(m==="Memoization")log("compute missing state","No cached F("+i+")","misses")
 v=i<2?i:solve(i-1,id)+solve(i-2,id)
 if(m==="Memoization")memo[i]=v}
 log("return value","F("+i+") = "+v,"returns",String(v));stack.pop();return v
 }
 const cost=[1,1];for(let i=2;i<=n;i++)cost[i]=1+cost[i-1]!+cost[i-2]!
 if(m==="Tabulation")for(let i=0;i<=n;i++){memo[i]=i<2?i:Number(memo[i-1])+Number(memo[i-2]);push("F[i] = F[i−1] + F[i−2]",i<2?"Base case":"Add previous two values",[row("Table",memo,{[i]:"now",[i-1]:"prev",[i-2]:"prev"})],memo[i],"states")}
 else{const v=solve(n);push("compare calls","Plain "+cost[n]+" · memoized "+(n<2?1:2*n-1)+" · actual "+calls,[row("Memo",memo)],v,"comparisons",nodes)}
 }else if(m.startsWith("Grid")||m==="Rolling row"){
 const w=tokens[0]!.length,h=tokens.length,count=m==="Grid paths"
 if(w>8||h>8||tokens.some(x=>x.length!==w||/[^0-9#]/.test(x)))throw Error("Use equal rows of digits and # obstacles up to 8 × 8.")
 const d=Array.from({length:h},()=>Array<number>(w).fill(count?0:Infinity)),rolling=Array<number>(w).fill(Infinity),path:number[][]=[]
 const show=(i:number,j:number,s:string)=>push(count?"ways = up + left":"cost = cell + min(up,left)",s,[row("Board",tokens),...(m==="Rolling row"?[row("Rolling costs",rolling.map(fmt),{[j]:"now"})]:table(d,i,j,[[i-1,j],[i,j-1]],path))],fmt(d[h-1]![w-1]!),"cells")
 for(let i=0;i<h;i++)for(let j=0;j<w;j++){
 const c=tokens[i]![j]!,off=count?0:Infinity,up=m==="Rolling row"?rolling[j]!:d[i-1]?.[j]??off,left=(m==="Rolling row"?rolling[j-1]:d[i]![j-1])??off
 rolling[j]=d[i]![j]=c==="#"?off:!i&&!j?count?1:+c:count?up+left:+c+Math.min(up,left)
 show(i,j,c==="#"?"Blocked cell":!i&&!j?"Seed origin":"↑ "+fmt(up)+" and ← "+fmt(left)+" → "+fmt(rolling[j]!))
 }
 if(!count&&m!=="Rolling row"&&Number.isFinite(d[h-1]![w-1])){
 let i=h-1,j=w-1
 while(true){path.push([i,j]);show(i,j,"Trace cheapest route "+i+","+j);if(!i&&!j)break
 if(!j||i&&d[i-1]![j]!<=d[i]![j-1]!)i--;else j--}
 }
 }else if(m==="LCS"||m==="Edit distance"){
 const [s,t]=tokens,edit=m==="Edit distance"
 if(!s||!t||tokens.length!==2||!/^[a-zA-Z]{1,12}$/.test(s)||!/^[a-zA-Z]{1,12}$/.test(t))throw Error("Enter two words up to 12 letters each.")
 const d=Array.from({length:s.length+1},(_,i)=>Array.from({length:t.length+1},(_,j)=>edit&&(!i||!j)?i+j:0))
 for(let i=1;i<=s.length;i++)for(let j=1;j<=t.length;j++){
 const same=s[i-1]===t[j-1],diag=d[i-1]![j-1]!,up=d[i-1]![j]!,left=d[i]![j-1]!
 d[i]![j]=same?diag+(edit?0:1):edit?1+Math.min(diag,up,left):Math.max(up,left)
 push(same?edit?"copy diagonal":"1 + diagonal":edit?"1 + min(insert,delete,replace)":"max(up,left)",s[i-1]+" vs "+t[j-1]+" → "+d[i]![j],table(d,i,j,same?[[i-1,j-1]]:[[i-1,j],[i,j-1],...(edit?[[i-1,j-1]]:[])]),d[i]![j],"cells")}
 if(!edit){let i=s.length,j=t.length,answer="";while(i&&j){
 if(s[i-1]===t[j-1]){answer=s[i-1]+answer;i--;j--}else if(d[i-1]![j]!>=d[i]![j-1]!)i--;else j--
 push("trace optimum","Reconstruct LCS",table(d,i,j),answer||"EMPTY","traceback")}}
 }else if(m==="Bitmask TSP"){
 const n=tokens.length
 if(n<2||n>6||tokens.some(t=>t.length!==n||/\D/.test(t)))throw Error("Enter a square digit matrix of size 2–6.")
 const d=Array.from({length:1<<n},()=>Array<number>(n).fill(Infinity));d[1]![0]=0
 const bits=(i:number)=>i.toString(2).padStart(n,"0")
 for(let mask=1;mask<1<<n;mask++)for(let u=0;u<n;u++)if(Number.isFinite(d[mask]![u]))for(let v=1;v<n;v++)if(!(mask&(1<<v))){
 const next=mask|(1<<v),x=d[mask]![u]!+Number(tokens[u]![v])
 if(x<d[next]![v]!){d[next]![v]=x;push("add unvisited city",u+" → "+v+" costs "+x+" so far",[row(bits(mask),d[mask]!.map(fmt)),row(bits(next),d[next]!.map(fmt),{[v]:"end"})],x,"updates")}}
 const last=d.at(-1)!;push("return to zero","Include the closing edge",[row("Full mask",last.map(fmt))],Math.min(...last.map((x,i)=>x+Number(tokens[i]![0]))))
 }else if(m==="Decode ways"){
 if(!/^\d{1,20}$/.test(text))throw Error("Enter 1–20 digits.")
 const d=[1];for(let i=0;i<text.length;i++){const pair=Number(text.slice(i-1,i+1)),one=text[i]!=="0"?d[i]!:0,two=i&&pair>=10&&pair<=26?d[i-1]!:0;d.push(one+two)
 push("add legal one and two digit endings",one+" + "+two,[row("Prefix lengths",d,{[i+1]:"now"})],one+two,"states")}
 }else{
 const [raw,values,...extra]=text.split("/"),a=numbers(raw!),n=a.length
 if(!n||extra.length||values!==undefined&&!m.toLowerCase().includes("knapsack"))throw Error("Check the input format.")
 if(dpChoices[m]![2]!==undefined&&(!Number.isInteger(k)||k<0||k>20))throw Error("Parameter must be 0–20.")
 if(m==="Matrix chain"){
 if(n<2||n>9||a.some(x=>x<=0))throw Error("Enter 2–9 positive dimensions.")
 const d=Array.from({length:n-1},()=>Array<number>(n-1).fill(0))
 for(let size=2;size<n;size++)for(let i=0;i<n-size;i++){const j=i+size-1;d[i]![j]=Infinity
 for(let r=i;r<j;r++){const x=d[i]![r]!+d[r+1]![j]!+a[i]!*a[r+1]!*a[j+1]!
 d[i]![j]=Math.min(d[i]![j]!,x);push("minimize left + right + merge","Split after "+r+" · candidate "+x,table(d,i,j,[[i,r],[r+1,j]]),d[i]![j],"splits")}}
 push("return cost","Optimal chain",table(d,0,n-2),d[0]![n-2])
 }else if(m==="Tree rewards"){
 const take=Array<number>(2*n+2).fill(0),skip=take.slice()
 for(let i=n-1;i>=0;i--){const l=2*i+1,r=l+1;take[i]=a[i]!+skip[l]!+skip[r]!;skip[i]=Math.max(take[l]!,skip[l]!)+Math.max(take[r]!,skip[r]!)
 push("take = value + child skips","Compare take "+take[i]+" and skip "+skip[i],[row("Take",take.slice(0,n),{[i]:"now"}),row("Skip",skip.slice(0,n))],Math.max(take[i]!,skip[i]!),"nodes",a.map((v,id)=>{const level=Math.floor(Math.log2(id+1));return {id,parent:id?Math.floor((id-1)/2):undefined,label:String(v),x:(id+1.5-2**level)*Math.max(60,2**(Math.floor(Math.log2(n))-level)*60),y:35+level*64,active:i===id,visited:id>i}}))}
 }else if(m==="Stock states"){
 let cash=0,hold=-Infinity
 a.forEach((v,i)=>{const old=cash;cash=Math.max(cash,hold+v-k);hold=Math.max(hold,old-v);push("compare wait, buy and sell","Price "+v+" · sale fee "+k,[row("Prices",a,{[i]:"now"}),row("Cash / hold",[cash,hold])],cash,"days")})
 }else if(m==="LIS"||m==="House robber"){
 const lis=m==="LIS",d:number[]=[],prev:number[]=[]
 a.forEach((v,i)=>{let best=lis?1:(d[i-1]??0),p=-1
 if(lis){for(let j=0;j<i;j++)if(a[j]!<v&&d[j]!+1>best){best=d[j]!+1;p=j}}
 else{const pick=(d[i-2]??0)+v;if(pick>best){best=pick;p=i-2}}
 d.push(best);prev.push(p);push(lis?"extend smaller predecessors":"max(skip,pick)",lis?"Best ending here "+best:"Skip "+(d[i-1]??0)+" vs pick "+((d[i-2]??0)+v),[row("Input",a),row("DP",d,{[i]:"now"})],lis?Math.max(...d):best,"states")})
 const chosen:number[]=[]
 for(let i=lis?d.indexOf(Math.max(...d)):n-1;i>=0;){if(!lis&&d[i]===(d[i-1]??0))i--;else{chosen.unshift(i);i=prev[i]!}}
 push("follow choices","Selected indices "+chosen.join(", "),[row("Chosen",a,Object.fromEntries(chosen.map(i=>[i,"take"]))),row("DP",d)],lis?Math.max(...d):d.at(-1),"traceback")
 }else{
 const coin=m==="Coin change",subset=m==="Subset sum",repeat=coin||m==="Unbounded knapsack",v=coin?a.map(()=>1):subset?a:numbers(values??"")
 if(a.some(x=>x<=0)||n!==v.length)throw Error("Use positive weights and one value per weight.")
 const d=[Array.from({length:k+1},(_,j)=>coin&&j?Infinity:0)]
 for(let i=1;i<=n;i++){
 d.push(d[i-1]!.slice());const w=a[i-1]!
 for(let j=0;j<=k;j++){const r=repeat?i:i-1,skip=d[i-1]![j]!,pick=j>=w?d[r]![j-w]!+v[i-1]!:(coin?Infinity:-Infinity)
 d[i]![j]=coin?Math.min(skip,pick):Math.max(skip,pick)
 push(coin?"min(skip, 1 + previous)":"max(skip, value + previous)","Item "+i+" · capacity "+j+" · skip "+fmt(skip)+" · pick "+(j<w?"unavailable":fmt(pick)),table(d,i,j,[[i-1,j],[r,j-w]]),d[i]![j],"cells")}}
 const chosen:number[]=[];let j=k
 for(let i=n;i>0;){if(d[i]![j]===d[i-1]![j])i--;else{chosen.push(i-1);j-=a[i-1]!;if(!repeat)i--}}
 const ans=d[n]![k]!
 push("trace chosen items","Input indices "+(chosen.join(" ")||"none"),table(d,n,k),subset?String(ans===k):Number.isFinite(ans)?ans:"Impossible","traceback")
 }
 }
 return frames
}
