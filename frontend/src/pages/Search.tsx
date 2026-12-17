import { useEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { UI } from "../i18n/names";
import { getStrings } from "../i18n/strings";
import { useLang } from "../i18n/useLang";
import { AnswerCard } from "../features/search/components/AnswerCard";
import { AnswerCaveat } from "../features/search/components/AnswerCaveat";
import { AskedHazard } from "../features/search/components/AskedHazard";
import { EmptyState } from "../features/search/components/EmptyState";
import { ExampleQuestions } from "../features/search/components/ExampleQuestions";
import { NarrowQuestion } from "../features/search/components/NarrowQuestion";
import { ProfilePickers } from "../features/search/components/ProfilePickers";
import { SearchBar } from "../features/search/components/SearchBar";
import { SearchError } from "../features/search/components/SearchError";
import { Sidebar } from "../features/search/components/Sidebar";
import { Skeleton } from "../features/search/components/Skeleton";
import { useSearch } from "../features/search/hooks/useSearch";
import type { Narrowing, Profile, SearchData } from "../features/search/types";

const NO_PROFILE: Profile = { districtId: null, cropId: null, season: null };
const MAX_NARROWING = 3;

export function Search() {
  const navigate = useNavigate();
  const { key: locationKey, hash } = useLocation();
  // The question sits after "#", which browsers never send to a server, so hosts cannot log it.
  const submitted = (new URLSearchParams(hash.slice(1)).get("q") ?? "").trim();
  const [query, setQuery] = useState(submitted);
  const [profile, setProfile] = useState<Profile>(NO_PROFILE);
  const [narrowing, setNarrowing] = useState<Narrowing[]>([]);
  const [skipped, setSkipped] = useState(false);
  const [showAll, setShowAll] = useState(false);
  const { state, run, retry, reset } = useSearch();
  const { lang } = useLang();
  const s = getStrings(lang);
  const inputRef = useRef<HTMLInputElement>(null);
  const profileRef = useRef(profile);

  function start(text: string, nextProfile: Profile, nextNarrowing: Narrowing[]) {
    profileRef.current = nextProfile;
    setProfile(nextProfile);
    setNarrowing(nextNarrowing);
    setSkipped(false);
    setShowAll(false);
    run({ query: text, uiLang: lang, profile: nextProfile, narrowing: nextNarrowing });
  }

  // Runs on every navigation, not on language change: the stored answers do not depend on it.
  useEffect(() => {
    setQuery(submitted);
    if (submitted.length >= 2) start(submitted, profileRef.current, []);
    else reset();
  }, [locationKey, hash]);

  function submit(text: string) {
    const trimmed = text.trim();
    navigate({ hash: new URLSearchParams({ q: trimmed }).toString() }, { replace: trimmed === submitted });
  }

  function handleExample(example: string) {
    profileRef.current = NO_PROFILE;
    setProfile(NO_PROFILE);
    submit(example);
  }

  function handleProfile(next: Profile) {
    if (submitted.length >= 2) {
      start(submitted, next, []);
    } else {
      profileRef.current = next;
      setProfile(next);
    }
  }

  function handleDifferentQuestion() {
    setQuery("");
    inputRef.current?.focus();
  }

  function renderResult(data: SearchData) {
    if (data.status === "no_match") {
      return <EmptyState query={submitted} onRetry={() => inputRef.current?.focus()} />;
    }

    if (
      data.status === "needs_question" &&
      data.question &&
      !skipped &&
      narrowing.length < MAX_NARROWING
    ) {
      return (
        <NarrowQuestion
          question={data.question}
          onAnswer={(item) => start(submitted, profile, [...narrowing, item])}
          onSkip={() => setSkipped(true)}
        />
      );
    }

    const lessCertain = data.status === "needs_question" || data.confidence.level === "low";

    return (
      <div className="space-y-4">
        <div lang={lang}>
          <h1 className="text-xl md:text-2xl font-bold text-[var(--text)]">{s.search.heading}</h1>
        </div>

        <div
          role="note"
          lang={lang}
          className="rounded-lg border-2 border-[var(--accent)] bg-[var(--card)] p-3 text-sm font-bold text-[var(--text)]"
        >
          {s.search.banner}
        </div>

        {lessCertain && (
          <p lang={lang} className="text-sm font-semibold text-[var(--text-muted)]">
            {s.search.lessCertain}
          </p>
        )}
        {data.profileRelaxed && (
          <p lang={lang} className="text-sm font-semibold text-[var(--text-muted)]">
            {s.search.profileRelaxed}
          </p>
        )}

        <AnswerCaveat question={submitted} />

        <div className="space-y-4">
          {data.groups.slice(0, showAll ? undefined : 1).map((g, idx) => (
            <AnswerCard key={`${data.queryId}-${g.groupId}`} group={g} isTop={idx === 0} />
          ))}
          {data.groups.length > 1 && (
            <button
              type="button"
              lang={lang}
              onClick={() => setShowAll((v) => !v)}
              aria-expanded={showAll}
              className="w-full rounded-xl border border-[var(--border)] bg-[var(--card)] p-3 text-sm font-bold text-[var(--text)] cursor-pointer"
            >
              {showAll ? UI[lang].less : UI[lang].more(data.groups.length - 1)}
            </button>
          )}
        </div>
      </div>
    );
  }

  return (
    <div className="w-full min-h-[calc(100vh-4rem)] flex flex-col md:flex-row">
      <div className="w-full md:w-[76%] min-w-0 md:border-r md:border-[var(--border)] px-4 sm:px-6 md:px-10 py-6 space-y-5">
        <Link
          to="/"
          lang={lang}
          className="inline-flex items-center text-sm font-semibold text-[var(--text)] hover:text-[var(--accent)]"
        >
          {s.search.back}
        </Link>

        <SearchBar ref={inputRef} value={query} onChange={setQuery} onSubmit={() => submit(query)} />

        <ProfilePickers profile={profile} onChange={handleProfile} />

        {state.phase === "idle" && <ExampleQuestions onPick={handleExample} />}
        {state.phase === "loading" && <Skeleton />}
        {state.phase === "error" && <SearchError error={state.error} onRetry={retry} />}
        {state.phase === "done" && <AskedHazard question={submitted} crop={state.data.groups[0]?.representative.crop} />}
        {state.phase === "done" && renderResult(state.data)}
      </div>

      <div className="hidden md:block md:w-[24%]">
        <Sidebar onDifferentQuestion={handleDifferentQuestion} onSearchAgain={retry} />
      </div>
    </div>
  );
}
