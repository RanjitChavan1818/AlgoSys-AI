import { z } from "zod";
export const loginSchema = z.object({
  email: z.string().trim().email("Enter a valid email"),
  password: z.string().min(8, "Password must be at least 8 characters"),
});
export const registerSchema = z.object({
  name: z.string().trim().min(2, "Name must be at least 2 characters").max(60),
  email: z.string().trim().email("Enter a valid email"),
  password: z.string().min(8, "Password must be at least 8 characters").regex(/[0-9]/, "Include at least one number"),
  confirm: z.string(),
}).refine((d) => d.password === d.confirm, { message: "Passwords don't match", path: ["confirm"] });
export function fieldErrors(issues: z.core.$ZodIssue[]) {
  return Object.fromEntries(issues.map((i) => [String(i.path[0]), i.message])) as Record<string, string>;
}
