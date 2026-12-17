import { forwardRef } from "react";
import { Search } from "lucide-react";
import { STRINGS } from "../i18n/strings";

interface SearchBarProps {
  value: string;
  onChange: (val: string) => void;
  onSubmit: () => void;
  placeholder?: string;
  buttonLabel?: string;
}

export const SearchBar = forwardRef<HTMLInputElement, SearchBarProps>(
  function SearchBar(
    {
      value,
      onChange,
      onSubmit,
      placeholder = STRINGS.home.placeholder,
      buttonLabel = STRINGS.home.button,
    },
    ref
  ) {
    function handleSubmit(e: React.FormEvent) {
      e.preventDefault();
      if (!value.trim()) return;
      onSubmit();
    }

    return (
      <form
        onSubmit={handleSubmit}
        className="flex items-center rounded-full bg-[var(--card)] border border-[var(--border)] p-1.5 pl-4 shadow-sm focus-within:border-[var(--accent)]"
      >
        <Search className="w-5 h-5 text-[var(--text-muted)] shrink-0 mr-2.5" aria-hidden="true" />
        <input
          ref={ref}
          type="text"
          lang="mr"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder={placeholder}
          aria-label={placeholder}
          className="flex-1 bg-transparent text-[var(--text)] placeholder-[var(--text-muted)] text-base focus:outline-none min-w-0"
        />
        <button
          type="submit"
          className="px-6 py-2.5 rounded-full bg-[var(--btn-bg)] text-[var(--btn-text)] font-bold text-sm shrink-0 cursor-pointer hover:opacity-90 transition-opacity"
        >
          {buttonLabel}
        </button>
      </form>
    );
  }
);
