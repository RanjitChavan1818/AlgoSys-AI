import { expect, it } from "vitest";
import { gradeQuiz } from "@/lib/quiz";
const questions=[{id:"1",topic:"Sorting",question:"Q1",options:["A","B"],answer:1,explanation:""},{id:"2",topic:"Sorting",question:"Q2",options:["A","B"],answer:0,explanation:""}];
it("scores correct answers and distinguishes unanswered questions",()=>{expect(gradeQuiz(questions,{"1":1})).toEqual({correct:1,total:2,attempted:1,score:50,accuracy:100});});
it("does not count a wrong answer as correct",()=>{expect(gradeQuiz(questions,{"1":0,"2":0})).toEqual({correct:1,total:2,attempted:2,score:50,accuracy:50});});
