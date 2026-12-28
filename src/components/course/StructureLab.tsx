import { useMemo, useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { stackChoices, stackTrace, type Lab, type Frame } from "@/lib/structure-lab";
import { queueChoices, queueTrace } from "@/lib/queue-lab";
import { Link } from "@tanstack/react-router";
import { treeChoices, treeTrace } from "@/lib/tree-lab";
import {graphChoices,graphTrace,parseGraph} from "@/lib/graph-lab"
import {hashChoices,hashTrace} from "@/lib/hash-lab"
import {dpChoices,dpTrace} from "@/lib/dp-lab"
const labs: Lab[] = [
 {choices:dpChoices,trace:dpTrace},
 {choices:hashChoices,trace:hashTrace},
 {choices:graphChoices,trace:graphTrace},
  { choices: treeChoices, trace: treeTrace },
  { choices: queueChoices, trace: queueTrace },
  { choices: stackChoices, trace: stackTrace },
];
function Graph({ frame: f }: { frame: Frame }) {
  const w = Math.max(300, ...f.nodes.map((n) => n.x + 40)),
    h = Math.max(100, ...f.nodes.map((n) => n.y + 32));
  const byId = (id: number) => f.nodes.find((n) => n.id === id)!;
  const path = new Set<number>();
  let v = f.nodes.find((n) => n.active);
  while (v) {
    path.add(v.id);
    v = v.parent === undefined ? undefined : byId(v.parent);
  }
  return (
    <div className="overflow-x-auto">
      <svg width={w} height={h} className="mx-auto" role="img" aria-label="Live structure">
        {f.arcs?.map((e,i)=>{
 const p=byId(e.a),q=byId(e.b),dx=q.x-p.x,dy=q.y-p.y,len=Math.hypot(dx,dy)||1
 const color=e.state==="selected"?"#34d399":e.state==="rejected"?"#fb7185":e.state==="current"?"#22d3ee":"#94a3b8"
 const offset=f.arcs!.slice(0,i).filter(x=>x.a===e.a&&x.b===e.b).length
 const bend=14+offset*25,mid=len/2
 return <g key={i} transform={"translate("+p.x+","+p.y+") rotate("+(Math.atan2(dy,dx)*180/Math.PI)+")"}>
 <path d={e.a===e.b?"M -16 -14 C -46 -65 46 -65 16 -14":"M 21 0 Q "+mid+" "+(-2*bend)+" "+(len-21)+" 0"} fill="none" stroke={color} strokeWidth={e.state==="idle"?1.5:3}/>
 {e.directed&&<path d="M 0 0 L -10 -5 L -10 5 Z" fill={color} transform={e.a===e.b?"translate(16,-14) rotate(120)":"translate("+(len-21)+",0) rotate("+Math.atan2(2*bend,mid-21)*180/Math.PI+")"}/>}
 <text transform={"translate("+mid+","+(e.a===e.b?-48:-bend)+") rotate("+(-Math.atan2(dy,dx)*180/Math.PI)+")"} fill={color} stroke="#111827" strokeWidth={4} paintOrder="stroke" textAnchor="middle" fontSize={13}>{e.w}</text></g>})}
 {f.nodes.map((n) => {
          if (n.parent === undefined) return null;
          const p = byId(n.parent);
          return (
            <line
              key={n.id}
              x1={p.x}
              y1={p.y}
              x2={n.x}
              y2={n.y}
              className={path.has(n.id) ? "stroke-cyan" : "stroke-muted-foreground"}
              strokeWidth={path.has(n.id) ? 3 : 1.5}
            />
          );
        })}
        {f.links?.map(([a, b], i) => {
          const p = byId(a),
            q = byId(b);
          return (
            <line
              key={i}
              x1={p.x}
              y1={p.y}
              x2={q.x}
              y2={q.y}
              className="stroke-primary"
              strokeWidth={2}
              strokeDasharray="5 3"
            />
          );
        })}
        {f.nodes.map((n) => (
          <g key={n.id}>
            <circle
              cx={n.x}
              cy={n.y}
              r={21}
              strokeWidth={2}
              className={
                n.active
                  ? "fill-primary stroke-cyan"
                  : n.visited
                    ? "fill-surface stroke-success"
                    : "fill-surface stroke-muted-foreground"
              }
            />
            <text x={n.x} y={n.y + 4} fontSize="12" fill="currentColor" textAnchor="middle">
              {n.label}
            </text>
            {n.edge && (
              <text x={n.x} y={n.y - 25} textAnchor="middle" className="fill-cyan" fontSize="11">
                {n.edge}
              </text>
            )}
          </g>
        ))}
      </svg>
    </div>
  );
}
const field = "mt-1 block w-full rounded-lg border bg-background p-2 text-foreground";
export function StructureLab({ initial,onStep }: { initial: string;onStep?:(s:string)=>void }) {
  const lab = labs.find((l) => l.choices[initial])!;
  const [mode, choose] = useState(initial),
    [text, input] = useState(lab.choices[initial]![1]),
    [k, param] = useState<number>(lab.choices[initial]![2] ?? 0);
  const [index, seek] = useState(0),
    [playing, play] = useState(false),
    [speed, setSpeed] = useState(1);
  const data = useMemo(() => {
    try {
      return { frames: lab.trace(mode, text, k) };
    } catch (e) {
      return { error: (e as Error).message };
    }
  }, [lab, mode, text, k]);
  const frames = data.frames ?? [],
    f = frames[index],
    last = index >= frames.length - 1;
  useEffect(()=>{onStep?.(f?JSON.stringify({mode,input:text,parameter:k,step:index+1,line:f.line,action:f.action,rows:f.rows,output:f.output,counts:f.counts}).slice(0,4000):"")},[onStep,mode,text,k,index,f])
  function go(i: number) {
    play(false);
    seek(i);
  }
  useEffect(() => {
    if (last || !playing) return;
    const t = setTimeout(() => seek((i) => i + 1), 900 / speed);
    return () => clearTimeout(t);
  }, [last, playing, speed, index]);
  function fill(m: string) {
    const spec = lab.choices[m]!;
    go(0);
    choose(m);
    input(spec[1]);
    param(spec[2] ?? 0);
  }
  const code = [...new Set(frames.map((v) => v.line))];
  return (
    <section className="min-w-0 space-y-4">
      <div className="flex flex-wrap items-end gap-3">
        <label className="min-w-0 flex-1 text-xs text-muted-foreground">
          Demonstration
          <select value={mode} className={field} onChange={(e) => fill(e.target.value)}>
            {Object.keys(lab.choices).map((m) => (
              <option key={m}>{m}</option>
            ))}
          </select>
        </label>
        <Button size="sm" variant="outline" onClick={() => fill(mode)}>
          Example
        </Button>
        <Button
          size="sm"
          variant="outline"
          onClick={() => {
            go(0);
            input(randomInput(mode, lab.choices[mode]![1]));
          }}
        >
          Random input
        </Button>
      </div>
      <label className="block text-xs text-muted-foreground">
        {hint(mode)}
        <input
          className={field + " font-mono text-sm"}
          value={text}
          onChange={(e) => {
            go(0);
            input(e.target.value);
          }}
        />
      </label>
      {(mode.startsWith("Grid ")&&dpChoices[mode]||mode==="Rolling row")&&text.length<81&&<div className="overflow-auto">{text.trim().split(/\s+/).map((line,i)=><div className="flex gap-1 mb-1" key={i}>{[...line].map((v,j)=><button key={j} className={"rounded border w-9 h-9 shrink-0 "+(v==="#"?"bg-primary/40":"bg-muted")} aria-label={"Toggle obstacle "+i+","+j} onClick={()=>{const a=text.trim().split(/\s+/);a[i]=line.slice(0,j)+(v==="#"?"1":"#")+line.slice(j+1);go(0);input(a.join(" "))}}>{v}</button>)}</div>)}<small>Click to block a cell or reopen it at cost 1.</small></div>}
 {graphChoices[mode]&&!mode.startsWith("Grid")&&<Builder text={text} change={v=>{go(0);input(v)}}/>}
 {lab.choices[mode]![2] !== undefined && (
        <label className="block text-xs text-muted-foreground">
          {parameter(mode)}
          <input
            className={field}
            type="number"
            value={Number.isNaN(k) ? "" : k}
            onChange={(e) => {
              go(0);
              param(e.target.valueAsNumber);
            }}
          />
        </label>
      )}
      {(initial === "BFS" || initial === "Window maximum") && (
        <div className="flex flex-wrap gap-4 text-cyan">
          <Link to="/learn/trees/$chapter" params={{ chapter: "traversal" }}>
            Tree traversal
          </Link>
          <Link className="text-cyan" to="/learn/$topicId" params={{ topicId: "graphs" }}>
            Explore Graphs
          </Link>
        </div>
      )}
      {lab.choices === treeChoices && (
        <Link className="text-cyan" to="/learn/sorting/$chapter" params={{ chapter: "heap" }}>
          Heap Sort
        </Link>
      )}
      {f ? (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <Button size="sm" variant="outline" onClick={() => go(index - 1)} disabled={!index}>
              Previous
            </Button>
            <Button
              size="sm"
              disabled={frames.length === 1}
              onClick={() => {
                if (last) seek(0);
                play(last || !playing);
              }}
            >
              {last ? "Replay" : playing ? "Pause" : "Play"}
            </Button>
            <Button size="sm" variant="outline" disabled={last} onClick={() => go(index + 1)}>
              Next
            </Button>
            <Button size="sm" variant="ghost" onClick={() => go(0)}>
              Reset
            </Button>
            <label>
              Speed{" "}
              <select
                className="rounded border bg-background"
                value={speed}
                onChange={(e) => setSpeed(+e.target.value)}
              >
                {[0.5, 1, 2, 4].map((v) => (
                  <option key={v} value={v}>
                    {v}×
                  </option>
                ))}
              </select>
            </label>
            <small>
              Step {index + 1} / {frames.length}
            </small>
          </div>
          <input
            type="range"
            className="w-full accent-primary"
            aria-label="Execution step"
            min={0}
            max={frames.length - 1}
            value={index}
            onChange={(e) => go(+e.target.value)}
          />
          <div className="flex flex-wrap gap-3 font-mono text-xs text-cyan">
            {Object.entries(f.counts).map(([key, v]) => (
              <span key={key}>
                {key} · {v}
              </span>
            ))}
          </div>
          {f.nodes.length > 0 && <Graph frame={f} />}
          {f.rows.map((r, i) => (
            <div key={i}>
              <p className="mb-2 text-xs text-muted-foreground">{r.label}</p>
              <div className="flex flex-wrap gap-1">
                {!r.items.length && <span>∅</span>}
                {r.items.map((v, j) => (
                  <span
                    key={j}
                    className={
                      "flex min-w-10 flex-col items-center rounded-lg border px-2 py-1 font-mono transition-colors " +
                      (r.marks[j] ? "border-cyan bg-primary/20" : "bg-muted/40")
                    }
                  >
                    <small className="text-cyan">{r.marks[j] ?? j}</small>
                    {v}
                  </span>
                ))}
              </div>
            </div>
          ))}
          <p className="rounded-lg bg-primary/10 p-3" aria-live="polite">
            {f.action}
          </p>
          <p className="break-words font-mono text-cyan">Output · {f.output || "∅"}</p>
          <details open>
            <summary className="cursor-pointer text-xs text-muted-foreground">
              Operations in this run
            </summary>
            <pre className="mt-2 overflow-x-auto rounded-md bg-muted/40 py-2 text-xs">
              {code.map((line, i) => (
                <span
                  className={
                    "block min-w-max px-2 py-1 " +
                    (line === f.line ? "bg-primary/25 text-cyan" : "")
                  }
                  key={line}
                >
                  {i + 1} {line}
                </span>
              ))}
            </pre>
          </details>
        </>
      ) : (
        <p role="alert" className="text-amber-400">
          {data.error ?? "Enter input to begin."}
        </p>
      )}
    </section>
  );
}
function parameter(m: string) {
 if(dpChoices[m])return m==="Stock states"?"Sale fee":m.includes("knapsack")||m==="Knapsack"?"Capacity":"Target"
 if(hashChoices[m])return m==="Two Sum"||m==="Prefix counts"?"Target":"Capacity"
  return treeChoices[m]
    ? "Key"
    : m.startsWith("Window")
      ? "Window size"
      : m === "Round robin"
        ? "Quantum"
        : m === "Josephus"
          ? "Eliminate every k"
          : "Capacity";
}
function hint(m: string) {
 if(dpChoices[m])return m.startsWith("Grid")||m==="Rolling row"?"Digit rows separated by spaces · # blocks a cell":m==="Bitmask TSP"?"Square cost matrix · one digit per edge, space between rows":m.toLowerCase().includes("knapsack")?"Weights / values":m==="LCS"||m==="Edit distance"?"Two words":m==="Decode ways"?"Digit string":["Memoization","Tabulation","Call tree"].includes(m)?"Fibonacci index 0–8":"Space-separated integers"
 if(hashChoices[m])return m==="Rolling hash"?"Lowercase text and pattern":m==="Distinct substring"?"Text":m==="Two Sum"||m==="Prefix counts"||!hashChoices[m]![2]?"Integer values":"Integer keys · ?7 searches · !7 deletes · map uses key:value"
 if(graphChoices[m])return m.startsWith("Grid")?"Binary rows separated by spaces · 1 is land":"U undirected or D directed · vertex count · edges u-v:weight · default weight 1"
  if (m === "Trie") return "Words / prefix";
  if (treeChoices[m] && !queueChoices[m])
    return m === "LCA"
      ? "Level order with null gaps / two keys"
      : m.startsWith("BST") ||
          ["Compare BSTs", "Successor", "Predecessor", "AVL insert"].includes(m)
        ? "Insertion order · duplicate keys ignored"
        : "Compact level order · null for missing children · EMPTY for no root";
  if (m === "BFS") return "Undirected edges · start at 0 · vertices 0–9";
  if (m === "Deque")
    return "Number adds at rear · F3 adds 3 at front · R removes rear · P removes front · ? peeks";
  if (queueChoices[m] && !m.startsWith("Window") && !["Round robin", "Josephus"].includes(m))
    return "Numbers insert · P removes · ? peeks";
  if (m.toLowerCase().includes("stack")) return "Numbers push · P pops · ? peeks";
  if (m === "Brackets") return "Brackets · () [] {}";
  if (m === "Call frames") return "Factorial input · 0 to 12";
  if (m.startsWith("Infix")) return "Infix · single operands, parentheses and + - * / ^";
  if (m === "Prefix" || m === "Postfix") return "Space-separated integer operands and + - * /";
  return "Space-separated values";
}
function randomInput(mode: string, example: string) {
 if(mode==="Infix to prefix"||mode==="Infix to postfix")return example.replace(/[A-Z]/g,()=>String.fromCharCode(65+Math.floor(Math.random()*8)))
 if(dpChoices[mode])return ["Memoization","Tabulation","Call tree"].includes(mode)?String(Math.floor(Math.random()*9)):example.replace(/[a-z]/g,()=>String.fromCharCode(97+Math.floor(Math.random()*4))).replace(/\d/g,()=>String(1+Math.floor(Math.random()*9)))
 if(mode==="Rolling hash"||mode==="Distinct substring")return example.replace(/[a-z]/g,()=>String.fromCharCode(97+Math.floor(Math.random()*3)))
 if(graphChoices[mode])return mode.startsWith("Grid")?example.replace(/[01]/g,()=>String(Math.floor(Math.random()*2))):example.replace(/\d-\d(:-?\d+)?/g,x=>x.slice(0,3)+":"+Math.ceil(Math.random()*9))
  const rand = () => Math.floor(Math.random() * 9) + 1;
  if (mode === "Trie")
    return ["apple ape tea / ap", "star stone stop / st", "car cart cat / ca"][rand() % 3]!;
  if (mode === "LCA") {
    const v = rand();
    return [v, v + 2, v + 1, v + 3, v + 4].join(" ") + " / " + (v + 3) + " " + (v + 4);
  }
  if (mode === "Tree types")
    return ["1 2 3 4 5 6 7", "1 null 2 null 3", "1 2 3 4", "1 2 3 null null 4 5"][rand() % 4]!;
  if (mode === "BFS") return "0-1 0-2 1-" + ((rand() + 1) % 10) + " 2-" + rand();
  if (mode === "Brackets") return ["[()]", "([)]", "{}[]", "{[()]}"][rand() % 4]!;
  return example.replace(/\d+/g, () => String(rand()));
}

function Builder({text,change}:{text:string;change:(s:string)=>void}){
 const [edge,set]=useState("0-1:2")
 let parsed
 try{parsed=parseGraph(text)}catch{return null}
 const {edges,n,directed}=parsed
 const values=edges.map(e=>e.a+"-"+e.b+":"+e.w)
 function write(count:number,list=values,d=directed){change([d?"D":"U",count,...list].join(" "))}
 return <div className="flex flex-wrap items-center gap-2 text-xs">
 <Button variant="outline" size="sm" disabled={n>=9} onClick={()=>write(n+1)}>+ Vertex</Button>
 <Button variant="outline" size="sm" disabled={n<=1} onClick={()=>write(n-1,values.filter((_,i)=>edges[i]!.a<n-1&&edges[i]!.b<n-1))}>Remove {n-1}</Button>
 <Button variant="outline" size="sm" onClick={()=>write(n,values,!directed)}>Make {directed?"undirected":"directed"}</Button>
 <input aria-label="Weighted edge" className="w-24 rounded border bg-background p-2" value={edge} onChange={e=>set(e.target.value)}/>
 <Button size="sm" onClick={()=>write(n,[...values,edge])}>Add edge</Button>
 {values.map((v,i)=><button key={i} className="rounded border p-2" onClick={()=>write(n,values.filter((_,j)=>j!==i))}>{v} ×</button>)}</div>
}
