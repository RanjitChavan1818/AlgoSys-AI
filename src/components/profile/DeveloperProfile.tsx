import { useState } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Camera,
  MapPin,
  GraduationCap,
  CalendarDays,
  Pencil,
  Share2,
  Globe,
  Lock,
  Link2,
} from "lucide-react";
import { SiGithub, SiLeetcode, SiHackerrank, SiCodechef } from "react-icons/si";
import { FaLinkedinIn } from "react-icons/fa6";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogTitle, DialogDescription } from "@/components/ui/dialog";
import { Skeleton } from "@/components/ui/skeleton";
import { profileApi } from "@/services/api";
import { PhotoDialog } from "./PhotoDialog";
import { EditProfile, networks } from "./EditProfile";
import { Badges, Coding, Heatmap } from "./Statistics";
import { usePhoto } from "./media";
import type { Owner, Portfolio, Kind } from "@/types/profile";

const icons = {
  github: SiGithub,
  linkedin: FaLinkedinIn,
  leetcode: SiLeetcode,
  hackerrank: SiHackerrank,
  codechef: SiCodechef,
  portfolio: Link2,
};
const sections = {
  about: "About me",
  skills: "Languages and skills",
  college: "Education",
  location: "Location",
  socials: "Social links",
  images: "Profile and cover photos",
  stats: "Coding statistics and level",
  activity: "Activity calendar",
  badges: "Achievements",
};
function Share({
  user,
  close,
  saved,
}: {
  user: Owner;
  close: () => void;
  saved: (u: Owner) => void;
}) {
  const url = window.location.origin + "/u/" + encodeURIComponent(user.username);
  const [busy, set] = useState(false);
  async function publish(published: boolean, fields: string[]) {
    if (
      published &&
      !user.published &&
      !confirm("Make your name, username, headline, joining date and selected sections public?")
    )
      return;
    set(true);
    try {
      saved(await profileApi.save({ published, sections: fields }));
      toast.success("Visibility updated");
    } catch (e) {
      toast.error((e as Error).message);
    } finally {
      set(false);
    }
  }
  return (
    <Dialog open onOpenChange={close}>
      <DialogContent className="max-h-[90dvh] overflow-auto">
        <DialogTitle>Share Profile</DialogTitle>
        <DialogDescription>
          Public profiles show your name, username, headline and joining date. Choose additional
          details below. Changes apply immediately.
        </DialogDescription>
        <fieldset disabled={busy} className="space-y-4 text-sm accent-primary">
          <label className="flex gap-2 font-bold">
            <input
              type="checkbox"
              role="switch"
              checked={user.published}
              onChange={(e) => publish(e.target.checked, user.sections)}
            />
            Public profile
          </label>
          <div className="grid sm:grid-cols-2 gap-3">
            {Object.entries(sections).map(([k, v]) => (
              <label key={k} className="flex gap-2">
                <input
                  type="checkbox"
                  checked={user.sections.includes(k)}
                  onChange={(e) =>
                    publish(
                      user.published,
                      e.target.checked
                        ? [...user.sections, k]
                        : user.sections.filter((x) => x !== k),
                    )
                  }
                />
                {v}
              </label>
            ))}
          </div>
        </fieldset>
        {user.published && (
          <>
            <p className="break-all text-sm text-muted-foreground">{url}</p>
            <Button
              onClick={async () => {
                try {
                  await navigator.clipboard.writeText(url);
                  toast.success("Link copied");
                } catch {
                  toast.error("Select the link above to copy it.");
                }
              }}
            >
              Copy Profile Link
            </Button>
            <a
              className="text-cyan text-center"
              href={url}
              target="_blank"
              rel="noopener noreferrer"
            >
              Preview Public Profile ↗
            </a>
          </>
        )}
      </DialogContent>
    </Dialog>
  );
}
type Modal = "Basic" | "Skills" | "Education" | "share" | Kind;
export function DeveloperProfile({ handle }: { handle?: string }) {
  const [year, change] = useState(""),
    [modal, open] = useState<Modal>(),
    [more, expand] = useState(false);
  const qc = useQueryClient();
  const own = useQuery({ queryKey: ["me"], queryFn: profileApi.me, enabled: !handle });
  const details = useQuery({
    queryKey: ["profile-summary", year],
    queryFn: () => profileApi.summary(year),
    enabled: !handle,
  });
  const visitor = useQuery({
    queryKey: ["public-profile", handle, year],
    queryFn: () => profileApi.public(handle!, year),
    enabled: !!handle,
    gcTime: 0,
    retry: false,
    staleTime: 0,
  });
  const owner = handle ? undefined : own.data;
  const avatar = usePhoto("avatar", owner?.avatar),
    cover = usePhoto("cover", owner?.cover);
  const u: Portfolio | undefined = handle
    ? visitor.data
    : owner
      ? { ...owner, ...details.data }
      : undefined;
  const error = handle ? visitor.error : own.error;
  if (error)
    return (
      <p role="alert" className="panel p-8 text-center">
        {error.message}
      </p>
    );
  if (!u) return <Skeleton className="w-full h-96" />;
  function close() {
    open(undefined);
  }
  function saved(next: Owner) {
    qc.setQueryData(["me"], next);
    for (const k of ["me", "dashboard", "progress", "public-profile"])
      void qc.invalidateQueries({ queryKey: [k] });
    if (modal !== "share") close();
  }
  function photo(k: Kind) {
    if (handle) return u?.[k] ? profileApi.link(handle, k, u[k]) : undefined;
    return k === "cover" ? cover : avatar || owner?.avatarUrl || undefined;
  }
  const camera = (k: Kind) =>
    owner && (
      <button
        aria-label={"Edit " + k}
        title={"Edit " + k}
        className={
          "absolute grid place-items-center size-9 rounded-full bg-card/95 border shadow-md hover:text-cyan " +
          (k === "cover" ? "right-4 top-4" : "bottom-1 right-0")
        }
        onClick={() => open(k)}
      >
        <Camera size={17} />
      </button>
    );
  const left = !!(owner || u.bio || u.skills?.length || u.languages?.length);
  const school = [u.college, u.degree, u.branch, u.year, u.graduation].filter(Boolean).join(" · ");
  return (
    <div className="space-y-5 min-w-0 [overflow-wrap:anywhere] [&_h2]:font-semibold [&_h2]:tracking-tight">
      <section className="panel overflow-hidden">
        <div className="relative h-36 md:h-52 bg-gradient-to-br from-[#48249a] via-[#332c82] to-[#075b87]">
          {photo("cover") ? (
            <img className="size-full object-cover" alt="" src={photo("cover")} />
          ) : (
            <div
              className="absolute inset-0 opacity-35"
              style={{
                backgroundImage:
                  "repeating-linear-gradient(55deg,transparent 0 46px,#ffffff33 47px,transparent 48px),repeating-linear-gradient(-55deg,transparent 0 46px,#ffffff33 47px,transparent 48px)",
              }}
            />
          )}
          {camera("cover")}
        </div>
        <div className="px-5 pb-6 md:px-8">
          <div className="flex gap-3 justify-between flex-wrap items-end mb-3">
            <div className="relative -mt-12 md:-mt-16 rounded-full size-24 md:size-36 bg-card p-1.5">
              {photo("avatar") ? (
                <img
                  alt={u.name}
                  className="size-full rounded-full object-cover"
                  src={photo("avatar")}
                />
              ) : (
                <div className="grid place-items-center size-full rounded-full bg-primary/25 text-3xl font-bold">
                  {(u.name || u.username)
                    .split(/\s+/)
                    .slice(0, 2)
                    .map((n) => n[0])
                    .join("")
                    .toUpperCase()}
                </div>
              )}
              {camera("avatar")}
            </div>
            {owner && (
              <div className="flex items-center gap-2 flex-wrap pt-3">
                <Button variant="ghost" onClick={() => open("share")}>
                  {owner.published ? <Globe /> : <Lock />}
                  {owner.published ? "Public" : "Private"}
                </Button>
                <Button variant="outline" onClick={() => open("share")}>
                  <Share2 />
                  Share Profile
                </Button>
                <Button onClick={() => open("Basic")}>
                  <Pencil />
                  Edit Profile
                </Button>
              </div>
            )}
          </div>
          <h1 className="text-2xl font-bold tracking-tight">
            {u.name}{" "}
            <span className="text-base text-muted-foreground font-normal">@{u.username}</span>
          </h1>
          <div className="my-2">
            {u.headline ||
              (owner && (
                <button className="text-cyan text-sm" onClick={() => open("Basic")}>
                  Add a headline
                </button>
              ))}
          </div>
          <div className="flex flex-wrap gap-x-5 gap-y-2 text-sm text-muted-foreground [&_svg]:inline [&_svg]:size-4">
            {school ? (
              <span>
                <GraduationCap /> {school}
              </span>
            ) : (
              owner && <button onClick={() => open("Education")}>Add your college</button>
            )}
            {u.location ? (
              <span>
                <MapPin /> {u.location}
              </span>
            ) : (
              owner && <button onClick={() => open("Basic")}>Add your location</button>
            )}
            <span>
              <CalendarDays /> Member since{" "}
              {new Date(u.joined).toLocaleDateString("en", {
                month: "long",
                year: "numeric",
                timeZone: "UTC",
              })}
            </span>
          </div>
          {!!Object.keys(u.socials ?? {}).length && (
            <div className="flex flex-wrap gap-2 mt-4">
              {Object.entries(u.socials ?? {}).map(([key, url]) => {
                const k = key as keyof typeof icons,
                  Icon = icons[k];
                return (
                  <a
                    key={k}
                    className="rounded-lg border p-2 hover:text-cyan"
                    target="_blank"
                    rel="noopener noreferrer"
                    href={url}
                    title={networks[k]}
                    aria-label={networks[k]}
                  >
                    <Icon />
                  </a>
                );
              })}
            </div>
          )}
        </div>
      </section>
      <div
        className={
          "grid gap-5 " +
          (left && u.stats ? "lg:grid-cols-[minmax(0,35fr)_minmax(0,65fr)]" : "grid-cols-1")
        }
      >
        {left && (
          <div className="flex flex-col gap-5">
            {(owner || u.bio) && (
              <section className="panel p-5">
                <h2>
                  About me{" "}
                  {owner && (
                    <button
                      aria-label="Edit bio"
                      className="float-right"
                      onClick={() => open("Basic")}
                    >
                      <Pencil size={16} />
                    </button>
                  )}
                </h2>
                {u.bio ? (
                  <p className="mt-3 text-sm leading-6 whitespace-pre-wrap">
                    {more ? u.bio : u.bio.slice(0, 220)}
                    {u.bio.length > 220 && (
                      <button className="ml-1 text-cyan" onClick={() => expand(!more)}>
                        {more ? "Read less" : "… Read more"}
                      </button>
                    )}
                  </p>
                ) : (
                  <button
                    className="mt-3 text-cyan text-sm text-left"
                    onClick={() => open("Basic")}
                  >
                    Add a short introduction about yourself.
                  </button>
                )}
              </section>
            )}
            {(owner || !!u.skills?.length || !!u.languages?.length) && (
              <section className="panel p-5 grow">
                <h2>
                  Skills{" "}
                  {owner && (
                    <button
                      aria-label="Edit skills"
                      className="float-right"
                      onClick={() => open("Skills")}
                    >
                      <Pencil size={16} />
                    </button>
                  )}
                </h2>
                {(["languages", "skills"] as const).map((k) =>
                  u[k]?.length ? (
                    <div key={k} className="mt-4">
                      <p className="text-sm text-muted-foreground mb-2">
                        {k === "languages" ? "Programming languages" : "Technical skills"}
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {u[k].map((v) => (
                          <span
                            key={v}
                            className={
                              "rounded-full text-xs px-3 py-1.5 " +
                              (k === "languages" ? "bg-cyan/10 text-cyan" : "bg-primary/15")
                            }
                          >
                            {v}
                          </span>
                        ))}
                      </div>
                    </div>
                  ) : null,
                )}
                {!u.skills?.length && !u.languages?.length && (
                  <button className="text-sm text-cyan mt-3" onClick={() => open("Skills")}>
                    Add languages and technical skills
                  </button>
                )}
              </section>
            )}
          </div>
        )}
        {u.stats ? (
          <div className="flex flex-col gap-5">
            <Coding s={u.stats} />
          </div>
        ) : owner ? (
          details.error ? (
            <Button onClick={() => details.refetch()}>Retry loading statistics</Button>
          ) : (
            <Skeleton className="h-64" />
          )
        ) : null}
      </div>
      {u.activity && <Heatmap key={year} data={u.activity} year={year} change={change} />}
      {u.badges && <Badges items={u.badges} />}
      {owner &&
        modal &&
        (modal === "share" ? (
          <Share user={owner} close={close} saved={saved} />
        ) : modal === "cover" || modal === "avatar" ? (
          <PhotoDialog user={owner} close={close} saved={saved} kind={modal} />
        ) : (
          <EditProfile initial={modal} user={owner} close={close} saved={saved} />
        ))}
    </div>
  );
}
