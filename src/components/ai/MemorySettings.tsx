import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Brain, Trash2, Pencil, Plus } from "lucide-react";
import { toast } from "sonner";
import { memoryApi, type MemoryState } from "@/services/api";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
  DialogDescription,
} from "@/components/ui/dialog";
import { Switch } from "@/components/ui/switch";
import { Button } from "@/components/ui/button";

const groups = [
  ["Programming Preferences", ["programming", "experience"]],
  ["Communication Preferences", ["language", "style"]],
  ["Learning Goals", ["goal", "placement"]],
  ["Learning Difficulties", ["difficulty"]],
] as const;
const labels: Record<string, string> = {
  programming: "Programming language",
  experience: "Experience level",
  language: "Explanation language",
  style: "Explanation style",
  goal: "Learning goal",
  placement: "Placement goal",
  difficulty: "Topic to practise",
};
export function MemorySettings({ uid, busy }: { uid: string; busy: boolean }) {
  const [open, setOpen] = useState(false);
  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <button
          aria-label="Memory Settings"
          title="Memory Settings"
          disabled={busy}
          className="flex items-center gap-1.5 rounded-lg px-2 py-2 text-xs text-muted-foreground hover:bg-primary/10 hover:text-primary disabled:opacity-50"
        >
          <Brain size={18} />
          <span className="hidden sm:inline">Memory Settings</span>
        </button>
      </DialogTrigger>
      <DialogContent className="max-h-[90dvh] w-[calc(100%-1.5rem)] overflow-y-auto rounded-2xl bg-card sm:max-w-lg">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Brain className="text-primary" /> Memory Settings
          </DialogTitle>
          <DialogDescription className="text-left">
            Save learning preferences across chats. Turning memory off keeps saved items but stops
            reading and adding them. Chat history is separate.
          </DialogDescription>
        </DialogHeader>
        {open && <Preferences uid={uid} />}
      </DialogContent>
    </Dialog>
  );
}
function Preferences({ uid }: { uid: string }) {
  const cache = useQueryClient();
  const query = useQuery({
    queryKey: ["memory", uid],
    queryFn: memoryApi.get,
    retry: false,
    gcTime: 0,
  });
  const [category, choose] = useState("");
  const [value, setValue] = useState("");
  const [confirm, ask] = useState(false);
  const mutation = useMutation({
    mutationFn: ({ run }: { run: () => Promise<MemoryState>; notice: string }) => run(),
    onSuccess: (next, action) => {
      toast.success(action.notice);
      choose("");
      ask(false);
      cache.setQueryData(["memory", uid], next);
    },
    onError: () => toast.error("Could not update memory. Please retry."),
  });
  const data = query.data;
  if (query.error)
    return <Button onClick={() => query.refetch()}>Retry loading preferences</Button>;
  if (!data) return <p>Loading preferences…</p>;
  const pending = mutation.isPending || query.isFetching;
  const saved = data.items.find((m) => m.category === category);
  const available = Object.keys(labels).filter((k) => !data.items.some((m) => m.category === k));
  function select(k: string) {
    choose(k);
    setValue(data?.items.find((m) => m.category === k)?.value ?? data?.options[k]?.[0] ?? "");
    ask(false);
  }
  const field = "w-full rounded-lg border bg-background p-2 text-sm";
  return (
    <div className="space-y-4 text-sm">
      <div className="flex items-center justify-between rounded-xl bg-primary/10 p-3">
        <label className="font-semibold" htmlFor="use-memory">
          Enable AI Memory
        </label>
        <Switch
          id="use-memory"
          checked={data.enabled}
          disabled={pending}
          onCheckedChange={(enabled) =>
            mutation.mutate({
              run: () => memoryApi.toggle(enabled),
              notice: enabled ? "Memory enabled" : "Memory disabled",
            })
          }
        />
      </div>
      {!data.items.length && (
        <p className="py-4 text-center text-muted-foreground">No saved preferences yet.</p>
      )}
      {groups.map(([name, keys]) => {
        const items = data.items.filter((m) => keys.some((k) => k === m.category));
        return (
          !!items.length && (
            <section key={name}>
              <h3 className="mb-1 font-semibold">{name}</h3>
              {items.map((m) => (
                <div className="flex items-center gap-1 border-b py-2" key={m.category}>
                  <div className="mr-auto">
                    <div className="text-xs text-muted-foreground">{labels[m.category]}</div>
                    <span>{m.value}</span>
                  </div>
                  <Button
                    variant="ghost"
                    size="icon"
                    aria-label={"Edit " + labels[m.category]}
                    disabled={pending || !data.enabled}
                    onClick={() => select(m.category)}
                  >
                    <Pencil />
                  </Button>
                  <Button
                    variant="ghost"
                    size="icon"
                    aria-label={"Remove " + labels[m.category]}
                    disabled={pending}
                    onClick={() =>
                      mutation.mutate({
                        run: () => memoryApi.remove(m.category),
                        notice: "Memory removed",
                      })
                    }
                  >
                    <Trash2 />
                  </Button>
                </div>
              ))}
            </section>
          )
        );
      })}
      {data.enabled && category ? (
        <form
          className="grid gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            mutation.mutate({
              run: () => memoryApi.save(category, value),
              notice: saved ? "Memory updated" : "Memory saved",
            });
          }}
        >
          {saved ? (
            <strong>{labels[category]}</strong>
          ) : (
            <select
              className={field}
              aria-label="Preference category"
              value={category}
              onChange={(e) => select(e.target.value)}
            >
              {available.map((k) => (
                <option key={k} value={k}>
                  {labels[k]}
                </option>
              ))}
            </select>
          )}
          <select
            className={field}
            aria-label="Preference value"
            value={value}
            onChange={(e) => setValue(e.target.value)}
          >
            {data.options[category]?.map((v) => (
              <option key={v}>{v}</option>
            ))}
          </select>
          <div className="flex gap-2">
            <Button disabled={pending}>Save preference</Button>
            <Button type="button" variant="ghost" onClick={() => choose("")}>
              Cancel
            </Button>
          </div>
        </form>
      ) : (
        <div className="flex flex-wrap gap-2">
          {data.enabled && available.length > 0 && (
            <Button disabled={pending} variant="outline" onClick={() => select(available[0]!)}>
              <Plus />
              Add preference
            </Button>
          )}
          {!!data.items.length && !confirm && (
            <Button disabled={pending} variant="ghost" onClick={() => ask(true)}>
              Clear all memories
            </Button>
          )}
        </div>
      )}
      {confirm && (
        <div className="space-y-2">
          <p>Permanently remove all saved learning preferences?</p>
          <Button
            disabled={pending}
            variant="destructive"
            onClick={() =>
              mutation.mutate({ run: () => memoryApi.remove(), notice: "Memories cleared" })
            }
          >
            Confirm removal
          </Button>
          <Button variant="ghost" onClick={() => ask(false)}>
            Cancel
          </Button>
        </div>
      )}
    </div>
  );
}
