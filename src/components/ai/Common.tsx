import { Copy, Loader2, FlaskConical } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
export function Choice({
  label,
  value,
  onChange,
  options,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  options: { value: string; label: string }[];
}) {
  return (
    <div className="min-w-0 space-y-2">
      <label className="text-xs text-muted-foreground">{label}</label>
      <Select value={value} onValueChange={onChange}>
        <SelectTrigger aria-label={label} className="w-full">
          <SelectValue />
        </SelectTrigger>
        <SelectContent>
          {options.map((o) => (
            <SelectItem key={o.value} value={o.value}>
              {o.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </div>
  );
}
export function CopyButton({ text, label = "Copy" }: { text: string; label?: string }) {
  return (
    <Button
      variant="ghost"
      size="icon"
      title={label}
      aria-label={label}
      onClick={async () => {
        try {
          await navigator.clipboard.writeText(text);
          toast.success("Copied to clipboard");
        } catch {
          toast.error("Clipboard unavailable. Select and copy the text.");
        }
      }}
    >
      <Copy />
    </Button>
  );
}
export function DemoLabel() {
  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-gold">
      <FlaskConical className="size-3.5" />
      Sample AI · Preview
    </span>
  );
}
export function Busy({ label = "Analyzing…" }: { label?: string }) {
  return (
    <div role="status" className="flex items-center gap-3 p-8 text-muted-foreground">
      <Loader2 className="size-5 animate-spin motion-reduce:animate-none" />
      {label}
    </div>
  );
}
export function Failure({ message, retry }: { message: string; retry: () => void }) {
  return (
    <div role="alert" className="my-3 rounded-md border border-destructive/40 p-4 text-sm">
      <p>{message}</p>
      <Button variant="outline" className="mt-3" onClick={retry}>
        Retry
      </Button>
    </div>
  );
}
