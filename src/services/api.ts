import type {Inputs,Analysis,HistoryItem} from "@/types/mentor"
import type {Card,Plan} from "@/types/activities";
import { tutorRequestSchema, lessonContext } from "@/lib/tutor-policy";
import { validateExecutionResult } from "@/lib/judge";
import { type DashboardData, type ProgressData } from "@/lib/user-records";
import type { AuthTokens, User } from "@/types";
import type { Language, RunResult, SubmissionRecord, Difficulty } from "@/types/learning";
import type {
  TutorRequest,
  CodeRequest,
  ReviewResult,
  ErrorResult,
  GeneratedQuiz,
  AiQuizResult,
  LearningRoadmap,
} from "@/types/ai";
import type { topics } from "@/mock/topics";
import type { problems } from "@/mock/problems";
import type { assessments } from "@/mock/assessments";
import type { QuizAttempt } from "@/lib/quiz";
export type { DashboardData, ProgressData } from "@/lib/user-records";
const API_BASE_URL = (
  import.meta.env["VITE_API_BASE_URL"] ||
  (import.meta.env.DEV ? "http://127.0.0.1:8000/api" : "/api")
).replace(/\/$/, "");
const TOKEN_KEY = "algosys.tokens";
export const tokenStore = {
  get(): AuthTokens | null {
    if (typeof window === "undefined") return null;
    try {
      const raw = window.localStorage.getItem(TOKEN_KEY);
      if (!raw) return null;
      const t = JSON.parse(raw);
      return typeof t.access === "string" &&
        t.access !== "mock-access" &&
        typeof t.refresh === "string"
        ? t
        : null;
    } catch {
      return null;
    }
  },
  set(t: AuthTokens) {
    window.localStorage.setItem(TOKEN_KEY, JSON.stringify(t));
  },
  clear() {
    if (typeof window !== "undefined") window.localStorage.removeItem(TOKEN_KEY);
  },
};
async function authenticatedFetch(path: string, init: RequestInit = {}) {
  if (!API_BASE_URL) throw new Error("This service needs the existing Django API connection.");
  const tokens = tokenStore.get();
  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    cache: "no-store",
    headers: {
      "Content-Type": "application/json",
      ...(tokens ? { Authorization: `Bearer ${tokens.access}` } : {}),
      ...init.headers,
    },
  });
  if (!res.ok) {
    if (res.status === 401) tokenStore.clear();
    if(path.startsWith("/problems/") && res.status!==401){
      const obj=await res.json().catch(()=>null)
      throw Error(typeof obj?.detail==="string"?obj.detail:res.status===400?"Check your code and input.":"Execution service unavailable. Please try again.")
    }
    if(path.startsWith("/users/me/") && res.status<500 && res.status!==401)throw profileError(await res.json().catch(()=>null))
    if(res.status===429) throw new Error("Too many requests. Please wait before trying again.");
    if(res.status===409) throw new Error("This chat changed. Reload the conversation before retrying.");
    if(res.status===404 && path.startsWith("/ai/conversations/")) throw new Error("Conversation unavailable.");
    throw new Error(
      res.status === 401 ? "Please sign in again." : "The service could not complete your request.",
    );
  }
  return res;
}
async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res=await authenticatedFetch(path,init)
  return (await res.json()) as T;
}
export type Challenge = {challenge:string; expiresIn:number; resendIn:number; detail:string}
export type Flow = "verification"|"reset"
type Receipt={email:string;challenge:string}
export class AuthError extends Error {
 constructor(message:string,readonly retry=0,readonly reason=""){super(message)}
}
async function authPost<T>(path:string,body:object):Promise<T>{
 let response:Response
 try{
 response=await fetch(API_BASE_URL+"/auth/"+path+"/",{method:"POST",headers:{"Content-Type":"application/json"},cache:"no-store",body:JSON.stringify(body)})
 }catch{throw new AuthError("Network error. Check your connection and try again.")}
 const data=await response.json().catch(()=>null)
 if(!response.ok||!data){
 const message=response.status===429?"Too many requests. Please wait before trying again.":response.status>=500?"Email or account service unavailable. Try again later.":data?.detail||data?.password?.[0]||data?.email?.[0]||"Check your details and try again."
 throw new AuthError(String(message),Number(data?.resendIn||response.headers.get("Retry-After")||0),data?.reason)
 }
 return data as T
}
export const authApi = {
  currentUser: async () => (tokenStore.get() ? userApi.me() : null),
  async login(email: string, password: string) {
    const result=await authPost<AuthTokens|Challenge>("token",{email,password})
    if("access" in result)tokenStore.set(result)
    return result
  },
  register:(name:string,email:string,password:string)=>authPost<Challenge>("register",{name,email,password}),
  forgot:(email:string)=>authPost<Challenge>("forgot-password",{email}),
  resend:(flow:Flow,body:Receipt)=>authPost<Challenge>(flow==="reset"?"resend-reset-otp":"resend-verification-otp",body),
  delivery:(body:Receipt)=>authPost<{deliveryFailed:boolean}>("otp-status",body),
  verify:(flow:Flow,body:Receipt,code:string)=>authPost<{verified?:boolean; authorization?:string; expiresIn?:number}>(flow==="reset"?"verify-reset-otp":"verify-email-otp",{...body,code}),
  reset:(body:Receipt,authorization:string,password:string,confirm:string)=>authPost<{changed:boolean}>("reset-password",{...body,authorization,password,confirm}),
  async logout() {
    tokenStore.clear();
  },
};
export const userApi = {
  me: () => request<User>("/users/me/"),
  update: async (
    patch: Pick<User, "name" | "college" | "bio"> & { year?: string },
  ): Promise<User> => {
    return request<User>("/users/me/", { method: "PATCH", body: JSON.stringify(patch) });
  },
};
export const dashboardApi = { get: () => request<DashboardData>("/dashboard/") };
export const progressApi = { get: () => request<ProgressData>("/progress/") };
export const learnApi = {
  topics: () => request<typeof topics>("/topics/"),
  topic: async (id: string) => {
    const all = await learnApi.topics();
    const t = all.find((t) => t.id === id);
    if (!t) throw new Error("Topic not found.");
    return t;
  },
  complete: (id: string) =>
    request<{ xp: number; milestone: string | null; quest: string | null }>(
      `/topics/${encodeURIComponent(id)}/complete/`,
      { method: "POST" },
    ),
};
export const problemsApi = {
  list: async () => request<typeof problems>("/problems/"),
  get: async (id: string) => {
    const all = await problemsApi.list();
    const p = all.find((p) => p.id === id);
    if (!p) throw new Error("Problem not found.");
    return p;
  },
  run: async (id: string, code: string, language: Language, stdin?: string): Promise<RunResult> => {
    if (!code.trim()) throw new Error("Enter source code.");
    return validateExecutionResult(
      await request(`/problems/${encodeURIComponent(id)}/run/`, {
        method: "POST",
        body: JSON.stringify({ code, language, stdin }),
      }),stdin===undefined?"run":"custom",
    );
  },
  submit: async (id: string, code: string, language: Language, requestId=crypto.randomUUID()): Promise<RunResult> => {
    if (!code.trim()) throw new Error("Enter source code.");
    return validateExecutionResult(
      await request(`/problems/${encodeURIComponent(id)}/submit/`, {
        method: "POST",
        body: JSON.stringify({ code, language,requestId }),
      }),
    );
  },
  history: async (id: string): Promise<SubmissionRecord[]> =>
    request(`/problems/${encodeURIComponent(id)}/submissions/`),
};
export const assessmentApi = {
  list: () => request<typeof assessments>("/assessments/"),
  get: async (id: string) => {
    const all = await assessmentApi.list();
    const a = all.find((a) => a.id === id);
    if (!a) throw new Error("Assessment not found.");
    return a;
  },
  complete: (id: string, answers: Record<string, number>, elapsed: number) =>
    request<{ xp: number; milestone: string | null; quest: string | null }>(
      `/assessments/${encodeURIComponent(id)}/complete/`,
      { method: "POST", body: JSON.stringify({ answers, elapsed }) },
    ),
  result: async (id: string): Promise<QuizAttempt | null> => {
    return request(`/assessments/${encodeURIComponent(id)}/results/`);
  },
};
export type Chat = {id:string; title:string; updated:string};
export type ChatSource = {label:string;title:string;route:string;kind:"lesson"|"problem"|"practice"|"visualizer"|"roadmap"};
export type Turn = {cards?:Card[];activityStatus?:string;sources?:ChatSource[];id:number;role:"assistant"|"user";content:string;status:"pending"|"stopped"|"failed"|"complete";requestId:string;prompt:number|null};
export type SendTurn = {requestId:string;message?:string;prompt?:number};
const chats="/ai/conversations/";
export type MemoryState = {
  enabled: boolean;
  options: Record<string, string[]>;
  items: { category: string; value: string; source: string; updated: string }[];
};
const memoryPath = "/ai/memory/";
export const memoryApi = {
  get: () => request<MemoryState>(memoryPath),
  toggle: (enabled: boolean) =>
    request<MemoryState>(memoryPath, { method: "PATCH", body: JSON.stringify({ enabled }) }),
  save: (category: string, value: string) =>
    request<MemoryState>(memoryPath, { method: "PUT", body: JSON.stringify({ category, value }) }),
  remove: (category?: string) =>
    request<MemoryState>(category ? memoryPath + encodeURIComponent(category) + "/" : memoryPath, { method: "DELETE" }),
};

export const chatApi={
  activity:(id:number,body:object)=>request<Card>("/ai/activities/"+id+"/",{method:"POST",body:JSON.stringify(body)}),
  plans:()=>request<Plan[]>("/ai/plans/"),
  plan:(id:number,body:object)=>request<Plan|{deleted:true}>("/ai/plans/"+id+"/",{method:"POST",body:JSON.stringify(body)}),
  list:(search:string,offset=0)=>request<{items:Chat[];more:boolean}>(chats+"?search="+encodeURIComponent(search)+"&offset="+offset),
  create:()=>request<Chat>(chats,{method:"POST"}),
  get:(id:string,before?:number)=>request<{items:Turn[];chat:Chat;more:boolean}>(chats+encodeURIComponent(id)+"/"+(before?"?before="+before:"")),
  rename:(id:string,title:string)=>request<Chat>(chats+id+"/",{method:"PATCH",body:JSON.stringify({title})}),
  remove:(id:string)=>request(chats+id+"/",{method:"DELETE"}),
  clear:(id:string)=>request(chats+id+"/clear/",{method:"POST"}),
  stop:(id:string,requestId:string)=>request(chats+id+"/stop/",{method:"POST",body:JSON.stringify({requestId})}),
  async send(id:string,turn:SendTurn,signal:AbortSignal,append:(delta:string)=>void,status?:(message:string)=>void){
    const response=await authenticatedFetch(chats+id+"/"+(turn.prompt?"regenerate":"send")+"/",{method:"POST",signal,body:JSON.stringify(turn)});
    if(!response.body)throw new Error("The response was interrupted. Please retry.");
    const reader=response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer="";
    try{
      while(true){
        const {value,done}=await reader.read();
        if(done)break;
        buffer+=value;
        const lines=buffer.split("\n");
        buffer=lines.pop()!;
        for(const line of lines){
          let item;
          try{item=JSON.parse(line)}catch{throw new Error("The response was interrupted. Please retry.")}
          if(item.error)throw new Error(item.error);
          if(item.status)status?.(item.status);
          if(item.delta)append(item.delta);
          if(item.done)return;
        }
      }
      throw new Error("The response was interrupted. Please retry.");
    }finally{reader.releaseLock()}
  }
};
export const aiApi = {
  askAITutor: async (input: TutorRequest): Promise<string> => {
    const data = tutorRequestSchema.parse(input);
    const contextual=data.topic!=="general"&&(data.message.includes("\nLesson: ")||lessonContext(data.message,data.topic));
    return request("/ai/tutor/", { method: "POST", body: JSON.stringify(contextual?data:{message:data.message,history:data.history}) });
  },
  reviewCode: async (input: CodeRequest): Promise<ReviewResult> => {
    if (!input.code.trim()) throw new Error("Paste code to review.");
    return request("/ai/review/", { method: "POST", body: JSON.stringify(input) });
  },
  explainCodeError: async (input: {
    code: string;
    error: string;
    language: Language;
  }): Promise<ErrorResult> => {
    if (!input.code.trim() || !input.error.trim())
      throw new Error("Add source code and the error message.");
    return request("/ai/explain-error/", { method: "POST", body: JSON.stringify(input) });
  },
  generateQuiz: (input: {
    topic: string;
    difficulty: Difficulty;
    count: number;
  }): Promise<GeneratedQuiz> =>
    request("/ai/quizzes/", { method: "POST", body: JSON.stringify(input) }),
  completeQuiz: (quiz: GeneratedQuiz, answers: Record<string, number>): Promise<AiQuizResult> =>
    request(`/ai/quizzes/${encodeURIComponent(quiz.id)}/complete/`, {
      method: "POST",
      body: JSON.stringify({ answers }),
    }),
  generateLearningRoadmap: () => request<LearningRoadmap>("/ai/roadmap/"),
};

import type { Course, Detail, Final, Result, Outcome } from "@/types/course";
function coursePost<T>(path: string, data: object) {
  return request<T>("/course/" + path, { method: "POST", body: JSON.stringify(data) });
}
export const courseApi = {
  stringSolution: (path:string,task:string) =>
    coursePost<{code:string;explanation:string}>(path,{action:"solution",task}),
  stringBookmark: (path:string,task:string,value:boolean) =>
    coursePost<{saved:boolean}>(path,{action:"revision",task,value}),
  outline: (prefix = "") => request<Course>("/course/" + prefix),
  detail: (path: string) => request<Detail>("/course/" + path),
  final: () => request<Final>("/course/final/"),
  update: (path: string, action: "visit" | "complete" | "bookmark", value?: boolean) =>
    coursePost(path, { action, value }),
  grade: (path: string, answers: number[]) => coursePost<Result>(path, { action: "quiz", answers }),
  run: (
    path: string,
    data: {
      action: "run" | "submit";
      code: string;
      stdin: string;
      language: string;
      task?: string;
    },
  ) => coursePost<Outcome>(path, data),
};


const mentorPath="/ai/code-mentor/"
export const mentorApi={
 analyze:(inputs:Inputs,save:boolean,request_id:string,signal:AbortSignal)=>request<Analysis>(mentorPath,{method:"POST",signal,body:JSON.stringify({...inputs,save,request_id})}),
 history:(before?:number)=>request<HistoryItem[]>(mentorPath+(before?"?before="+before:"")),
 open:(id:number)=>request<Analysis>(mentorPath+id+"/"),
 remove:(id?:number)=>request(mentorPath+(id?id+"/":"?confirm=yes"),{method:"DELETE"}),
 share:(inputs:Inputs,notes:string,request_id:string)=>request<{id:string}>(mentorPath+"handoff/",{method:"POST",body:JSON.stringify({...inputs,notes,request_id})}),
}

export const adaptiveApi=()=>request<import("@/types/adaptive").Report>("/ai/adaptive/")

import type {Owner,Details,Kind,Summary,Portfolio} from "@/types/profile"
function profileError(body:unknown):Error{
 if(typeof body==="string")return new Error(body.slice(0,200))
 if(body&&typeof body==="object"){
 const pair=Object.entries(body)[0]
 if(pair){const message=profileError(pair[1]).message
 return new Error(["detail","non_field_errors","0"].includes(pair[0])?message:pair[0]+" — "+message)}
 }
 return new Error("Unable to update profile. Please retry.")
}
const period=(year:string)=>year?"?year="+encodeURIComponent(year):""
export const profileApi={
 me:()=>request<Owner>("/users/me/"),
 save:(patch:Partial<Details>)=>request<Owner>("/users/me/",{method:"PATCH",body:JSON.stringify(patch)}),
 email:(email:string,challenge?:string,code?:string)=>request<Challenge|{verified:true}>("/users/me/email/",{method:"POST",body:JSON.stringify({email,challenge,code})}),
 summary:(year:string)=>request<Summary>("/users/me/summary/"+period(year)),
 public:async(name:string,year:string):Promise<Portfolio>=>{
 const res=await fetch(API_BASE_URL+"/profiles/"+encodeURIComponent(name)+"/"+period(year),{cache:"no-store",credentials:"omit"})
 if(!res.ok)throw new Error(res.status===404?"This profile is private or unavailable.":"Could not load profile.")
 return res.json()
 },
 link:(name:string,kind:Kind,v:string)=>API_BASE_URL+"/profiles/"+encodeURIComponent(name)+"/media/"+kind+"/?v="+v,
 photo:async(kind:Kind,original:boolean)=>(await authenticatedFetch("/users/me/media/"+kind+"/"+(original?"?original=1":""))).blob(),
 remove:(kind:Kind)=>request<Owner>("/users/me/media/"+kind+"/",{method:"DELETE"}),
 upload:(kind:Kind,data:FormData,progress:(n:number)=>void)=>new Promise<Owner>((resolve,reject)=>{
 const xhr=new XMLHttpRequest()
 xhr.open("POST",API_BASE_URL+"/users/me/media/"+kind+"/")
 xhr.setRequestHeader("Authorization","Bearer "+tokenStore.get()?.access)
 xhr.responseType="json"
 xhr.timeout=90000
 xhr.ontimeout=xhr.onerror=()=>reject(new Error("Upload interrupted. Try again."))
 xhr.upload.onprogress=e=>{if(e.lengthComputable) progress(Math.round(e.loaded*100/e.total))}
 xhr.onload=()=>xhr.status===200&&xhr.response?resolve(xhr.response):reject(profileError(xhr.response))
 xhr.send(data)
 })
}
