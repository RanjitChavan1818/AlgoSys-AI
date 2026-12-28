// Node only hosts the WebAssembly interpreter. No Node APIs enter the guest.
const {getQuickJS}=require("quickjs-emscripten")
const fs=require("node:fs")
const {performance}=require("node:perf_hooks")
const {code,inputs}=JSON.parse(fs.readFileSync(0,"utf8"))
function run(engine,input){
 const vm=engine.newContext()
 const rt=vm.runtime
 rt.setMemoryLimit(32*1024*1024)
 rt.setMaxStackSize(512*1024)
 const start=performance.now()
 rt.setInterruptHandler(()=>performance.now()-start>700)
 const out={stdout:"",stderr:"",exitCode:0}
 let overflow=false
 function sink(name){
   return vm.newFunction(name,(...args)=>{
     const line=args.map(h=>vm.typeof(h)==="string"?vm.getString(h):vm.typeof(h)==="number"?String(vm.getNumber(h)):"[value]").join(" ")+"\n"
     if(out[name].length+line.length>32000)overflow=true
     else out[name]+=line
   })
 }
 const consoleObject=vm.newObject()
 for(const name of ["log","error"]){
   const fn=sink(name==="log"?"stdout":"stderr")
   vm.setProp(consoleObject,name,fn)
   fn.dispose()
 }
 vm.setProp(vm.global,"console",consoleObject)
 consoleObject.dispose()
 const convert=vm.unwrapResult(vm.evalCode('((isInt,array,stringify)=>v=>{if(typeof v==="undefined")return "";if(typeof v==="boolean"||isInt(v))return stringify(v);if(!array(v))return typeof v==="string"?stringify(v).slice(0,32000):"null";const n=v.length;if(!isInt(n)||n<0||n>10000)return "null";let s="[";for(let i=0;i<n;i++){const x=v[i];if(!isInt(x))return "null";s+=(i?",":"")+x}return s+"]"})(Number.isSafeInteger,Array.isArray,JSON.stringify)'))
 let phase="source"
 function take(result){
   if(!result.error)return result.value
   const error=result.error
   const read=k=>vm.getProp(error,k).consume(v=>vm.typeof(v)==="string"?vm.getString(v).slice(0,400):"")
   try {
     const type=read("name"), msg=read("message")
     const match=read("stack").match(/student\.js:(\d+)(?::(\d+))?/)
     if(match)out.line=Number(match[1])
     if(match?.[2])out.column=Number(match[2])
     out.status=performance.now()-start>=700?"Time Limit Exceeded":msg.includes("out of memory")?"Memory Limit Exceeded":phase==="source"&&type==="SyntaxError"?"Compilation Error":"Runtime Error"
     out.stderr+=(type||"Error")+": "+msg
   }finally{error.dispose()}
   throw new Error("guest")
 }
 try{
   take(vm.evalCode(code,"student.js")).dispose()
   phase="call"
   const result=take(vm.evalCode("solve("+JSON.stringify(input)+")","invoke"))
   try{
     out.actual=take(vm.callFunction(convert,vm.undefined,result)).consume(h=>vm.getString(h))
   }finally{result.dispose()}
 }catch(e){
   if(e.message!=="guest")throw e
   out.exitCode=1
 }finally{
   convert.dispose()
   vm.dispose()
 }
 if(overflow){out.exitCode=1;out.status="Output Limit Exceeded"}
 out.timeMs=Math.round(performance.now()-start)
 return out
}
getQuickJS().then(engine=>{
 const rows=[]
 for(const input of inputs){
   const row=run(engine,input)
   rows.push(row)
   if(row.exitCode)break
 }
 process.stdout.write(JSON.stringify(rows))
})
