import {recorder,row,words,integer,type Spec,type Row} from "./structure-lab"
const network="U 6 0-1:4 0-2:1 2-1:2 1-3:3 3-4:1",dag="D 5 0-1:4 0-2 2-1:2 1-3 2-4",cycle="D 5 0-1 1-2 2-0 2-3 3-4 4-3"
export const graphChoices:Record<string,Spec>={}
for(const m of ["Graph builder","Components","Graph BFS","Graph DFS","Cycle detection","Grid BFS","Grid DFS","Dijkstra","Bellman-Ford","Floyd-Warshall","Prim","Kruskal","DSU","Kahn","Kosaraju","Bridges","Articulation points"]){
graphChoices[m]=[m,m.startsWith("Grid")?"1101 0101 1000":m==="Bellman-Ford"?dag.replace("2-1:2","2-1:-2"):["Kahn","Dijkstra","Floyd-Warshall"].includes(m)?dag:["Cycle detection","Kosaraju"].includes(m)?cycle:network]
}
export type Edge={a:number,b:number,w:number}
export function parseGraph(text:string){
 const [kind,size,...parts]=words(text),n=integer(size??""),directed=kind==="D"
 if(!["U","D"].includes(kind??"")||n<1||n>9||parts.length>22)throw Error("Use U or D, 1–9 vertices and at most 22 edges.")
 const edges=parts.map(t=>{const match=/^(\d)-(\d)(?::(-?\d{1,2}))?$/.exec(t)
 if(!match||+match[1]!>=n||+match[2]!>=n)throw Error("Use u-v or u-v:weight with valid vertex IDs and weights −99 to 99.")
 return {a:+match[1]!,b:+match[2]!,w:Number(match[3]??1)}})
 return {n,edges,directed}
}
export function graphTrace(m:string,text:string){
 const {frames,push}=recorder()
 if(m.startsWith("Grid")){
 const grid=words(text),w=grid[0]?.length??0
 if(!w||w>8||grid.length>8||grid.some(s=>s.length!==w||/[^01]/.test(s)))throw Error("Use up to eight equal binary rows of width 1–8.")
 const cells=grid.join("").split(""),q:number[]=[],dfs=m==="Grid DFS"
 let count=0
 function step(i:number,line:string){push(line,"Island count "+count,[...grid.map((_,r)=>row("Row "+r,cells.slice(r*w,r*w+w),r===Math.floor(i/w)?{[i%w]:"now"}:{})),row(dfs?"Stack · cell IDs":"Queue · cell IDs",q)],count)}
 step(-1,"scan land")
 cells.forEach((v,i)=>{if(v!=="1")return
 count++;q.push(i);cells[i]="•"
 while(q.length){const j=(dfs?q.pop():q.shift())!;cells[j]="✓"
 for(const t of [j-w,j+w,j%w?j-1:-1,j%w<w-1?j+1:-1])if(cells[t]==="1"){cells[t]="•";q.push(t)}
 step(j,dfs?"pop and push unseen land":"dequeue and enqueue unseen land")}})
 return frames
 }
 const {n,edges,directed}=parseGraph(text),ids=Array.from({length:n},(_,i)=>i)
 if(["Kahn","Kosaraju"].includes(m)&&!directed)throw Error("Use a directed graph (D).")
 if(["Prim","Kruskal","DSU","Components","Bridges","Articulation points"].includes(m)&&directed)throw Error("Use an undirected graph (U).")
 if(m==="Dijkstra"&&edges.some(e=>e.w<0))throw Error("Dijkstra requires nonnegative weights.")
 const arcs=edges.flatMap(({a,b,w},i)=>directed?[{a,b,w,i}]:[{a,b,w,i},{a:b,b:a,w,i}])
 const adj=ids.map(u=>arcs.filter(e=>e.a===u)),seen=new Set<number>(),selected=new Set<number>(),rejected=new Set<number>()
 const group=ids.map(()=>-1),seq:number[]=[],q:number[]=[]
 let output="",reverse=false
 function step(u:number,line:string,action:string,rows:Row[]=[],edge=-1,count="operations"){
 const nodes=ids.map(id=>({id,x:235+175*Math.sin(2*Math.PI*id/n),y:235-175*Math.cos(2*Math.PI*id/n),label:String(id),active:id===u,visited:seen.has(id),edge:group[id]!>=0?"C"+group[id]:undefined}))
 push(line,action,rows,output||seq.join(" "),count,nodes)
 frames.at(-1)!.arcs=edges.map(({a,b,w},i)=>({a:reverse?b:a,b:reverse?a:b,w,directed,state:selected.has(i)?"selected":rejected.has(i)?"rejected":edge===i?"current":"idle"}))
 }
 const pretty=(v:number)=>Number.isFinite(v)?v:"∞"
 const queue=()=>row("Queue",q)
 if(m==="Graph builder"){
 const data=ids.map(i=>row("Matrix "+i,ids.map(j=>adj[i]!.filter(e=>e.b===j).map(e=>e.w).join(",")||"·")))
 ids.forEach(i=>{seen.add(i);step(i,"read adjacency row","Vertex "+i+" · "+(directed?"outdegree ":"degree ")+adj[i]!.length+(directed?" · indegree "+arcs.filter(e=>e.b===i).length:""),[...data,...ids.map(j=>row("Neighbors of "+j,adj[j]!.map(e=>e.b+":"+e.w)))])})
 }else if(m==="Graph BFS"||m==="Components"){
 let c=0
 for(const i of ids)if(!seen.has(i)){seen.add(i);group[i]=++c;q.push(i)
 step(i,"enqueue root","Start component "+c,[queue()])
 while(q.length){const u=q.shift()!;seq.push(u);for(const e of adj[u]!)if(!seen.has(e.b)){seen.add(e.b);group[e.b]=c;selected.add(e.i);q.push(e.b)}
 step(u,"dequeue and discover neighbors","Visit "+u,[queue()])}}
 if(m==="Components"){output=String(c);step(-1,"return count","Connected components")}
 }else if(["Graph DFS","Cycle detection","Bridges","Articulation points","Kosaraju"].includes(m)){
 const tin=ids.map(()=>-1),low=tin.slice(),finish:number[]=[],cut=new Set<number>(),bridges:number[]=[],active=new Set<number>()
 let clock=0,cyclic=false
 const rows=()=>[row("Call stack",q),row("Discovery",tin),row("Low · undirected",low),row("Finish order",finish)]
 function dfs(u:number,parent=-1){
 seen.add(u);active.add(u);q.push(u);seq.push(u);tin[u]=low[u]=clock++;let children=0
 step(u,"enter(u)","Discover "+u,rows())
 for(const e of adj[u]!){if(!directed&&e.i===parent)continue
 const v=e.b
 if(!seen.has(v)){children++;dfs(v,e.i)
 if(!directed){low[u]=Math.min(low[u]!,low[v]!)
 if(low[v]!>tin[u]!){bridges.push(e.i);if(m==="Bridges")selected.add(e.i)}
 if(parent!==-1&&low[v]!>=tin[u]!)cut.add(u)}
 step(u,"resume parent","Return from "+v,rows(),e.i)
 }else if(!directed||active.has(v)){cyclic=true;if(!directed)low[u]=Math.min(low[u]!,tin[v]!)
 step(u,"inspect back edge","Cycle through "+v,rows(),e.i)}
 }
 if(parent===-1&&children>1)cut.add(u)
 active.delete(u);q.pop();finish.push(u);step(u,"finish(u)","Backtrack from "+u,rows())
 }
 for(const i of ids)if(!seen.has(i))dfs(i)
 if(m==="Kosaraju"){
 reverse=true;seen.clear();seq.length=0;let c=0
 function assign(u:number){seen.add(u);group[u]=c;step(u,"DFS on transpose","Assign SCC "+c,[row("Component",group),row("Remaining finish order",finish)])
 for(const e of arcs)if(e.b===u&&!seen.has(e.a))assign(e.a)}
 while(finish.length){const u=finish.pop()!;if(!seen.has(u)){c++;assign(u)}}
 output=String(c)
 }else if(m==="Cycle detection")output=cyclic?"Cycle":"Acyclic"
 else if(m==="Bridges")output=bridges.map(i=>edges[i]!.a+"-"+edges[i]!.b).join(" ")||"None"
 else if(m==="Articulation points"){seen.clear();cut.forEach(v=>seen.add(v));output=[...cut].join(" ")||"None"}
 step(-1,"return result",m+" complete")
 }else if(m==="Kahn"){
 const d=ids.map(i=>arcs.filter(e=>e.b===i).length)
 q.push(...ids.filter(i=>!d[i]))
 const state=()=>[queue(),row("Indegree",d)]
 step(-1,"enqueue sources","Initialize incoming counts",state())
 while(q.length){const u=q.shift()!;seq.push(u);seen.add(u);step(u,"emit u","Process "+u,state())
 for(const e of adj[u]!){d[e.b]!--;if(!d[e.b])q.push(e.b);step(e.b,"indegree[v] -= 1","Remove dependency on "+u,state(),e.i)}}
 if(seq.length<n)output="Cycle"
 step(-1,"check emitted count","Emitted "+seq.length+" of "+n,state())
 }else if(m==="Floyd-Warshall"){
 const d=ids.map(i=>ids.map(j=>Math.min(i===j?0:Infinity,...adj[i]!.filter(e=>e.b===j).map(e=>e.w))))
 const table=(i=-1,j=-1)=>d.map((a,r)=>row("From "+r,a.map(pretty),r===i?{[j]:"update"}:{}))
 step(-1,"initialize distances","Direct routes",table())
 for(const k of ids){step(k,"allow intermediate k","Allow "+k,table())
 for(const i of ids)for(const j of ids){const x=d[i]![k]!+d[k]![j]!
 if(x<d[i]![j]!){d[i]![j]=x;step(k,"D[i,j] = D[i,k] + D[k,j]",i+" via "+k+" to "+j+" = "+x,table(i,j),-1,"updates")}}}
 output=ids.some(i=>d[i]![i]!<0)?"Negative cycle":"All pairs";step(-1,"inspect diagonal",output,table())
 }else if(m==="Dijkstra"||m==="Bellman-Ford"){
 const d=ids.map(i=>i===0?0:Infinity),parent=ids.map(()=>-1),heap:[number,number][]=[]
 const state=()=>[row("Distance",d.map(pretty)),row("Parent",parent),...(m==="Dijkstra"?[row("Min priority · cost:vertex",heap.map(e=>e.join(":")))]:[])]
 const relax=(e:typeof arcs[number])=>{const {a,b,w,i}=e,x=d[a]!+w
 if(x>=d[b]!)return false
 d[b]=x;parent[b]=a
 if(m==="Dijkstra"){heap.push([x,b]);heap.sort((a,b)=>a[0]-b[0])}
 step(b,"relax(u,v)",d[a]+" via edge weight "+w+" gives "+x,state(),i,"updates");return true}
 if(m==="Dijkstra"){heap.push([0,0]);step(0,"offer source","Start at zero",state())
 while(heap.length){const [cost,u]=heap.shift()!;if(cost!==d[u])continue;seen.add(u);step(u,"extract minimum","Finalize "+u,state());adj[u]!.forEach(relax)}}
 else for(let i=1;i<n;i++){let changed=false;step(-1,"sweep edges","Pass "+i,state());for(const e of arcs)if(relax(e))changed=true;if(!changed)break}
 const bad=arcs.find(e=>d[e.a]!+e.w<d[e.b]!)
 if(!bad)for(const e of arcs)if(parent[e.b]===e.a&&d[e.a]!+e.w===d[e.b])selected.add(e.i)
 output=bad?"Reachable negative cycle":d.map(pretty).join(" ");step(-1,"check distances",bad?"An edge still improves":"Shortest paths from 0",state(),bad?.i)
 }else{
 const p=ids.slice(),size=ids.map(()=>1)
 let total=0
 const state=()=>m==="Prim"?[row("Included",[...seen])]:[row("DSU parent",p),row("Root sizes",size)]
 function find(u:number):number{if(p[u]===u)return u;const root=find(p[u]!);if(p[u]!==root){p[u]=root;step(u,"parent[u] = root","Compress path",state())}return root}
 const sorted=edges.map((e,i)=>({...e,i})).sort((a,b)=>a.w-b.w)
 step(-1,"initialize forest","Green edges accepted, red rejected",state())
 function take(e:typeof sorted[number],ok:boolean){(ok?selected:rejected).add(e.i);if(ok)total+=e.w;output=String(total);step(e.b,ok?"accept edge":"reject cycle",(ok?"Accept ":"Reject ")+e.a+"–"+e.b+" · total "+total,state(),e.i,"edges")}
 if(m==="Prim"){for(const root of ids)if(!seen.has(root)){seen.add(root);step(root,"start component","Root "+root,state())
 while(true){const e=sorted.find(e=>seen.has(e.a)!==seen.has(e.b));if(!e)break;seen.add(e.a);seen.add(e.b);take(e,true)}}
 for(const e of sorted)if(!selected.has(e.i))take(e,false)}
 else for(const e of sorted){let x=find(e.a),y=find(e.b);if(size[x]!<size[y]!)[x,y]=[y,x];if(x!==y){p[y]=x;size[x]!+=size[y]!;size[y]=0}take(e,x!==y)}
 output=String(total);step(-1,"return forest weight","Accepted "+selected.size+" edges",state())
 }
 return frames
}
