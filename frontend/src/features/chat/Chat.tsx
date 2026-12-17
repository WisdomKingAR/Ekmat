// A chat shaped view of search. Every reply is a stored advisor answer or a fixed sentence written
// by the team. Nothing is generated.
import { useEffect, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { UI } from "../../i18n/names";
import { getStrings } from "../../i18n/strings";
import { LangOverride, useLang } from "../../i18n/useLang";
import { ApiError } from "../../lib/apiClient";
import { postSearch } from "../search/api";
import { typedLang } from "../search/facts";
import { AnswerCard } from "../search/components/AnswerCard";
import { AnswerCaveat } from "../search/components/AnswerCaveat";
import { AskedHazard } from "../search/components/AskedHazard";
import { ExampleQuestions } from "../search/components/ExampleQuestions";
import { NarrowQuestion } from "../search/components/NarrowQuestion";
import { OfficialLinks } from "../search/components/OfficialLinks";
import { SearchError } from "../search/components/SearchError";
import type { Narrowing, SearchData, SearchRequest, UiLang } from "../search/types";

const GREETING = /^\s*(hi|hello|hey|namaste|namaskar|नमस्कार|नमस्ते|राम राम)[\s!.]*$/i;
const THANKS = /^\s*(thanks|thank you|ok|okay|धन्यवाद|शुक्रिया|ठीक है|बरं)[\s!.]*$/i;

type Reply =
  | { phase: "fixed"; kind: "hello" | "thanks" }
  | { phase: "loading" }
  | { phase: "done"; data: SearchData }
  | { phase: "error"; error: ApiError };

interface Turn {
  id: number;
  text: string;
  request: SearchRequest | null;
  lang: UiLang; // the language the farmer typed in
  reply: Reply;
}

let saved: Turn[] = []; // keeps the conversation while the visitor looks at another page

export function Chat() {
  const { lang } = useLang();
  const s = getStrings(lang);
  const [turns, setTurns] = useState<Turn[]>(() => saved.filter((t) => t.reply.phase !== "loading"));
  const [text, setText] = useState("");
  const { hash, key } = useLocation();
  const navigate = useNavigate();
  const latest = useRef<HTMLDivElement>(null);
  const handled = useRef("");
  const busy = turns.some((t) => t.reply.phase === "loading");

  useEffect(() => {
    saved = turns;
    // Start of the newest exchange, so a long answer is read from the top.
    latest.current?.scrollIntoView({ block: "start", behavior: "smooth" });
  }, [turns]);

  function setReply(id: number, reply: Reply, request?: SearchRequest) {
    setTurns((all) => all.map((t) => (t.id === id ? { ...t, reply, request: request ?? t.request } : t)));
  }

  function fetchReply(id: number, request: SearchRequest) {
    setReply(id, { phase: "loading" }, request);
    postSearch(request).then(
      (data) => setReply(id, { phase: "done", data }),
      (error: unknown) =>
        setReply(id, {
          phase: "error",
          error: error instanceof ApiError ? error : new ApiError("SERVER_ERROR", "Failed"),
        }),
    );
  }

  /** The question a follow up refers to: the last one that was searched on its own. */
  function topic(): string | null {
    for (let i = turns.length - 1; i >= 0; i--) {
      const t = turns[i];
      if (!t.request) continue;
      if (t.reply.phase === "done" && t.reply.data.contextQuery) return t.reply.data.contextQuery;
      return t.request.query;
    }
    return null;
  }

  function send(value: string) {
    const query = value.trim();
    if (query.length < 2 || busy) return;
    setText("");
    const id = Date.now();
    const spoken = typedLang(query, lang);
    const kind = GREETING.test(query) ? "hello" : THANKS.test(query) ? "thanks" : null;
    if (kind) {
      setTurns((all) => [...all, { id, text: query, request: null, lang: spoken, reply: { phase: "fixed", kind } }]);
      return;
    }
    const request: SearchRequest = {
      query,
      previousQuery: topic(),
      uiLang: spoken,
      profile: { districtId: null, cropId: null, season: null },
      narrowing: [],
    };
    setTurns((all) => [...all, { id, text: query, request, lang: spoken, reply: { phase: "loading" } }]);
    fetchReply(id, request);
  }

  // A question typed on the home page arrives after "#", which is never sent to a server.
  useEffect(() => {
    const q = new URLSearchParams(hash.slice(1)).get("q");
    if (!q || handled.current === key) return;
    handled.current = key;
    navigate("/chat", { replace: true });
    send(q);
  }, [key, hash]);

  return (
    <div className="max-w-2xl mx-auto w-full min-h-[calc(100svh-4rem)] flex flex-col px-3 sm:px-4">
      <div className="flex-1 space-y-4 py-4" aria-live="polite">
        <Bubble lang={lang}>{UI[lang].hello}</Bubble>
        <p lang={lang} className="rounded-lg border border-[var(--accent)] p-2 text-xs font-bold text-[var(--text)]">
          {s.search.banner}
        </p>
        {turns.length === 0 && <ExampleQuestions onPick={send} />}
        {turns.map((turn, i) => (
          <div key={turn.id} ref={i === turns.length - 1 ? latest : undefined} className="space-y-3 scroll-mt-20">
            <div className="flex justify-end">
              <p className="max-w-[85%] break-words rounded-2xl rounded-br-sm bg-[#2F6B2F] text-white px-4 py-2.5 text-base">
                {turn.text}
              </p>
            </div>
            <LangOverride lang={turn.lang}>
              <AskedHazard question={turn.text} crop={turn.reply.phase === "done" ? turn.reply.data.groups[0]?.representative.crop : undefined} />
              <ReplyView turn={turn} onRetry={(narrowing) => turn.request && fetchReply(turn.id, { ...turn.request, narrowing })} />
            </LangOverride>
          </div>
        ))}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          send(text);
        }}
        className="sticky bottom-0 bg-[var(--bg)] py-3 space-y-2"
      >
        {turns.length > 0 && (
          <button
            type="button"
            lang={lang}
            onClick={() => setTurns([])}
            disabled={busy}
            className="text-xs font-bold underline text-[var(--text-muted)] cursor-pointer"
          >
            {UI[lang].fresh}
          </button>
        )}
        <div className="flex items-center rounded-full bg-[var(--card)] border border-[var(--border)] p-1.5 pl-4 focus-within:border-[var(--accent)]">
          <input
            value={text}
            onChange={(e) => setText(e.target.value)}
            maxLength={500}
            lang={lang}
            placeholder={s.home.placeholder}
            aria-label={s.home.placeholder}
            className="flex-1 min-w-0 bg-transparent text-base text-[var(--text)] placeholder-[var(--text-muted)] focus:outline-none"
          />
          <button
            type="submit"
            lang={lang}
            disabled={busy}
            className="px-4 py-2.5 rounded-full bg-[var(--btn-bg)] text-[var(--btn-text)] font-bold text-sm shrink-0 cursor-pointer disabled:opacity-50"
          >
            {s.home.button}
          </button>
        </div>
      </form>
    </div>
  );
}

function Bubble({ lang, children }: { lang: string; children: React.ReactNode }) {
  return (
    <p lang={lang} className="max-w-[90%] rounded-2xl rounded-bl-sm border border-[var(--border)] bg-[var(--card)] px-4 py-2.5 text-base text-[var(--text)]">
      {children}
    </p>
  );
}

function ReplyView({ turn, onRetry }: { turn: Turn; onRetry: (narrowing: Narrowing[]) => void }) {
  const { lang } = useLang();
  const s = getStrings(lang);
  const [showAll, setShowAll] = useState(false);
  const [skipped, setSkipped] = useState(false);
  const { reply, request } = turn;
  const narrowing = request?.narrowing ?? [];

  if (reply.phase === "fixed") return <Bubble lang={lang}>{UI[lang][reply.kind]}</Bubble>;
  if (reply.phase === "loading") return <Bubble lang={lang}>…</Bubble>;
  if (reply.phase === "error") return <SearchError error={reply.error} onRetry={() => onRetry(narrowing)} />;

  const { data } = reply;
  const context = data.contextQuery && (
    <p lang={lang} className="text-xs text-[var(--text-muted)] break-words">
      {UI[lang].about}: {data.contextQuery}
    </p>
  );

  if (data.status === "no_match") {
    return (
      <div className="space-y-1">
        {context}
        <Bubble lang={lang}>
          <span className="block font-bold">{s.noResults.heading}</span>
          <span className="block">{s.noResults.subtext}</span>
          <span className="block text-sm text-[var(--text-muted)]">{s.noResults.scope}</span>
        </Bubble>
        <OfficialLinks query={turn.text} />
      </div>
    );
  }

  if (data.status === "needs_question" && data.question && !skipped && narrowing.length < 2) {
    return (
      <div className="space-y-1">
        {context}
        <NarrowQuestion question={data.question} onAnswer={(item) => onRetry([...narrowing, item])} onSkip={() => setSkipped(true)} />
      </div>
    );
  }

  return (
    <div className="space-y-2">
      {context}
      <AnswerCaveat question={turn.text} followUp={Boolean(data.contextQuery)} />
      {(data.status === "needs_question" || data.confidence.level === "low") && (
        <p lang={lang} className="text-xs font-semibold text-[var(--text-muted)]">
          {s.search.lessCertain}
        </p>
      )}
      {data.groups.slice(0, showAll ? undefined : 1).map((g, i) => (
        <AnswerCard key={g.groupId} group={g} isTop={i === 0} />
      ))}
      {data.groups.length > 1 && (
        <button
          type="button"
          lang={lang}
          onClick={() => setShowAll((v) => !v)}
          aria-expanded={showAll}
          className="text-sm font-bold underline underline-offset-4 text-[var(--text)] cursor-pointer"
        >
          {showAll ? UI[lang].less : UI[lang].more(data.groups.length - 1)}
        </button>
      )}
    </div>
  );
}
