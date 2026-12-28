import {it,expect} from "vitest"
import {graphChoices,graphTrace} from "@/lib/graph-lab"
it.each(Object.keys(graphChoices))("graph example %s",m=>{
 const [,s,k]=graphChoices[m]!
 const f=graphTrace(m,s)
 expect(f.length).toBeGreaterThan(0)
})
it("respects graph constraints and computes paths and cuts",()=>{
 const end=(m:string,s:string)=>graphTrace(m,s).at(-1)!.output
 const g="U 4 0-1:2 1-2:3 0-2:4 2-3"
 expect(end("Prim",g)).toBe("6")
 expect(end("Kruskal",g)).toBe("6")
 expect(end("Bridges",g)).toBe("2-3")
 expect(end("Articulation points",g)).toBe("2")
 expect(end("Dijkstra",g)).toBe("0 2 4 5")
 expect(()=>end("Dijkstra","D 2 0-1:-1")).toThrow()
 expect(end("Bellman-Ford","D 3 1-2:-3 2-1")).toBe("0 ∞ ∞")
 expect(end("Floyd-Warshall","D 3 1-2:-3 2-1")).toBe("Negative cycle")
 expect(end("Kosaraju","D 3 0-1 1-0 1-2")).toBe("2")
 expect(end("Kahn","D 2 0-1 1-0")).toBe("Cycle")
})

import {hashChoices,hashTrace} from "@/lib/hash-lab"
it.each(Object.keys(hashChoices))("hash example %s",m=>{
 const [,s,k]=hashChoices[m]!
 const f=hashTrace(m,s,k??0)
 expect(f.length).toBeGreaterThan(0)
})
it("keeps probe paths and checks hash windows",()=>{
 const end=(m:string,t:string,k=5)=>hashTrace(m,t,k).at(-1)!
 expect(end("Linear probing","2 7 !2 ?7").action).toContain("Found 7")
 expect(end("Double hashing","2 7 !2 ?7").action).toContain("Found 7")
 expect(end("Prefix counts","0 0 0",0).output).toBe("6")
 expect(end("Rolling hash","ababa aba").output).toBe("0 2")
 expect(end("Rehash","1 2 3 4").rows[0]!.items.length).toBe(10)
})

import {dpChoices,dpTrace} from "@/lib/dp-lab"
it.each(Object.keys(dpChoices))("dp example %s",m=>{
 const [,s,k]=dpChoices[m]!
 const f=dpTrace(m,s,k??0)
 expect(f.length).toBeGreaterThan(0)
})
it("computes DP boundaries, direction and reconstruction",()=>{
 const end=(m:string,s:string,k=0)=>dpTrace(m,s,k).at(-1)!.output
 expect(end("Knapsack","2 / 5",4)).toBe("5")
 expect(end("Unbounded knapsack","2 / 5",4)).toBe("10")
 expect(end("Grid cost","123 4#1 111")).toBe("8")
 expect(end("Rolling row","123 4#1 111")).toBe("8")
 expect(end("Grid paths","#1 11")).toBe("0")
 expect(end("Decode ways","06")).toBe("0")
 expect(end("LCS","abc ac")).toBe("ac")
 expect(end("Edit distance","kitten sitting")).toBe("3")
 expect(end("Matrix chain","10 20 5 30")).toBe("2500")
 expect(end("Bitmask TSP","024 203 430")).toBe("9")
 expect(end("Memoization","8")).toBe("21")
 expect(end("House robber","2 7 9 3 1")).toBe("12")
})
