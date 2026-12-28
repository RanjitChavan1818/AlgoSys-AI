import { remember } from "@/lib/auth-flow";
import { createFileRoute, Link, useNavigate } from "@tanstack/react-router";
import { useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Loader2 } from "lucide-react";
import { AuthLayout } from "@/components/layout/AuthLayout";
import { PasswordInput } from "@/components/layout/PasswordInput";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { authApi } from "@/services/api";
import { fieldErrors, loginSchema } from "@/lib/validation";

export const Route = createFileRoute("/login")({
  head: () => ({
    meta: [
      { title: "Log in — Algosys AI" },
      { name: "description", content: "Log in to continue your DSA quests on Algosys AI." },
      { property: "og:title", content: "Log in — Algosys AI" },
      { property: "og:description", content: "Log in to continue your DSA quests on Algosys AI." },
      { property: "og:type", content: "website" },
      { name: "twitter:card", content: "summary_large_image" },
    ],
  }),
  component: Login,
});

function Login() {
  const navigate = useNavigate();
  const qc = useQueryClient();
  const [form, setForm] = useState({ email: "", password: "" });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);
  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const r = loginSchema.safeParse(form);
    if (!r.success) return setErrors(fieldErrors(r.error.issues));
    setErrors({});
    setLoading(true);
    try {
      const result = await authApi.login(r.data.email, r.data.password);
      if ("challenge" in result) {
        remember("verification", r.data.email, result);
        return navigate({ to: "/verify-email" });
      }
      qc.clear();
      navigate({ to: "/" });
    } catch (e) {
      setErrors({ form: e instanceof Error ? e.message : "Could not sign in." });
    } finally {
      setLoading(false);
    }
  }
  return (
    <AuthLayout title="Welcome back" subtitle="Log in to continue your streak.">
      <form onSubmit={submit} className="space-y-4" noValidate>
        <div className="space-y-1.5">
          <Label htmlFor="email">Email</Label>
          <Input
            id="email"
            type="email"
            autoComplete="email"
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
          />
          {errors["email"] && <p className="text-xs text-destructive">{errors["email"]}</p>}
        </div>
        <div className="space-y-1.5">
          <div className="flex items-center justify-between">
            <Label htmlFor="password">Password</Label>
            <Link className="text-sm text-cyan hover:underline" to="/forgot-password">
              Forgot password?
            </Link>
          </div>
          <PasswordInput
            id="password"
            autoComplete="current-password"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
          />
          {errors["password"] && <p className="text-xs text-destructive">{errors["password"]}</p>}
        </div>
        {errors["form"] && <p className="text-sm text-destructive">{errors["form"]}</p>}
        <Button type="submit" className="w-full bg-gradient-primary shadow-glow" disabled={loading}>
          {loading && <Loader2 className="animate-spin" />}Log in
        </Button>
      </form>
      <p className="mt-6 text-center text-sm text-muted-foreground">
        New here?{" "}
        <Link to="/register" className="text-primary hover:underline">
          Create an account
        </Link>
      </p>
    </AuthLayout>
  );
}
