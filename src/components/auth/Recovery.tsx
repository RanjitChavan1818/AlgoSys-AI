import { useEffect, useRef, useState, type ReactNode, type FormEvent } from "react";
import { Link, useNavigate } from "@tanstack/react-router";
import { useQueryClient } from "@tanstack/react-query";
import {
  ArrowLeft,
  Check,
  CheckCircle2,
  KeyRound,
  Loader2,
  MailCheck,
  ShieldCheck,
  Timer,
  RotateCw,
} from "lucide-react";
import { AuthLayout } from "@/components/layout/AuthLayout";
import { PasswordInput } from "@/components/layout/PasswordInput";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authApi, AuthError, type Flow } from "@/services/api";
import {
  remember,
  readPending,
  forget,
  authorize,
  currentGrant,
  clearGrant,
  type Pending,
} from "@/lib/auth-flow";
import { loginSchema } from "@/lib/validation";

function Card({
  title,
  subtitle,
  icon,
  children,
}: {
  title: string;
  subtitle: string;
  icon: ReactNode;
  children: ReactNode;
}) {
  return (
    <AuthLayout title={title} subtitle={subtitle}>
      <section className="rounded-2xl border border-primary/25 bg-gradient-to-br from-primary/10 via-surface to-cyan/5 p-4 shadow-xl sm:p-6">
        <div className="mb-5 grid size-12 place-items-center rounded-2xl border border-cyan/20 bg-cyan/10 text-cyan">
          {icon}
        </div>
        {children}
      </section>
      <Link
        to="/login"
        className="mt-6 flex items-center justify-center gap-2 text-sm text-muted-foreground hover:text-cyan"
      >
        <ArrowLeft size={16} />
        Back to Login
      </Link>
    </AuthLayout>
  );
}
function Submit({
  busy,
  disabled,
  children,
}: {
  busy: boolean;
  disabled?: boolean;
  children: ReactNode;
}) {
  return (
    <Button
      type="submit"
      disabled={busy || disabled}
      className="w-full bg-gradient-primary shadow-glow"
      aria-busy={busy}
    >
      {busy && <Loader2 className="animate-spin" />}
      {children}
    </Button>
  );
}
function Alert({ message }: { message: string }) {
  return message ? (
    <p role="alert" className="text-sm text-rose-300">
      {message}
    </p>
  ) : null;
}
const explain = (e: unknown) =>
  e instanceof AuthError ? e.message : "Could not complete your request. Please try again.";
export function ForgotPage() {
  useEffect(() => {
    forget("reset");
    clearGrant();
  }, []);
  const [email, setEmail] = useState(""),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const navigate = useNavigate();
  async function submit(e: FormEvent) {
    e.preventDefault();
    if (busy) return;
    const value = loginSchema.shape.email.safeParse(email);
    if (!value.success) return setError("Enter a valid email address.");
    setBusy(true);
    setError("");
    try {
      remember("reset", value.data, await authApi.forgot(value.data));
      await navigate({ to: "/verify-reset-otp" });
    } catch (e) {
      setError(explain(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <Card
      title="Forgot your password?"
      subtitle="Enter the email address you used to register."
      icon={<KeyRound />}
    >
      <form className="space-y-5" onSubmit={submit} noValidate>
        <div className="space-y-2">
          <Label htmlFor="email">Email address</Label>
          <Input
            id="email"
            type="email"
            value={email}
            autoComplete="email"
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </div>
        <Alert message={error} />
        <Submit busy={busy}>Send OTP</Submit>
      </form>
    </Card>
  );
}
export function Digits({
  value,
  onChange,
  disabled,
}: {
  value: string[];
  onChange: (v: string[]) => void;
  disabled: boolean;
}) {
  const refs = useRef<(HTMLInputElement | null)[]>([]);
  const focus = (i: number) => refs.current[Math.max(0, Math.min(5, i))]?.focus();
  function put(i: number, s: string) {
    if (!/^\d{0,6}$/.test(s)) return;
    const copy = value.slice(),
      start = s.length === 6 ? 0 : i;
    if (!s) copy[i] = "";
    else for (let j = 0; j < s.length && j + start < 6; j++) copy[j + start] = s[j]!;
    onChange(copy);
    focus(start + s.length);
  }
  return (
    <fieldset disabled={disabled} className="min-w-0">
      <legend className="mb-3 text-sm font-medium">Six-digit code</legend>
      <div className="grid grid-cols-6 gap-1.5 sm:gap-2">
        {value.map((v, i) => (
          <input
            key={i}
            ref={(el) => {
              refs.current[i] = el;
            }}
            className="h-12 w-full min-w-0 rounded-lg border bg-background text-center font-mono text-xl font-bold tabular-nums outline-none focus:border-cyan focus:ring-2 focus:ring-cyan/25 disabled:opacity-60"
            aria-label={"Digit " + (i + 1) + " of 6"}
            inputMode="numeric"
            pattern="[0-9]"
            autoComplete={i === 0 ? "one-time-code" : "off"}
            autoFocus={i === 0}
            maxLength={6}
            value={v}
            onFocus={(e) => e.target.select()}
            onClick={(e) => e.currentTarget.select()}
            onPaste={(e) => {
              e.preventDefault();
              put(i, e.clipboardData.getData("text").replace(/[\s-]/g, ""));
            }}
            onChange={(e) => {
              const s = e.target.value;
              put(i, s.length === 2 && v ? s.slice(-1) : s);
            }}
            onKeyDown={(e) => {
              if (e.key === "Backspace") {
                e.preventDefault();
                put(!v && i ? i - 1 : i, "");
              }
              if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
                e.preventDefault();
                focus(i + (e.key === "ArrowLeft" ? -1 : 1));
              }
            }}
          />
        ))}
      </div>
    </fieldset>
  );
}
function useClock() {
  const [now, tick] = useState(Date.now);
  useEffect(() => {
    const id = setInterval(() => tick(Date.now()), 1000);
    return () => clearInterval(id);
  }, []);
  return now;
}
export function Countdown({ seconds }: { seconds: number }) {
  return (
    <span className="inline-flex items-center gap-1.5 font-mono tabular-nums">
      <Timer size={14} />
      {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, "0")}
    </span>
  );
}
const blank = () => Array<string>(6).fill("");
export function VerifyPage({ flow }: { flow: Flow }) {
  const [pending, setPending] = useState<Pending | null>(null),
    [loaded, load] = useState(false);
  const [verified, setVerified] = useState(false);
  useEffect(() => {
    const saved = readPending(flow);
    setPending(saved);
    load(true);
    let mounted = true;
    if (flow === "verification") {
      void authApi
        .currentUser()
        .then((user) => {
          if (
            mounted &&
            user &&
            (!saved || user.email.toLowerCase() === saved.email.toLowerCase())
          ) {
            setVerified(true);
            forget(flow);
          }
        })
        .catch(() => {});
    }
    return () => {
      mounted = false;
    };
  }, [flow]);
  if (verified)
    return (
      <AuthLayout
        title="Email already verified"
        subtitle="Your account is active. You can continue learning."
      >
        <Button asChild className="w-full bg-gradient-primary">
          <Link to="/">Continue to dashboard</Link>
        </Button>
      </AuthLayout>
    );
  const reset = flow === "reset";
  return (
    <Card
      title={reset ? "Verify your identity" : "Verify your email"}
      subtitle="Enter the one-time code from Algosys AI."
      icon={reset ? <ShieldCheck /> : <MailCheck />}
    >
      {!loaded ? (
        <Loader2 className="animate-spin" />
      ) : pending ? (
        <VerifyForm key={pending.challenge} flow={flow} pending={pending} replace={setPending} />
      ) : (
        <div className="space-y-4 text-sm">
          <p>
            {reset
              ? "Start a new recovery request to get a code."
              : "Sign in with your registration details to resume verification. Old email links can no longer activate accounts."}
          </p>
          <Link className="text-cyan" to={reset ? "/forgot-password" : "/login"}>
            {reset ? "Request a code" : "Sign in to continue"}
          </Link>
        </div>
      )}
    </Card>
  );
}
function VerifyForm({
  flow,
  pending,
  replace,
}: {
  flow: Flow;
  pending: Pending;
  replace: (v: Pending) => void;
}) {
  const [digits, set] = useState(blank),
    [busy, wait] = useState(""),
    [error, show] = useState(""),
    [until, delay] = useState(pending.resend);
  const now = useClock(),
    navigate = useNavigate(),
    reset = flow === "reset";
  const left = Math.max(0, Math.ceil((pending.expires - now) / 1000)),
    cool = Math.max(0, Math.ceil((until - now) / 1000));
  const { challenge, email } = pending;
  const [local, domain] = email.split("@");
  useEffect(() => {
    let active = true;
    const ids = [2500, 9000, 25000, 50000].map((ms) =>
      setTimeout(async () => {
        try {
          const r = await authApi.delivery({ email, challenge });
          if (active && r.deliveryFailed)
            show(
              reset
                ? "Some email deliveries have failed recently. If no code arrives, request another after the cooldown."
                : "Email delivery failed. Request a new code after the cooldown.",
            );
        } catch {
          /* The submit action reports network errors. */
        }
      }, ms),
    );
    return () => {
      active = false;
      ids.forEach(clearTimeout);
    };
  }, [email, challenge, reset]);
  async function submit(e: FormEvent) {
    e.preventDefault();
    if (busy || !left || digits.join("").length !== 6) return;
    wait("verify");
    show("");
    try {
      const result = await authApi.verify(flow, { email, challenge }, digits.join(""));
      if (reset && result.authorization && result.expiresIn) {
        authorize(email, challenge, result.authorization, result.expiresIn);
        forget(flow);
        await navigate({ to: "/reset-password", replace: true });
      } else if (!reset && result.verified) {
        forget(flow);
        await navigate({ to: "/email-verified", replace: true });
      } else show("Please request a new code.");
    } catch (e) {
      show(explain(e));
    } finally {
      wait("");
    }
  }
  async function resend() {
    if (cool || busy) return;
    wait("resend");
    show("");
    try {
      replace(remember(flow, email, await authApi.resend(flow, { email, challenge })));
    } catch (e) {
      show(explain(e));
      if (e instanceof AuthError && e.retry) delay(Date.now() + 1000 * e.retry);
    } finally {
      wait("");
    }
  }
  return (
    <form onSubmit={submit} className="space-y-5">
      <div className="space-y-2">
        <p className="break-all font-semibold text-cyan">
          {local?.slice(0, 2)}•••@{domain}
        </p>
        <p className="text-sm text-muted-foreground">{pending.detail}</p>
      </div>
      <Digits
        value={digits}
        disabled={!!busy || !left}
        onChange={(v) => {
          set(v);
          show("");
        }}
      />
      <div className="flex items-center justify-between text-sm text-muted-foreground">
        <span>{left ? "Code expires in" : "Code expired. Request a new one."}</span>
        <Countdown seconds={left} />
      </div>
      <Alert message={error} />
      <Submit busy={busy === "verify"} disabled={!!busy || !left || digits.join("").length !== 6}>
        {reset ? "Verify OTP" : "Verify Email"}
      </Submit>
      <Button
        type="button"
        variant="ghost"
        className="w-full text-cyan"
        disabled={!!busy || !!cool}
        onClick={resend}
      >
        <RotateCw className={busy === "resend" ? "animate-spin" : ""} />
        Resend OTP {cool > 0 && <Countdown seconds={cool} />}
      </Button>
      <Link
        className="block text-center text-sm text-muted-foreground hover:text-cyan"
        to={reset ? "/forgot-password" : "/register"}
      >
        Start again
      </Link>
    </form>
  );
}
export function ResetPage() {
  const [password, set] = useState(""),
    [confirm, match] = useState(""),
    [busy, wait] = useState(false),
    [error, show] = useState("");
  const [loaded, load] = useState(false);
  useEffect(() => load(true), []);
  const navigate = useNavigate(),
    qc = useQueryClient(),
    now = useClock(),
    grant = loaded ? currentGrant() : null;
  const rules: [[boolean, string], [boolean, string], [boolean, string]] = [
    [password.length >= 8, "At least 8 characters"],
    [/[0-9]/.test(password), "Includes a number"],
    [/[^0-9]/.test(password), "Includes a non-numeric character"],
  ];
  const valid = rules.every(([ok]) => ok) && password === confirm && password.length <= 1024;
  const score = password
    ? Math.min(
        4,
        Number(password.length >= 8) +
          Number(password.length >= 14) +
          Number(/\d/.test(password) && /[^0-9]/.test(password)) +
          Number(/[^a-z0-9]/i.test(password)),
      )
    : 0;
  async function submit(e: FormEvent) {
    e.preventDefault();
    if (!grant || !valid || busy) return;
    wait(true);
    show("");
    try {
      await authApi.reset(
        { challenge: grant.challenge, email: grant.email },
        grant.authorization,
        password,
        confirm,
      );
      clearGrant();
      await authApi.logout();
      qc.clear();
      await navigate({ to: "/password-reset-success", replace: true });
    } catch (e) {
      show(explain(e));
    } finally {
      wait(false);
    }
  }
  return (
    <Card
      title="Create a new password"
      subtitle="Choose a long, unique password for your account."
      icon={<ShieldCheck />}
    >
      {!loaded ? (
        <Loader2 className="animate-spin" />
      ) : !grant ? (
        <Link className="text-cyan" to="/forgot-password">
          Your reset session has ended. Request a new code.
        </Link>
      ) : (
        <form className="space-y-4" onSubmit={submit}>
          <div className="flex justify-between text-xs text-muted-foreground">
            Reset session{" "}
            <Countdown seconds={Math.max(0, Math.ceil((grant.expires - now) / 1000))} />
          </div>
          <input
            className="sr-only"
            autoComplete="username"
            readOnly
            value={grant.email}
            aria-label="Account"
          />
          <Label htmlFor="new">New Password</Label>
          <PasswordInput
            id="new"
            autoComplete="new-password"
            maxLength={1024}
            value={password}
            onChange={(e) => set(e.target.value)}
          />
          <div className="space-y-1 text-xs text-muted-foreground">
            <p>Strength · {["Very weak", "Weak", "Fair", "Good", "Strong"][score]}</p>
            <div className="flex gap-1 pb-2">
              {[1, 2, 3, 4].map((i) => (
                <span
                  key={i}
                  className={"h-1 flex-1 rounded " + (i <= score ? "bg-cyan" : "bg-muted")}
                />
              ))}
            </div>
            {rules.map(([ok, label]) => (
              <p key={label} className={ok ? "text-success" : ""}>
                <Check className={"mr-1 inline size-3 " + (!ok ? "opacity-30" : "")} />
                {label}
              </p>
            ))}
            <p>Avoid common passwords and personal details.</p>
          </div>
          <Label htmlFor="confirm">Confirm Password</Label>
          <PasswordInput
            id="confirm"
            autoComplete="new-password"
            maxLength={1024}
            value={confirm}
            onChange={(e) => match(e.target.value)}
          />
          <Alert message={confirm && confirm !== password ? "Passwords do not match." : error} />
          <Submit busy={busy} disabled={!valid}>
            Reset Password
          </Submit>
          <Link to="/forgot-password" className="block text-center text-sm text-cyan">
            Request another code
          </Link>
        </form>
      )}
    </Card>
  );
}
export function SuccessPage({ flow }: { flow: Flow }) {
  const reset = flow === "reset";
  return (
    <AuthLayout
      title={reset ? "Password reset successfully!" : "Email verified successfully!"}
      subtitle={
        reset
          ? "Your password has been updated. You can now log in using your new password."
          : "Your account is now activated. You're ready to begin your DSA learning journey."
      }
    >
      <div className="rounded-2xl border border-success/25 bg-success/5 p-6 motion-safe:animate-in motion-safe:fade-in motion-safe:zoom-in-95 motion-safe:duration-500">
        <CheckCircle2 className="mx-auto mb-6 size-16 text-success" />
        <Button asChild className="w-full bg-gradient-primary shadow-glow">
          <Link to="/login">Continue to Login</Link>
        </Button>
      </div>
    </AuthLayout>
  );
}
