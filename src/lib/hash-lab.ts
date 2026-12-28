import {recorder,row,integer,numbers,words,type Spec} from "./structure-lab"
export const hashChoices:Record<string,Spec>={}
for(const mode of ["Hash buckets","Rehash","Map operations","Set operations","Chaining","Linear probing","Quadratic probing","Double hashing"]){
 hashChoices[mode]=[mode,mode==="Map operations"?"2:4 7:5 2:8 ?2 !2 ?7":"2 7 12 4 !2 ?7 17",5]
}
Object.assign(hashChoices,{
 "Frequency map":["Frequency map","3 1 3 2 2 3"],
 "Two Sum":["Two Sum","2 4 7 1",9],
 "Prefix counts":["Prefix counts","1 -1 2 1 1",2],
 "Consecutive run":["Consecutive run","4 1 8 3 2"],
 "Distinct substring":["Distinct substring","abbaac"],
 "Rolling hash":["Rolling hash","abacaba aba"]
})
export function hashTrace(m:string,text:string,k:number){
 const {frames,push}=recorder(),tokens=words(text)
 if(!tokens.length||tokens.length>20||text.length>90)throw Error("Use 1–20 tokens and up to 90 characters.")
 if(m==="Rolling hash"){
 const [s,t]=tokens
 if(tokens.length!==2||!s||!t||!/^[a-z]+$/.test(s+t)||t.length>s.length)throw Error("Enter lowercase text and a nonlonger pattern.")
 const mod=101,b=31,h=(x:string)=>[...x].reduce((a,c)=>(a*b+c.charCodeAt(0))%mod,0)
 const hits:number[]=[],target=h(t)
 let power=1,v=h(s.slice(0,t.length))
 for(let i=1;i<t.length;i++)power=power*b%mod
 for(let i=0;i+t.length<=s.length;i++){
 if(i)v=((((v-s.charCodeAt(i-1)*power)%mod+mod)%mod)*b+s.charCodeAt(i+t.length-1))%mod
 const match=v===target&&s.slice(i,i+t.length)===t
 if(match)hits.push(i)
 push(i?"h = ((h - old × power) × 31 + new) mod 101":"hash first window",v===target?match?"Verified character match":"Collision rejected":"Different hashes",[row("Text",s.split(""),Object.fromEntries([...t].map((_,j)=>[i+j,"in"]))),row("Window / target / power",[v,target,power])],hits.join(" ")||"None","windows")
 }
 }else if(["Two Sum","Frequency map","Prefix counts","Consecutive run","Distinct substring"].includes(m)){
 if(hashChoices[m]![2]!==undefined)integer(String(k))
 const a=m==="Distinct substring"?text.split(""):numbers(text)
 const map=new Map<string|number,number>()
 let left=0,best=0,prefix=0
 const log=(i:number,line:string,explain:string,out:string|number)=>push(line,explain,[row("Input",a,{[i]:"current"}),row("Key → value",[...map].map(([x,v])=>x+" → "+v))],out,"visits")
 if(m==="Prefix counts")map.set(0,1)
 if(m==="Consecutive run")a.forEach(x=>map.set(x,1))
 for(const [i,x] of a.entries()){
 if(m==="Two Sum"){
 if(map.has(k-Number(x))){log(i,"return earlier and current","Complement found",map.get(k-Number(x))+" "+i);break}
 map.set(x,i);log(i,"index[x] = i","Missing "+(k-Number(x)),i===a.length-1?"None":"")
 }else if(m==="Prefix counts"){
 prefix+=Number(x);const add=map.get(prefix-k)??0;best+=add;map.set(prefix,(map.get(prefix)??0)+1)
 log(i,"count += freq[prefix - k]","Prefix "+prefix+" · add "+add,best)
 }else if(m==="Consecutive run"){
 let y=Number(x);if(map.has(y-1)||map.get(y)===0){log(i,"skip non-start or duplicate","Already covered",best);continue}
 map.set(x,0);while(map.has(y)){y++;best=Math.max(best,y-Number(x));log(i,"advance while present","Run "+x+" through "+(y-1),best)}
 }else if(m==="Distinct substring"){
 left=Math.max(left,(map.get(x)??-1)+1);map.set(x,i);best=Math.max(best,i-left+1)
 log(i,"left = max(left, last[x]+1)","Window "+text.slice(left,i+1),best)
 }else{map.set(x,(map.get(x)??0)+1);log(i,"freq[x] += 1","Count "+x,[...map].map(([x,v])=>x+":"+v).join(" "))}
 }
 }else{
 if(!Number.isInteger(k)||k<2||k>19||m==="Double hashing"&&![2,3,5,7,11,13,17,19].includes(k))throw Error("Capacity 2–19. Double hashing needs a prime.")
 type Item={key:number,value:number}
 let slots:Item[][]=Array.from({length:k},()=>[]),size=0
 const dead=new Set<number>(),open=m.endsWith("probing")||m==="Double hashing",dict=m==="Map operations"
 const mod=(x:number,n=k)=>(x%n+n)%n
 const log=(j:number,line:string,s:string,count="operations")=>push(line,s,[row("Buckets",slots.map((a,i)=>a.map(x=>dict?x.key+":"+x.value:x.key).join(" → ")||(dead.has(i)?"†":"·")),{[j]:"slot "+j})],size+" / "+k+" · load "+(size/k).toFixed(2),count)
 for(const token of tokens){
 const op=token[0],remove=op==="!",search=op==="?",add=!remove&&!search
 const [raw,value,...rest]=token.slice(add?0:1).split(":")
 if(rest.length||value!==undefined&&(!dict||!add))throw Error("Use key:value for map insertions.")
 const key=integer(raw!),v=integer(value??raw!)
 if(m==="Rehash"&&add&&(size+1)/k>.75&&!slots[mod(key)]!.some(x=>x.key===key)){
 const old=slots.flat();k*=2;slots=Array.from({length:k},()=>[]);size=0
 for(const entry of old){const i=mod(entry.key);slots[i]!.push(entry);size++;log(i,"reinsert with new modulus","Move "+entry.key+" into "+i,"moves")}}
 const home=mod(key),stride=1+mod(key,k-1)
 log(home,"home = key mod capacity",key+" mod "+k+" = "+home,"hashes")
 let free=-1,found=false
 for(let i=0;i<(open?k:1);i++){
 const j=mod(home+(m==="Double hashing"?stride*i:m==="Quadratic probing"?i*i:i)),bucket=slots[j]!
 const pos=bucket.findIndex(x=>x.key===key)
 if(pos>=0){found=true
 if(remove){bucket.splice(pos,1);size--;if(open)dead.add(j);log(j,"delete key","Removed "+key)}
 else if(search)log(j,"return entry","Found "+key+" → "+bucket[pos]!.value)
 else if(dict){bucket[pos]!.value=v;log(j,"update entry","Overwrite "+key)}
 else log(j,"ignore duplicate","Already present")
 break}
 if(bucket.length)log(j,"compare occupied slot","Collision for "+key,"collisions")
 if(!open||!bucket.length){if(free<0)free=j;if(!dead.has(j))break;log(j,"continue past tombstone","Remember free slot")}
 }
 if(!found){if(!add)log(home,"return missing","Absent "+key)
 else if(free<0)log(home,"reject insertion","Probe sequence exhausted")
 else{dead.delete(free);slots[free]!.push({key,value:v});size++;log(free,"store entry","Placed "+key+" at "+free,"insertions")}}
 }
 }
 return frames
}
