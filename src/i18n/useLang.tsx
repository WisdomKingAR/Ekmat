import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

export type Lang = "mr" | "hi" | "en";

interface LangContextValue {
  lang: Lang;
  setLang: (lang: Lang) => void;
}

const LangContext = createContext<LangContextValue>({
  lang: "mr",
  setLang: () => {},
});

export function LangProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>(() => {
    const saved = localStorage.getItem("fqf_lang");
    if (saved === "mr" || saved === "hi" || saved === "en") return saved;
    return "mr";
  });

  function setLang(next: Lang) {
    setLangState(next);
    localStorage.setItem("fqf_lang", next);
  }

  useEffect(() => {
    document.documentElement.lang = lang;
  }, [lang]);

  return (
    <LangContext.Provider value={{ lang, setLang }}>
      {children}
    </LangContext.Provider>
  );
}

export function useLang() {
  return useContext(LangContext);
}
