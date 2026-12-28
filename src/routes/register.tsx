import { forget, remember } from "@/lib/auth-flow";
import { createFileRoute, Link, useNavigate } from "@tanstack/react-router";
import { useEffect, useState } from "react";
import { Loader2 } from "lucide-react";
import { AuthLayout } from "@/components/layout/AuthLayout";
import { PasswordInput } from "@/components/layout/PasswordInput";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authApi, AuthError } from "@/services/api";
import { fieldErrors, registerSchema } from "@/lib/validation";

export const Route = createFileRoute("/register")({
  head: () => ({
    meta: [
      { title: "Create account — Algosys AI" },
      { name: "description", content: "Join Algosys AI and start levelling up your DSA skills." },
      { property: "og:title", content: "Create account — Algosys AI" },
      {
        property: "og:description",
        content: "Join Algosys AI and start levelling up your DSA skills.",
      },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Register,
});

function Register() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "", confirm: "" });
  const [errors, setErrors] = useState<Record<string, string>>({});
  useEffect(() => forget("verification"), []);
  const [loading, setLoading] = useState(false);

  const set = (k: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm({ ...form, [k]: e.target.value });
  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (loading) return;
    forget("verification");
    const r = registerSchema.safeParse(form);
    if (!r.success) return setErrors(fieldErrors(r.error.issues));
    setErrors({});
    setLoading(true);
    try {
      const receipt = await authApi.register(r.data.name, r.data.email, r.data.password);
      remember("verification", r.data.email, receipt);
      navigate({ to: "/verify-email" });
    } catch (e) {
      setErrors({
        reason: e instanceof AuthError ? e.reason : "",
        form: e instanceof Error ? e.message : "Could not create your account.",
      });
    } finally {
      setLoading(false);
    }
  }
  const err = (k: string) => errors[k] && <p className="text-xs text-destructive">{errors[k]}</p>;
  return (
    <AuthLayout title="Create your account" subtitle="Start at Level 1. Your first quest awaits.">
      <form onSubmit={submit} className="space-y-4" noValidate>
        <div className="space-y-1.5">
          <Label htmlFor="name">Full name</Label>
          <Input id="name" autoComplete="name" value={form.name} onChange={set("name")} />
          {err("name")}
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="email">Email</Label>
          <Input
            id="email"
            type="email"
            autoComplete="email"
            value={form.email}
            onChange={set("email")}
          />
          {err("email")}
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="password">Password</Label>
          <PasswordInput
            id="password"
            autoComplete="new-password"
            value={form.password}
            onChange={set("password")}
          />
          {err("password")}
        </div>
        <div className="space-y-1.5">
          <Label htmlFor="confirm">Confirm password</Label>
          <PasswordInput
            id="confirm"
            autoComplete="new-password"
            value={form.confirm}
            onChange={set("confirm")}
          />
          {err("confirm")}
        </div>
        {errors["form"] && (
          <p role="alert" className="text-sm text-destructive">
            {errors["form"]}
          </p>
        )}
        {errors["reason"] === "registered" && (
          <div className="flex justify-between text-sm text-cyan">
            <Link to="/login">Login</Link>
            <Link to="/forgot-password">Forgot password?</Link>
          </div>
        )}
        <Button type="submit" className="w-full bg-gradient-primary shadow-glow" disabled={loading}>
          {loading && <Loader2 className="animate-spin" />}Create account
        </Button>
      </form>
      <p className="mt-6 text-center text-sm text-muted-foreground">
        Already have an account?{" "}
        <Link to="/login" className="text-primary hover:underline">
          Log in
        </Link>
      </p>
    </AuthLayout>
  );
}
