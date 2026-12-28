import {useEffect,useRef} from "react"
import { loader } from "@monaco-editor/react";
import * as monaco from "monaco-editor/editor/editor.api.js";
import "monaco-editor/editor/browser/coreCommands.js";
import "monaco-editor/editor/contrib/bracketMatching/browser/bracketMatching.js";
import "monaco-editor/editor/contrib/indentation/browser/indentation.js";
import "monaco-editor/editor/contrib/dropOrPasteInto/browser/copyPasteContribution.js";
import "monaco-editor/languages/definitions/cpp/register.js";
import "monaco-editor/languages/definitions/python/register.js";
import "monaco-editor/languages/definitions/java/register.js";
import "monaco-editor/languages/definitions/javascript/register.js";
import Worker from "monaco-editor/editor/editor.worker.js?worker";
import CodeEditor from "@/components/practice/CodeEditor";
Object.assign(self, { MonacoEnvironment: { getWorker: () => new Worker() } });
loader.config({
  monaco: monaco as unknown as Parameters<typeof loader.config>[0]["monaco"] & typeof monaco,
});
export function DiffEditor({original,modified,language}:{original:string;modified:string;language:string}){
 const root=useRef<HTMLDivElement>(null)
 useEffect(()=>{
 const element=root.current!
 const ed=monaco.editor.createDiffEditor(element,{readOnly:true,automaticLayout:true,renderSideBySide:window.innerWidth>700,theme:"vs-dark",minimap:{enabled:false}})
 const a=monaco.editor.createModel(original,language),b=monaco.editor.createModel(modified,language)
 const frame=requestAnimationFrame(()=>ed.setModel({original:a,modified:b}))
 return ()=>{cancelAnimationFrame(frame);ed.setModel(null);ed.dispose();a.dispose();b.dispose()}
 },[original,modified,language])
 return <div ref={root} className="h-[65dvh] min-w-0"/>
}
export default CodeEditor;
