import { forwardRef, useState } from "react";
import { Search } from "lucide-react";
import { getStrings } from "../../../i18n/strings";
import { useLang } from "../../../i18n/useLang";

interface SearchBarProps {
  value: string;
  onChange: (val: string) => void;
  onSubmit: () => void;
}

export const SearchBar = forwardRef<HTMLInputElement, SearchBarProps>(
  function SearchBar({ value, onChange, onSubmit }, ref) {
    const { lang } = useLang();
    const s = getStrings(lang);
    const [tooShort, setTooShort] = useState(false);

    function handleSubmit(e: React.FormEvent) {
      e.preventDefault();
      const short = value.trim().length < 2;
      setTooShort(short);
      if (!short) onSubmit();
    }

    return (
      <div className="space-y-1.5">
        <form
          onSubmit={handleSubmit}
          className="flex items-center rounded-full bg-[var(--card)] border border-[var(--border)] p-1.5 pl-4 shadow-sm focus-within:border-[var(--accent)]"
        >
          <Search className="w-5 h-5 text-[var(--text-muted)] shrink-0 mr-2.5" aria-hidden="true" />
          <input
            ref={ref}
            type="text"
            lang={lang}
            maxLength={500}
            value={value}
            onChange={(e) => {
              onChange(e.target.value);
              setTooShort(false);
            }}
            placeholder={s.home.placeholder}
            aria-label={s.home.placeholder}
            className="flex-1 bg-transparent text-[var(--text)] placeholder-[var(--text-muted)] text-base focus:outline-none min-w-0"
          />
          <button
            type="submit"
            lang={lang}
            className="px-4 sm:px-6 py-2.5 rounded-full bg-[var(--btn-bg)] text-[var(--btn-text)] font-bold text-sm shrink-0 cursor-pointer hover:opacity-90 transition-opacity"
          >
            {s.home.button}
          </button>
        </form>
        {tooShort && (
          <p role="alert" lang={lang} className="inline-block px-3 py-1 rounded-md bg-[var(--card)] text-sm font-semibold text-[var(--text)]">
            {s.errors.VALIDATION_ERROR}
          </p>
        )}
      </div>
    );
  }
);
