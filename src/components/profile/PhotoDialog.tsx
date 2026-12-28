import { useState } from "react";
import Cropper, { type Area } from "react-easy-crop";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Dialog, DialogTitle, DialogContent, DialogDescription } from "@/components/ui/dialog";
import { profileApi } from "@/services/api";
import { usePhoto, useUrl } from "./media";
import type { Kind, Owner } from "@/types/profile";

async function validate(file: File, limit: number) {
  if (file.size > limit * 1024 * 1024) throw Error("Maximum file size is " + limit + " MB.");
  const b = String.fromCharCode(...new Uint8Array(await file.slice(0, 12).arrayBuffer()));
  if (!(
    b.startsWith("\xff\xd8\xff") ||
    b.startsWith("\x89PNG\r\n\x1a\n") ||
    (b.startsWith("RIFF") && b.endsWith("WEBP"))
  ))
    throw Error("Select a JPEG, PNG or WebP file.");
  const image = await createImageBitmap(file).catch(() => {
    throw Error("This image cannot be opened.");
  });
  const { width: w, height: h } = image;
  image.close();
  if (Math.min(w, h) < 96 || Math.max(w, h) > 8192 || w * h > 24000000)
    throw Error("Use 96–8192 pixels per side, up to 24 megapixels.");
}
export function PhotoDialog({
  user,
  kind,
  close,
  saved,
}: {
  user: Owner;
  kind: Kind;
  close: () => void;
  saved: (u: Owner) => void;
}) {
  const avatar = kind === "avatar",
    limit = avatar ? 5 : 10;
  const [file, select] = useState<File>(),
    [area, setArea] = useState<Area>(),
    [reset, key] = useState(0);
  const [crop, move] = useState({ x: 0, y: 0 }),
    [zoom, scale] = useState(user.framing[kind]?.zoom ?? 1);
  const [busy, set] = useState(false),
    [percent, progress] = useState(0);
  const existing = usePhoto(kind, user[kind], true),
    local = useUrl(file),
    src = file ? local : existing;
  function clear() {
    key(reset + 1);
    move({ x: 0, y: 0 });
    scale(1);
    setArea(undefined);
  }
  async function save(remove = false) {
    if (remove && !confirm("Remove this image permanently?")) return;
    set(true);
    progress(0);
    try {
      const form = new FormData();
      if (file) form.append("image", file);
      Object.entries({ ...area, zoom }).forEach(([k, v]) => form.append(k, String(v)));
      saved(await (remove ? profileApi.remove(kind) : profileApi.upload(kind, form, progress)));
      toast.success(remove ? "Image removed" : "Image saved");
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      set(false);
    }
  }
  return (
    <Dialog
      open
      onOpenChange={() => {
        if (!busy) close();
      }}
    >
      <DialogContent className="max-h-[94dvh] overflow-auto sm:max-w-xl">
        <DialogTitle>{avatar ? "Profile picture" : "Profile cover"}</DialogTitle>
        <DialogDescription>
          Choose a still JPEG, PNG or WebP up to {limit} MB. Drag the preview to reposition.
        </DialogDescription>
        <label className="text-sm">
          Choose image
          <input
            className="block mt-2 w-full file:rounded-lg file:bg-primary file:text-primary-foreground file:p-2 file:mr-3"
            disabled={busy}
            type="file"
            accept="image/jpeg,image/png,image/webp"
            onChange={async (e) => {
              const f = e.target.files?.[0];
              e.target.value = "";
              if (!f) return;
              set(true);
              try {
                await validate(f, limit);
                select(f);
                clear();
              } catch (err) {
                toast.error((err as Error).message);
              } finally {
                set(false);
              }
            }}
          />
        </label>
        {src && (
          <>
            <div className="relative h-[min(36vh,310px)] bg-black rounded-lg overflow-hidden">
              <Cropper
                key={reset}
                image={src}
                crop={crop}
                zoom={zoom}
                maxZoom={4}
                aspect={avatar ? 1 : 4}
                cropShape={avatar ? "round" : "rect"}
                showGrid={!avatar}
                {...(!reset && user.framing[kind]
                  ? { initialCroppedAreaPercentages: user.framing[kind] }
                  : {})}
                onCropChange={move}
                onZoomChange={scale}
                onCropComplete={setArea}
              />
            </div>
            <label className="flex gap-3">
              Zoom
              <input
                className="flex-1 accent-primary"
                type="range"
                min={1}
                max={4}
                step=".01"
                value={zoom}
                onChange={(e) => scale(+e.target.value)}
              />
            </label>
            {!avatar && area && (
              <div className="flex items-end gap-3 text-xs text-muted-foreground">
                {[
                  ["Desktop", "flex-1"],
                  ["Mobile", "w-1/3"],
                ].map(([title, layout]) => (
                  <div key={title} className={layout}>
                    {title}
                    <div
                      className="w-full rounded-md overflow-hidden relative"
                      style={{ aspectRatio: title === "Desktop" ? "5" : "2.5" }}
                    >
                      <div
                        className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 aspect-[4/1]"
                        style={title === "Desktop" ? { width: "100%" } : { height: "100%" }}
                      >
                        <img
                          alt=""
                          src={src}
                          className="absolute max-w-none"
                          style={{
                            width: 10000 / area.width + "%",
                            height: 10000 / area.height + "%",
                            left: (-100 * area.x) / area.width + "%",
                            top: (-100 * area.y) / area.height + "%",
                          }}
                        />
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </>
        )}
        {busy && (
          <progress
            className="w-full"
            aria-label="Saving image"
            value={percent || undefined}
            max={100}
          />
        )}
        <fieldset disabled={busy} className="flex gap-2 flex-wrap justify-end">
          {user[kind] && (
            <Button className="mr-auto text-destructive" variant="ghost" onClick={() => save(true)}>
              Remove
            </Button>
          )}
          <Button variant="ghost" onClick={close}>
            Cancel
          </Button>
          <Button variant="outline" onClick={clear}>
            Reset
          </Button>
          <Button disabled={!area || !src} onClick={() => save()}>
            Save Image
          </Button>
        </fieldset>
      </DialogContent>
    </Dialog>
  );
}
