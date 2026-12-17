import { useEffect, useState } from "react";
import { BrowserRouter, Route, Routes, useLocation } from "react-router-dom";
import { LangProvider } from "./i18n/useLang";
import { Navbar } from "./components/Navbar";
import { Home } from "./pages/Home";
import { Search } from "./pages/Search";
import { Chat } from "./features/chat/Chat";
import { Evaluation } from "./pages/Evaluation";
import { About } from "./features/about/About";
import { NotFound } from "./pages/NotFound";

function AppShell({ dark, onToggleTheme }: { dark: boolean; onToggleTheme: () => void }) {
  const { pathname } = useLocation();
  const isHome = pathname === "/";

  return (
    <div className="min-h-[100svh] flex flex-col">
      <Navbar dark={dark} onToggleTheme={onToggleTheme} isHome={isHome} />
      <main className="flex-1 w-full">
        <Routes>
          <Route path="/" element={<Home dark={dark} />} />
          <Route path="/search" element={<Search />} />
          <Route path="/chat" element={<Chat />} />
          <Route path="/evaluation" element={<Evaluation />} />
          <Route path="/about" element={<About />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
    </div>
  );
}

export default function App() {
  const [dark, setDark] = useState<boolean>(() => {
    return localStorage.getItem("fqf_theme") === "dark";
  });

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
    localStorage.setItem("fqf_theme", dark ? "dark" : "light");
  }, [dark]);

  return (
    <LangProvider>
      <BrowserRouter>
        <AppShell dark={dark} onToggleTheme={() => setDark((d) => !d)} />
      </BrowserRouter>
    </LangProvider>
  );
}
