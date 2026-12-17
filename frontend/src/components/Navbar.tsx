import { useState } from "react";
import { NavLink } from "react-router-dom";
import { Menu, Wheat, X } from "lucide-react";
import { ThemeToggle } from "./ThemeToggle";
import { UI } from "../i18n/names";
import { getStrings } from "../i18n/strings";
import { useLang, type Lang } from "../i18n/useLang";

interface NavbarProps {
  dark: boolean;
  onToggleTheme: () => void;
  isHome: boolean;
}

export function Navbar({ dark, onToggleTheme, isHome }: NavbarProps) {
  const [menuOpen, setMenuOpen] = useState(false);
  const { lang, setLang } = useLang();
  const s = getStrings(lang);
  const useDarkNav = isHome || dark;

  const langSwitcher = (
    <div
      role="group"
      aria-label={s.common.language}
      className={`inline-flex items-center rounded-lg border overflow-hidden ${
        useDarkNav ? "border-[#3A3220]" : "border-[var(--border)]"
      }`}
    >
      {(
        [
          { code: "mr", label: "मराठी" },
          { code: "hi", label: "हिन्दी" },
          { code: "en", label: "EN" },
        ] as Array<{ code: Lang; label: string }>
      ).map((item) => (
        <button
          key={item.code}
          type="button"
          onClick={() => setLang(item.code)}
          aria-pressed={lang === item.code}
          className={`px-2.5 py-1.5 text-xs font-bold cursor-pointer transition-colors ${
            lang === item.code
              ? "bg-[#2F6B2F] text-white"
              : useDarkNav
                ? "bg-[#1A170F] text-[#F3E9D2] hover:bg-[#2A2417]"
                : "bg-[var(--card)] text-[var(--text)] hover:bg-[var(--border)]/40"
          }`}
        >
          {item.label}
        </button>
      ))}
    </div>
  );

  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `px-3 py-2 rounded-lg text-sm font-semibold transition-colors ${
      isActive
        ? useDarkNav
          ? "text-[#E9BC55] underline underline-offset-4"
          : "text-[var(--btn-bg)] underline underline-offset-4"
        : useDarkNav
          ? "text-[#F3E9D2] hover:text-[#E9BC55]"
          : "text-[var(--text)] hover:opacity-80"
    }`;

  return (
    <header
      className={`border-b ${
        useDarkNav
          ? "border-[#3A3220] bg-[#12100A] text-[#F3E9D2]"
          : "border-[var(--border)] bg-[var(--card)] text-[var(--text)]"
      }`}
    >
      <div className="w-full px-4 sm:px-6 md:px-10 h-16 flex items-center justify-between gap-4">
        <NavLink
          to="/"
          className={`flex items-center gap-2.5 font-bold text-lg ${
            useDarkNav ? "text-[#F3E9D2]" : "text-[var(--text)]"
          }`}
        >
          <span className="w-8 h-8 rounded-full bg-[#2A2212] border border-[#E9B949] flex items-center justify-center text-[#E9B949]">
            <Wheat className="w-5 h-5" aria-hidden="true" />
          </span>
          <span>{s.appName}</span>
        </NavLink>

        <div className="hidden md:flex items-center gap-3">
          <nav aria-label={s.common.mainMenu} className="flex items-center gap-1">
            <NavLink to="/" end className={linkClass}>
              {s.nav.home}
            </NavLink>
            <NavLink to="/chat" className={linkClass}>
              {UI[lang].chat}
            </NavLink>
            <NavLink to="/evaluation" className={linkClass}>
              {s.nav.evaluation}
            </NavLink>
            <NavLink to="/about" className={linkClass}>
              {s.nav.about}
            </NavLink>
          </nav>
          {langSwitcher}
          <ThemeToggle dark={dark} onToggle={onToggleTheme} />
        </div>

        <div className="flex md:hidden items-center gap-2">
          {langSwitcher}
          <button
            type="button"
            onClick={() => setMenuOpen((o) => !o)}
            aria-label={menuOpen ? s.common.closeMenu : s.common.openMenu}
            aria-expanded={menuOpen}
            className={`p-2 rounded-lg border ${
              useDarkNav ? "border-[#3A3220] text-[#F3E9D2]" : "border-[var(--border)] text-[var(--text)]"
            }`}
          >
            {menuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {menuOpen && (
        <nav
          aria-label={s.common.mainMenu}
          className={`md:hidden border-t px-4 py-3 flex flex-col gap-1 ${
            useDarkNav ? "border-[#3A3220] bg-[#12100A]" : "border-[var(--border)] bg-[var(--card)]"
          }`}
        >
          <NavLink to="/" end className={linkClass} onClick={() => setMenuOpen(false)}>
            {s.nav.home}
          </NavLink>
          <NavLink to="/chat" className={linkClass} onClick={() => setMenuOpen(false)}>
            {UI[lang].chat}
          </NavLink>
          <NavLink to="/evaluation" className={linkClass} onClick={() => setMenuOpen(false)}>
            {s.nav.evaluation}
          </NavLink>
          <NavLink to="/about" className={linkClass} onClick={() => setMenuOpen(false)}>
            {s.nav.about}
          </NavLink>
          <div className="px-3 py-2">
            <ThemeToggle dark={dark} onToggle={onToggleTheme} />
          </div>
        </nav>
      )}
    </header>
  );
}
