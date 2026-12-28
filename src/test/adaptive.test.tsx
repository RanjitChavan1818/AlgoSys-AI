import {QueryClientProvider, QueryClient} from "@tanstack/react-query"
import {render,screen,fireEvent} from "@testing-library/react"
import {it,expect,vi} from "vitest"
import {Adaptive} from "@/components/learning/Adaptive"
import {adaptiveApi} from "@/services/api"
import type {Report} from "@/types/adaptive"
vi.mock("@/services/api",()=>({adaptiveApi:vi.fn()}))
vi.mock("@tanstack/react-router",()=>({Link:({children}:{children:string})=><span>{children}</span>}))
const fresh:Report={current:null,next:null,reason:"",preparation:null,milestones:[],topics:[],levels:[],trend:[],due:0,revisions:[],daily:{items:[],goal:null,saved:false,minutes:60},insight:{action:"Take a check",observation:"More evidence needed",change:null,completed:[],focus:[],repeated:[]}}
function page(report:Report,view:"dashboard"|"progress"){
 vi.mocked(adaptiveApi).mockResolvedValue(report)
 render(<QueryClientProvider client={new QueryClient()}><Adaptive view={view}/></QueryClientProvider>)
}
it("shows a diagnostic rather than an invented score",async()=>{
 page(fresh,"dashboard")
 expect(await screen.findByText(/diagnostic quiz/)).toBeTruthy()
 expect(screen.queryByText(/%/)).toBeNull()
})
it("distinguishes module completion from assessed mastery",async()=>{
 page({...fresh,topics:[{id:"arrays",title:"Arrays",category:"Not Assessed",difficulty:"Easy",reason:"Starting level",score:null,completion:100,checks:0,confidence:"Insufficient",evidence:[{name:"completion",value:100,weight:100}]}]},"progress")
 fireEvent.click(await screen.findByText("Arrays"))
 expect(screen.getByText(/Not Assessed/)).toBeTruthy()
 expect(screen.getByText(/0 distinct checks/)).toBeTruthy()
 expect(screen.queryByText("Strong")).toBeNull()
})
