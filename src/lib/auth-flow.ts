import type { Challenge, Flow } from "@/services/api";

export type Pending = {
  email: string;
  challenge: string;
  expires: number;
  resend: number;
  detail: string;
};
const key = (flow: Flow) => "algosys.otp." + flow;
export function remember(flow: Flow, email: string, c: Challenge) {
  if (!c.challenge || !Number.isFinite(c.expiresIn) || !Number.isFinite(c.resendIn))
    throw new Error("Verification could not start. Please try again.");
  const now = Date.now();
  const pending = {
    email: email.trim().toLowerCase(),
    challenge: c.challenge,
    expires: now + c.expiresIn * 1000,
    resend: now + c.resendIn * 1000,
    detail: c.detail,
  };
  sessionStorage.setItem(key(flow), JSON.stringify(pending));
  if (flow === "reset") clearGrant();
  return pending;
}
export function readPending(flow: Flow): Pending | null {
  try {
    return JSON.parse(sessionStorage.getItem(key(flow)) ?? "null");
  } catch {
    return null;
  }
}
export function forget(flow: Flow) {
  sessionStorage.removeItem(key(flow));
}
type Grant = { email: string; challenge: string; authorization: string; expires: number };
let grant: Grant | null = null;
let timer: ReturnType<typeof setTimeout> | undefined;
export function clearGrant() {
  grant = null;
  clearTimeout(timer);
}
export function authorize(
  email: string,
  challenge: string,
  authorization: string,
  seconds: number,
) {
  clearGrant();
  grant = { email, challenge, authorization, expires: Date.now() + seconds * 1000 };
  timer = setTimeout(clearGrant, seconds * 1000);
}
export function currentGrant() {
  return grant && grant.expires > Date.now() ? grant : null;
}
