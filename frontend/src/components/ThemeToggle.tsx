import { Moon, Sun } from "lucide-react";
import { getStrings } from "../i18n/strings";
import { useLang } from "../i18n/useLang";

interface ThemeToggleProps {
  dark: boolean;
  onToggle: () => void;
}

export function ThemeToggle({ dark, onToggle }: ThemeToggleProps) {
  const { lang } = useLang();
  const s = getStrings(lang);
  return (
    <button
      type="button"
      onClick={onToggle}
      aria-label={dark ? s.common.lightMode : s.common.darkMode}
      className="inline-flex items-center justify-center w-11 h-7 rounded-full border border-[var(--border)] bg-[#1A170F] text-[#E9BC55] cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--accent)]"
    >
      {dark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
    </button>
  );
}
