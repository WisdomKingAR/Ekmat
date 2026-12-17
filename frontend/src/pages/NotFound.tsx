import { Link } from "react-router-dom";
import { getStrings } from "../i18n/strings";
import { useLang } from "../i18n/useLang";

export function NotFound() {
  const { lang } = useLang();
  const s = getStrings(lang);

  return (
    <div className="card-surface p-8 text-center space-y-4">
      <h1 lang={lang} className="text-2xl font-bold text-[var(--text)]">
        {s.notFound.heading}
      </h1>
      <Link
        to="/"
        lang={lang}
        className="inline-block px-6 py-2.5 rounded-full bg-[var(--btn-bg)] text-[var(--btn-text)] text-sm font-bold"
      >
        {s.notFound.backHome}
      </Link>
    </div>
  );
}
