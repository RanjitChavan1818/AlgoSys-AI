import { Sources } from "./Sources";
import { MemorySettings } from "./MemorySettings";
import { useState, useRef, useEffect, useLayoutEffect } from "react";
import { Link, useNavigate } from "@tanstack/react-router";
import { useQuery, useInfiniteQuery } from "@tanstack/react-query";
import {
  ArrowDown,
  ArrowUp,
  BookOpen,
  Braces,
  Bug,
  MessagesSquare,
  PanelLeft,
  Plus,
  Pencil,
  Trash2,
  RotateCcw,
  Search,
  Square,
  X,
} from "lucide-react";
import { chatApi, userApi, type Turn, type SendTurn } from "@/services/api";
import { MessageResponse } from "@/components/ai-elements/message";
import { CopyButton } from "./Common";
import { ActivityCard, SavedPlans } from "./ActivityCard";
import robot from "@/assets/mentor.svg";

const ideas = [
  [BookOpen, "Explain a DSA concept", "Explain recursion with a simple example and a dry run."],
  [Braces, "Help me solve a problem", "Help me solve this problem with progressive hints.\n"],
  [
    MessagesSquare,
    "Prepare for an interview",
    "Ask me a DSA interview question and give feedback on my approach.",
  ],
  [Bug, "Debug my code", "Help me understand this error. Here is my code and error message.\n"],
] as const;
const icon =
  "rounded-lg p-2 text-muted-foreground transition hover:bg-muted hover:text-foreground disabled:opacity-40";
const labels = ["Today", "Yesterday", "Previous 7 Days", "Older conversations"];
export function groupDate(value: string, now = new Date()) {
  const day = (d: Date) => Date.UTC(d.getFullYear(), d.getMonth(), d.getDate());
  const age = (day(now) - day(new Date(value))) / 86400000;
  return age <= 0 ? 0 : age === 1 ? 1 : age <= 7 ? 2 : 3;
}
function explain(e: unknown) {
  if (
    e instanceof Error &&
    !(e instanceof TypeError || e instanceof SyntaxError || e instanceof DOMException)
  )
    return e.message;
  return "Connection interrupted. Check your network and retry.";
}
function Notice({ error, retry }: { error: unknown; retry?: (() => void) | undefined }) {
  const message = explain(error);
  return (
    <p role="alert" className="my-2 rounded-lg bg-destructive/10 p-3 text-sm">
      {message}{" "}
      {message.includes("sign in") ? (
        <Link className="underline" to="/login">
          Sign in
        </Link>
      ) : (
        retry && (
          <button className="underline" onClick={retry}>
            Retry
          </button>
        )
      )}
    </p>
  );
}
export function Tutor({ threadId }: { threadId?: string | undefined }) {
  const me = useQuery({
    queryKey: ["assistant-user"],
    queryFn: userApi.me,
    gcTime: 0,
    staleTime: 0,
  });
  if (me.error) return <Notice error={me.error} retry={() => me.refetch()} />;
  if (!me.data) return <p>Opening assistant…</p>;
  return (
    <Workspace
      key={me.data.id}
      uid={me.data.id}
      first={me.data.name?.trim().split(/\s+/)[0]}
      threadId={threadId}
    />
  );
}
function Workspace({
  uid,
  first,
  threadId,
}: {
  uid: string;
  first?: string | undefined;
  threadId?: string | undefined;
}) {
  const nav = useNavigate();
  const [open, setOpen] = useState(() => window.matchMedia("(min-width: 1024px)").matches);
  const [term, search] = useState("");
  const [filter, setFilter] = useState("");
  const [error, fail] = useState<unknown>();
  const [version, setVersion] = useState(0);
  const [busy, setBusy] = useState(false);
  const [editing, edit] = useState("");
  const [title, rename] = useState("");
  useEffect(() => {
    const t = setTimeout(() => setFilter(term.trim()), 250);
    return () => clearTimeout(t);
  }, [term]);
  const history = useInfiniteQuery({
    queryKey: ["assistant-history", uid, filter],
    initialPageParam: 0,
    queryFn: ({ pageParam }) => chatApi.list(filter, pageParam),
    getNextPageParam: (p, pages) =>
      p.more ? pages.reduce((n, x) => n + x.items.length, 0) : undefined,
    retry: false,
    gcTime: 0,
  });
  const chats = history.data?.pages.flatMap((p) => p.items) ?? [];
  function closeMobile() {
    if (window.innerWidth < 1024) setOpen(false);
  }
  function home() {
    setVersion((n) => n + 1);
    closeMobile();
    search("");
    void nav({ to: "/ai-assistant" });
  }
  async function change(id: string, remove = false) {
    if (remove && !window.confirm("Delete this conversation permanently?")) return;
    try {
      fail(undefined);
      if (remove) {
        await chatApi.remove(id);
        if (id === threadId) home();
      } else {
        if (!title.trim()) return;
        await chatApi.rename(id, title.trim());
        edit("");
      }
      await history.refetch();
    } catch (e) {
      fail(e);
    }
  }
  return (
    <div className="relative flex h-[calc(100dvh-5rem)] min-w-0 overflow-hidden rounded-2xl border bg-card/40 md:h-[calc(100dvh-6.5rem)]">
      {open && (
        <>
          <button
            aria-label="Dismiss history"
            onClick={() => setOpen(false)}
            className="absolute inset-0 z-10 bg-black/60 lg:hidden"
          />
          <aside
            aria-label="Conversation history"
            className="absolute inset-y-0 left-0 z-10 flex w-[min(85%,17rem)] shrink-0 flex-col gap-3 border-r bg-card p-3 lg:static"
          >
            <div className="flex gap-2">
              <button
                disabled={busy}
                onClick={home}
                className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-primary px-3 py-2 font-semibold text-primary-foreground disabled:opacity-50"
              >
                <Plus size={17} />
                New Chat
              </button>
              <button aria-label="Collapse history" className={icon} onClick={() => setOpen(false)}>
                <PanelLeft size={18} />
              </button>
            </div>
            <label className="flex items-center gap-2 rounded-xl border bg-background px-3 py-2 text-muted-foreground">
              <Search size={16} />
              <input
                aria-label="Search conversations"
                className="min-w-0 flex-1 bg-transparent text-sm text-foreground outline-none"
                value={term}
                onChange={(e) => search(e.target.value)}
                placeholder="Search conversations"
              />
            </label>
            <div className="min-h-0 flex-1 overflow-y-auto text-sm">
              {!!error && <Notice error={error} />}
              {history.error && <Notice error={history.error} retry={() => history.refetch()} />}
              {history.isPending
                ? "Loading chats…"
                : !chats.length &&
                  !history.error && (
                    <p className="p-3 text-muted-foreground">
                      {filter ? "No matches" : "Your chats will appear here."}
                    </p>
                  )}
              {labels.map((label, i) => {
                const items = chats.filter((c) => groupDate(c.updated) === i);
                return (
                  items.length > 0 && (
                    <section key={label}>
                      <h3 className="px-2 pt-4 pb-2 text-xs font-semibold text-muted-foreground">
                        {label}
                      </h3>
                      {items.map((c) =>
                        editing === c.id ? (
                          <form
                            key={c.id}
                            className="flex items-center gap-1"
                            onSubmit={(e) => {
                              e.preventDefault();
                              void change(c.id);
                            }}
                          >
                            <input
                              autoFocus
                              aria-label="Conversation title"
                              className="min-w-0 flex-1 rounded border bg-background p-2"
                              value={title}
                              maxLength={120}
                              onChange={(e) => rename(e.target.value)}
                            />
                            <button className="text-cyan" disabled={!title.trim()}>
                              Save
                            </button>
                            <button
                              type="button"
                              aria-label="Cancel rename"
                              onClick={() => edit("")}
                            >
                              <X size={16} />
                            </button>
                          </form>
                        ) : (
                          <div
                            key={c.id}
                            className={
                              "group flex items-center rounded-lg hover:bg-muted " +
                              (threadId === c.id ? "bg-primary/15 text-primary" : "")
                            }
                          >
                            <Link
                              disabled={busy}
                              className="min-w-0 flex-1 truncate px-2 py-3"
                              title={c.title}
                              to="/ai-assistant/$threadId"
                              params={{ threadId: c.id }}
                              onClick={closeMobile}
                            >
                              {c.title}
                            </Link>
                            <button
                              disabled={busy}
                              className={icon}
                              aria-label={"Rename " + c.title}
                              onClick={() => {
                                edit(c.id);
                                rename(c.title);
                              }}
                            >
                              <Pencil size={14} />
                            </button>
                            <button
                              disabled={busy}
                              className={icon}
                              aria-label={"Delete " + c.title}
                              onClick={() => change(c.id, true)}
                            >
                              <Trash2 size={14} />
                            </button>
                          </div>
                        ),
                      )}
                    </section>
                  )
                );
              })}
              {history.hasNextPage && (
                <button
                  className="p-2 text-cyan"
                  disabled={history.isFetching}
                  onClick={() => history.fetchNextPage()}
                >
                  Load more
                </button>
              )}
            </div>
          </aside>
        </>
      )}
      <section className="flex min-w-0 flex-1 flex-col">
        <header className="flex h-14 shrink-0 items-center gap-2 border-b px-3">
          {!open && (
            <button aria-label="Show history" className={icon} onClick={() => setOpen(true)}>
              <PanelLeft size={18} />
            </button>
          )}
          <span className="size-2 rounded-full bg-primary" />
          <strong className="text-sm">AlgoSys AI</strong>
          <MemorySettings uid={uid} busy={busy} />
          {!open && (
            <button
              disabled={busy}
              onClick={home}
              className={"ml-auto flex items-center gap-1 text-sm " + icon}
            >
              <Plus size={16} />
              New Chat
            </button>
          )}
        </header>
        <Chat
          key={threadId ?? "new" + version}
          id={threadId}
          first={first}
          refresh={() => void history.refetch()}
          busy={busy}
          setBusy={setBusy}
        />
      </section>
    </div>
  );
}
function Chat({
  id,
  first,
  refresh,
  busy,
  setBusy,
}: {
  id?: string | undefined;
  first?: string | undefined;
  refresh: () => void;
  busy: boolean;
  setBusy: (b: boolean) => void;
}) {
  const nav = useNavigate();
  const [rows, setRows] = useState<Turn[]>([]);
  const [draft, write] = useState("");
  const [error, fail] = useState<unknown>();
  const [loading, load] = useState(!!id);
  const [older, more] = useState(false);
  const [bottom, pin] = useState(true);
  const [current, setCurrent] = useState(id);
  const [retry, setRetry] = useState<SendTurn>();
  const [ready, setReady] = useState(!id);
  const [stopping, setStopping] = useState(false);
  const box = useRef<HTMLDivElement>(null),
    area = useRef<HTMLTextAreaElement>(null);
  const active = useRef<AbortController | null>(null);
  const alive = useRef(true);
  const scroll = useRef(true);
  const offset = useRef(0);
  const last = rows.at(-1);
  const pending = !busy && last?.status === "pending";
  function down() {
    const el = box.current;
    if (el) el.scrollTop = el.scrollHeight;
    scroll.current = true;
    pin(true);
  }
  useLayoutEffect(() => {
    const el = area.current;
    if (el) {
      el.style.height = "auto";
      el.style.height = Math.min(el.scrollHeight, 168) + "px";
    }
  }, [draft]);
  useLayoutEffect(() => {
    const el = box.current;
    if (offset.current && el) {
      el.scrollTop = el.scrollHeight - offset.current;
      offset.current = 0;
    } else if (scroll.current) down();
  }, [rows]);
  async function fetchPage(cid: string, before?: number) {
    load(true);
    try {
      const data = await chatApi.get(cid, before);
      if (!alive.current) return;
      if (before && box.current) offset.current = box.current.scrollHeight - box.current.scrollTop;
      setRows((prev) => (before ? [...data.items, ...prev] : data.items));
      more(data.more);
      setReady(true);
      fail(undefined);
    } catch (e) {
      fail(e);
    } finally {
      load(false);
    }
  }
  useEffect(() => {
    alive.current = true;
    if (id) void fetchPage(id);
    return () => {
      alive.current = false;
      active.current?.abort();
    };
  }, [id]);
  useEffect(() => {
    if (!pending || !current) return;
    const timer = setTimeout(() => void fetchPage(current), 3000);
    return () => clearTimeout(timer);
  }, [pending, current, rows]);
  async function clear() {
    if (!current || !window.confirm("Clear all messages in this chat?")) return;
    try {
      await chatApi.clear(current);
      setRows([]);
      more(false);
      setRetry(undefined);
      fail(undefined);
      refresh();
    } catch (e) {
      fail(e);
    }
  }
  async function stop() {
    if (!current || !last) return;
    setStopping(true);
    try {
      await chatApi.stop(current, last.requestId);
      active.current?.abort();
      if (!busy) await fetchPage(current);
    } catch (e) {
      fail(e);
      active.current?.abort();
    } finally {
      setStopping(false);
    }
  }
  async function send(turn: SendTurn) {
    if (active.current || busy || pending) return;
    const controller = new AbortController();
    active.current = controller;
    setBusy(true);
    fail(undefined);
    setRetry(undefined);
    scroll.current = true;
    let cid = current;
    const rid = turn.requestId;
    let success = false;
    try {
      if (!cid) {
        cid = (await chatApi.create()).id;
        setCurrent(cid);
        refresh();
      }
      if (!alive.current) return;
      if (turn.message) write("");
      setRows((prev) => {
        const next = prev.filter((t) => t.requestId !== rid || t.role === "user");
        if (turn.message && !next.some((t) => t.requestId === rid))
          next.push({
            id: -1,
            role: "user",
            content: turn.message,
            requestId: rid,
            prompt: null,
            status: "complete",
          });
        return [
          ...next,
          {
            id: -2,
            role: "assistant",
            content: "",
            requestId: rid,
            prompt: turn.prompt ?? null,
            status: "pending",
          },
        ];
      });
      await chatApi.send(
        cid,
        turn,
        controller.signal,
        (delta) =>
          setRows((prev) =>
            prev.map((r) => (r.id === -2 ? { ...r, content: r.content + delta } : r)),
          ),
        (activityStatus) =>
          setRows((prev) => prev.map((r) => (r.id === -2 ? { ...r, activityStatus } : r))),
      );
      success = true;
    } catch (e) {
      if (!controller.signal.aborted) {
        fail(e);
        setRetry(turn);
      }
    } finally {
      if (alive.current && cid) {
        try {
          const data = await chatApi.get(cid);
          setRows((prev) => [
            ...prev.filter((t) => t.id > 0 && t.id < (data.items[0]?.id ?? 0)),
            ...data.items,
          ]);
          more(data.more && rows.length < 30 ? true : older);
          if (
            !success &&
            !controller.signal.aborted &&
            data.items.at(-1)?.status === "complete" &&
            data.items.at(-1)?.requestId === rid
          ) {
            fail(undefined);
            setRetry(undefined);
            success = true;
          }
        } catch (e) {
          fail(e);
          setRetry(turn);
        }
        refresh();
        if (!id && success)
          void nav({ to: "/ai-assistant/$threadId", params: { threadId: cid }, replace: true });
      }
      active.current = null;
      setBusy(false);
    }
  }
  function submit() {
    if (draft.trim() && !loading && ready)
      void send({ requestId: crypto.randomUUID(), message: draft.trim() });
  }
  return (
    <>
      <SavedPlans
        refresh={() => {
          if (current) void fetchPage(current);
        }}
      />
      {rows.length > 0 && (
        <button
          disabled={busy || pending}
          onClick={clear}
          className="self-end px-4 py-1 text-xs text-muted-foreground hover:text-foreground"
        >
          Clear messages
        </button>
      )}
      <div className="relative min-h-0 flex-1">
        <div
          ref={box}
          onScroll={(e) => {
            const el = e.currentTarget;
            scroll.current = el.scrollHeight - el.scrollTop - el.clientHeight < 72;
            pin(scroll.current);
          }}
          className="h-full overflow-y-auto overscroll-contain px-3 sm:px-6"
        >
          {older && current && (
            <button
              className="mx-auto block py-3 text-sm text-cyan"
              disabled={loading || busy}
              onClick={() => fetchPage(current, rows[0]?.id)}
            >
              Earlier messages
            </button>
          )}
          {loading && !rows.length && <p className="p-4">Loading conversation…</p>}
          {!rows.length && ready && (
            <div className="mx-auto flex min-h-full max-w-2xl flex-col items-center justify-center gap-3 py-5 text-center">
              <img
                src={robot}
                alt="AlgoSys AI"
                className="h-20 drop-shadow-[0_0_32px_#855eff55] sm:h-28"
              />
              {first && <p className="text-base font-medium text-primary">Hi, {first}!</p>}
              <h1 className="text-balance text-2xl font-bold tracking-tight sm:text-3xl">
                What would you like to learn today?
              </h1>
              <div className="mt-3 grid w-full grid-cols-2 gap-2 sm:gap-3">
                {ideas.map(([Icon, label, text]) => (
                  <button
                    key={label}
                    onClick={() => {
                      write(text);
                      area.current?.focus();
                    }}
                    className="flex flex-col items-start gap-2 rounded-2xl border bg-card p-3 text-left text-sm font-medium transition hover:border-primary/60 hover:bg-primary/5 sm:flex-row sm:items-center sm:gap-3 sm:p-4"
                  >
                    <Icon className="shrink-0 text-primary" size={20} />
                    {label}
                  </button>
                ))}
              </div>
            </div>
          )}
          <div className="mx-auto max-w-3xl space-y-5">
            {rows.map((t) =>
              t.role === "user" ? (
                <div
                  key={t.id}
                  className="ml-auto w-fit max-w-[90%] rounded-2xl rounded-br-sm bg-primary/15 px-4 py-3 text-sm whitespace-pre-wrap [overflow-wrap:anywhere]"
                >
                  {t.content}
                </div>
              ) : (
                <article
                  key={t.id}
                  className="min-w-0 space-y-2 pb-2 text-sm leading-7 [overflow-wrap:anywhere]"
                >
                  <div className="flex items-center gap-2 font-semibold">
                    <img src={robot} alt="" className="size-8" />
                    AlgoSys AI
                  </div>
                  {t.content && (
                    <MessageResponse
                      controls={true}
                      isAnimating={t.status === "pending"}
                      components={{ a: ({ children }) => <span>{children}</span>, img: () => null }}
                    >
                      {t.content.replace(/\[(S\d+)\]/g, (label, id) =>
                        t.sources?.some((s) => s.label === id) ? label : "",
                      )}
                    </MessageResponse>
                  )}
                  {t.cards?.map((card) => (
                    <ActivityCard
                      key={card.id}
                      card={card}
                      ask={(message) => void send({ requestId: crypto.randomUUID(), message })}
                      update={(next) =>
                        setRows((prev) =>
                          prev.map((row) =>
                            row.id === t.id
                              ? {
                                  ...row,
                                  cards: (row.cards ?? []).map((c) =>
                                    c.id === next.id ? next : c,
                                  ),
                                }
                              : row,
                          ),
                        )
                      }
                    />
                  ))}
                  {t.status === "complete" && <Sources items={t.sources} />}
                  {t.status !== "complete" && (
                    <span className="text-muted-foreground">
                      {t.status === "pending"
                        ? t.activityStatus || "Generating…"
                        : t.status === "stopped"
                          ? "Generation stopped"
                          : "Response interrupted"}
                    </span>
                  )}
                  <div className="flex items-center gap-2">
                    {t.content && <CopyButton text={t.content} label="Copy response" />}
                    {t === last && !t.cards?.length && t.prompt && !busy && !pending && !retry && (
                      <button
                        className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground"
                        onClick={() => send({ requestId: crypto.randomUUID(), prompt: t.prompt! })}
                      >
                        <RotateCcw size={14} />
                        Regenerate response
                      </button>
                    )}
                  </div>
                </article>
              ),
            )}
          </div>
        </div>
        {!bottom && (
          <button
            className="absolute bottom-2 left-1/2 -translate-x-1/2 rounded-full border bg-card p-2 shadow"
            aria-label="Scroll to bottom"
            onClick={down}
          >
            <ArrowDown size={18} />
          </button>
        )}
      </div>
      <div className="mx-auto w-full max-w-3xl shrink-0 px-3 pt-2 pb-3">
        {!!error && (
          <Notice
            error={error}
            retry={retry ? () => send(retry) : current ? () => fetchPage(current) : undefined}
          />
        )}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            submit();
          }}
          className="flex items-end gap-2 rounded-2xl border bg-background p-2 shadow-sm focus-within:border-primary/60"
        >
          <textarea
            ref={area}
            aria-label="Message AlgoSys AI"
            placeholder="Message AlgoSys AI…"
            rows={1}
            maxLength={12000}
            value={draft}
            onChange={(e) => write(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
                e.preventDefault();
                submit();
              }
            }}
            className="max-h-42 min-h-10 min-w-0 flex-1 resize-none bg-transparent px-2 py-2 text-sm leading-6 outline-none"
          />
          {busy || pending ? (
            <button
              type="button"
              aria-label="Stop generating"
              disabled={stopping || !current || !last}
              onClick={stop}
              className="rounded-xl bg-primary p-2.5 text-primary-foreground"
            >
              <Square size={19} fill="currentColor" />
            </button>
          ) : (
            <button
              type="submit"
              aria-label="Send message"
              disabled={!draft.trim() || loading || !ready}
              className="rounded-xl bg-primary p-2.5 text-primary-foreground disabled:opacity-40"
            >
              <ArrowUp size={19} />
            </button>
          )}
        </form>
      </div>
    </>
  );
}
