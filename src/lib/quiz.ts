import type { QuizQuestion } from "@/types/learning";
export function gradeQuiz(questions:QuizQuestion[],answers:Record<string,number>) {
 const correct=questions.filter(q=>answers[q.id]===q.answer).length;
 const attempted=questions.filter(q=>answers[q.id]!==undefined).length;
 return {correct,total:questions.length,attempted,score:questions.length?Math.round(correct/questions.length*100):0,accuracy:attempted?Math.round(correct/attempted*100):0};
}
export interface QuizAttempt { answers:Record<string,number>; elapsed:number; xp:number; completedAt:string }
