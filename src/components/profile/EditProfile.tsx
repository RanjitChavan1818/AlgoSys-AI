import { useEffect, useState } from "react";
import { Lock } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Dialog, DialogContent, DialogTitle, DialogDescription } from "@/components/ui/dialog";
import type { Owner, Details } from "@/types/profile";
import { profileApi } from "@/services/api";

export const networks = {
  github: "GitHub",
  linkedin: "LinkedIn",
  leetcode: "LeetCode",
  hackerrank: "HackerRank",
  codechef: "CodeChef",
  portfolio: "Portfolio",
};
export function validProfileLink(key: string, url: string) {
  try {
    const parsed = new URL(url);
    return (
      /^https?:\/\//i.test(url) &&
      !/[\\\s]/.test(url) &&
      !parsed.username &&
      !parsed.password &&
      (key === "portfolio" || parsed.hostname.replace(/^www\./, "") === key + ".com")
    );
  } catch {
    return false;
  }
}
const fields = {
  Basic: [
    ["name", "Full name", 60],
    ["headline", "Professional headline", 160],
    ["location", "Location", 100],
  ],
  Education: [
    ["college", "College or university", 150],
    ["degree", "Degree", 90],
    ["branch", "Branch or specialization", 100],
    ["year", "Current academic year", 50],
    ["graduation", "Graduation year", 4],
    ["roll", "Roll number", 40],
  ],
  Personal: [
    ["phone", "Contact number", 24],
    ["birthday", "Date of birth", 10],
  ],
  Skills: [],
  Socials: [],
} as const;
const suggestions = [
  "Python",
  "Java",
  "C",
  "C++",
  "JavaScript",
  "TypeScript",
  "SQL",
  "HTML",
  "CSS",
  "React",
  "Django",
  "Node.js",
  "PostgreSQL",
  "MySQL",
  "MongoDB",
  "Git",
  "Docker",
  "Machine Learning",
  "Artificial Intelligence",
  "Go",
  "Rust",
  "Kotlin",
  "Swift",
  "Linux",
  "Redis",
];
export function normalize(s: string) {
  return s.normalize("NFKC").trim().replace(/\s+/g, " ").toLowerCase();
}
type Tab = keyof typeof fields;
export function EditProfile({
  user,
  close,
  saved,
  initial,
}: {
  user: Owner;
  close: () => void;
  saved: (u: Owner) => void;
  initial: Tab;
}) {
  const [tab, go] = useState(initial),
    [changes, set] = useState<Partial<Details>>({}),
    [busy, wait] = useState(false),
    [error, warn] = useState("");
  const [email, enter] = useState(user.email),
    [challenge, issued] = useState(""),
    [code, digits] = useState("");
  const [pending, type] = useState({ languages: "", skills: "" });
  const values = { ...user, ...changes },
    different = email.trim().toLowerCase() !== user.email;
  const dirty =
    !!Object.keys(changes).length || different || !!pending.languages || !!pending.skills;
  useEffect(() => {
    if (!dirty) return;
    function guard(e: BeforeUnloadEvent) {
      e.preventDefault();
      e.returnValue = true;
    }
    window.addEventListener("beforeunload", guard);
    return () => window.removeEventListener("beforeunload", guard);
  }, [dirty]);
  function cancel() {
    if (!busy && (!dirty || confirm("Discard unsaved changes?"))) close();
  }
  function update(k: keyof Details, v: unknown) {
    warn("");
    const next = { ...changes, [k]: v };
    if (JSON.stringify(user[k]) === JSON.stringify(v)) delete next[k];
    set(next);
  }
  function fail(msg: string) {
    warn(msg);
    toast.error(msg);
  }
  async function submit() {
    if (different) {
      go("Personal");
      return fail("Verify your new email or restore your current address first.");
    }
    if (pending.skills || pending.languages) {
      go("Skills");
      return fail("Add or clear the skill you typed.");
    }
    for (const [k, url] of Object.entries(values.socials))
      if (!validProfileLink(k, url)) {
        go("Socials");
        return fail("Check the " + k + " link and domain.");
      }
    wait(true);
    try {
      saved(await profileApi.save(changes));
      toast.success("Profile updated");
    } catch (e) {
      fail((e as Error).message);
    } finally {
      wait(false);
    }
  }
  async function verify(resend = false) {
    if (Object.keys(changes).length || pending.skills || pending.languages)
      return fail("Save other edits before changing your email.");
    wait(true);
    warn("");
    try {
      const r = await profileApi.email(
        email,
        resend ? undefined : challenge || undefined,
        resend ? undefined : code || undefined,
      );
      if ("verified" in r) {
        await profileApi.me().then((u) => {
          enter(u.email);
          saved(u);
        });
        toast.success("Email verified");
      } else {
        issued(r.challenge);
        digits("");
        toast.success("Check your inbox for a six-digit code.");
      }
    } catch (e) {
      fail((e as Error).message);
    } finally {
      wait(false);
    }
  }
  return (
    <Dialog open onOpenChange={cancel}>
      <DialogContent className="max-h-[94dvh] grid-rows-[auto_auto_auto_minmax(0,1fr)_auto] sm:max-w-xl">
        <DialogTitle>Edit Profile</DialogTitle>
        <DialogDescription>
          Update your developer profile. Contact details stay private.
        </DialogDescription>
        <nav className="flex flex-wrap gap-1">
          {(Object.keys(fields) as Tab[]).map((t) => (
            <button
              key={t}
              aria-pressed={tab === t}
              className="rounded-lg text-sm px-2 py-1.5 aria-pressed:bg-primary/20 aria-pressed:text-primary hover:bg-muted"
              onClick={() => go(t)}
            >
              {t}
            </button>
          ))}
        </nav>
        <fieldset disabled={busy} className="space-y-3 overflow-auto p-1 text-sm min-w-0">
          {tab === "Basic" && (
            <label className="block">
              <Lock className="inline size-3" /> Username
              <Input value={"@" + user.username} readOnly className="text-muted-foreground" />
            </label>
          )}
          {fields[tab].map(([k, label, max]) => (
            <label className="block" key={k}>
              {label}
              <Input
                maxLength={max}
                type={k === "birthday" ? "date" : k === "graduation" ? "number" : "text"}
                value={values[k] ?? ""}
                onChange={(e) =>
                  update(
                    k,
                    k === "graduation"
                      ? Number(e.target.value) || null
                      : k === "birthday"
                        ? e.target.value || null
                        : e.target.value,
                  )
                }
              />
            </label>
          ))}
          {tab === "Basic" && (
            <label className="block">
              Bio · {values.bio.length}/500
              <Textarea
                rows={4}
                maxLength={500}
                value={values.bio}
                onChange={(e) => update("bio", e.target.value)}
              />
            </label>
          )}
          {tab === "Personal" && (
            <div className="space-y-2">
              <label>
                Email
                <Input
                  type="email"
                  value={email}
                  onChange={(e) => {
                    enter(e.target.value);
                    issued("");
                    digits("");
                  }}
                />
              </label>
              {different && (
                <>
                  <p className="text-muted-foreground">
                    Verification immediately changes your sign-in address. Save other edits first.
                  </p>
                  {challenge && (
                    <label>
                      Verification code
                      <Input
                        inputMode="numeric"
                        maxLength={6}
                        value={code}
                        onChange={(e) => digits(e.target.value)}
                      />
                    </label>
                  )}
                  <Button
                    disabled={
                      !!Object.keys(changes).length || !!pending.skills || !!pending.languages
                    }
                    onClick={() => verify()}
                  >
                    {challenge ? "Verify email" : "Send code"}
                  </Button>
                  {challenge && (
                    <Button variant="ghost" onClick={() => verify(true)}>
                      Resend
                    </Button>
                  )}
                  <Button
                    variant="ghost"
                    onClick={() => {
                      enter(user.email);
                      issued("");
                    }}
                  >
                    Restore
                  </Button>
                </>
              )}
            </div>
          )}
          {tab === "Socials" &&
            Object.entries(networks).map(([k, title]) => (
              <label key={k} className="block">
                {title}
                <Input
                  type="url"
                  placeholder="https://"
                  value={values.socials[k] ?? ""}
                  onChange={(e) => {
                    const next = { ...values.socials, [k]: e.target.value.trim() };
                    if (!next[k]) delete next[k];
                    update("socials", next);
                  }}
                />
              </label>
            ))}
          {tab === "Skills" && (
            <>
              <datalist id="technologies">
                {suggestions.map((s) => (
                  <option key={s} value={s} />
                ))}
              </datalist>
              {(["languages", "skills"] as const).map((k) => {
                function add() {
                  const item = pending[k].trim();
                  if (!item) return;
                  if (
                    [...values.languages, ...values.skills].some(
                      (s) => normalize(s) === normalize(item),
                    )
                  )
                    return fail("This skill is already listed.");
                  update(k, [...values[k], item]);
                  type({ ...pending, [k]: "" });
                }
                return (
                  <div key={k}>
                    <label htmlFor={k}>
                      {k === "languages" ? "Programming languages" : "Technical skills"}
                    </label>
                    <div className="flex gap-2 my-2">
                      <Input
                        list="technologies"
                        id={k}
                        placeholder="Search or enter a custom skill"
                        value={pending[k]}
                        maxLength={40}
                        onChange={(e) => type({ ...pending, [k]: e.target.value })}
                        onKeyDown={(e) => {
                          if (e.key === "Enter") add();
                        }}
                      />
                      <Button onClick={add}>Add</Button>
                    </div>
                    <div className="flex gap-2 flex-wrap">
                      {values[k].map((s) => (
                        <button
                          className="rounded-full bg-primary/15 py-1 px-3 break-all"
                          key={s}
                          aria-label={"Remove " + s}
                          onClick={() =>
                            update(
                              k,
                              values[k].filter((v) => v !== s),
                            )
                          }
                        >
                          {s} ×
                        </button>
                      ))}
                    </div>
                  </div>
                );
              })}
            </>
          )}
        </fieldset>
        <div>
          {error && (
            <p role="alert" className="text-sm text-destructive mb-2">
              {error}
            </p>
          )}
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={cancel}>
              Cancel
            </Button>
            <Button disabled={busy || !dirty} onClick={submit}>
              {busy ? "Saving…" : "Save Changes"}
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
