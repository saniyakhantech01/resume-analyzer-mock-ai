import "./styles/app.css";
import { createRoot } from "react-dom/client";
import { useState, useEffect } from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ScanText, Moon, Sun, ArrowUpRight } from "lucide-react";
import { Home } from "./pages/Home";
import { Upload } from "./features/Upload";
import { Results } from "./pages/Results";
import { Button } from "./components/ui/button";
import { useAnalysis } from "./hooks/useAnalysis";
const client = new QueryClient({
  defaultOptions: { mutations: { gcTime: 0 } },
});
function App() {
  const [dark, theme] = useState(false),
    [page, go] = useState("home");
  const analysis = useAnalysis(go);
  useEffect(() => {
    window.scrollTo(0, 0);
    document.querySelector("main")?.focus({ preventScroll: true });
  }, [page]);
  function navigate(p: string) {
    analysis.reset();
    go(p);
  }
  const start = () => navigate("upload");
  return (
    <div className={dark ? "dark" : ""}>
      <header inert={analysis.isPending}>
        <div className="wrap flex items-center justify-between gap-2 py-4">
          <button
            className="flex items-center gap-2 font-bold tracking-tight text-lg"
            onClick={() => navigate("home")}
          >
            <ScanText
              className="bg-indigo-600 text-white rounded-xl p-2"
              size={39}
            />
            AI Resume Analyzer
          </button>
          <nav className="hidden md:flex gap-7 text-sm font-medium">
            {page === "home" && (
              <>
                <a href="#how">How it works</a>
                <a href="#privacy">Privacy</a>
                <a href="#faq">FAQ</a>
              </>
            )}
            <a href="https://github.com/saniyakhantech01/resume-analyzer-mock-ai">
              GitHub <ArrowUpRight className="inline" size={16} />
            </a>
          </nav>
          <div className="flex items-center gap-3">
            <Button
              size="icon"
              variant="ghost"
              aria-label="Toggle theme"
              onClick={() => theme(!dark)}
            >
              {dark ? <Sun /> : <Moon size={19} />}
            </Button>
            {page === "home" && (
              <Button
                className="hidden sm:inline-flex"
                size="sm"
                onClick={start}
              >
                Get started
              </Button>
            )}
          </div>
        </div>
      </header>
      <main tabIndex={-1}>
        {analysis.error && (
          <div className="wrap" role="alert">
            {analysis.error.message} · Please try again.
          </div>
        )}
        {analysis.isPending && (
          <div className="loading" role="status">
            <div className="panel">
              <h2>Analyzing your resume…</h2>
              <progress />
              <div className="animate-pulse h-28 rounded-xl bg-indigo-100" />
            </div>
          </div>
        )}
        <div inert={analysis.isPending}>
          {page === "home" ? (
            <Home start={start} demo={() => analysis.mutate(null)} />
          ) : page === "upload" ? (
            <Upload run={analysis.mutate} />
          ) : (
            analysis.data && (
              <Results
                a={analysis.data}
                report={page === "report"}
                toggle={() => go(page === "report" ? "dashboard" : "report")}
                start={start}
              />
            )
          )}
        </div>
      </main>
    </div>
  );
}
createRoot(document.getElementById("root")!).render(
  <QueryClientProvider client={client}>
    <App />
  </QueryClientProvider>,
);
