import { useState } from "react";

const FOCUS_OPTIONS = [
  { value: "general", label: "General", desc: "Code quality & readability" },
  { value: "security", label: "Security", desc: "Vulnerabilities & practices" },
  { value: "performance", label: "Performance", desc: "Efficiency & optimization" },
  { value: "bestPractices", label: "Best Practices", desc: "Standards & patterns" },
];

function FocusSelector({ value, onChange }) {
  return (
    <div className="focus-grid">
      {FOCUS_OPTIONS.map((opt) => (
        <button
          key={opt.value}
          className={`focus-btn ${value === opt.value ? "active" : ""}`}
          onClick={() => onChange(opt.value)}
          type="button"
        >
          <span className="focus-label">{opt.label}</span>
          <span className="focus-desc">{opt.desc}</span>
        </button>
      ))}
    </div>
  );
}

function ResultPanel({ result, streaming }) {
  if (!result && !streaming) return null;
  return (
    <div className="result-panel">
      <div className="result-header">
        <span className="result-dot" />
        Review Result
      </div>
      <pre className="result-body">
        {result}
        {streaming && <span className="cursor" />}
      </pre>
    </div>
  );
}

export default function App() {
  const [tab, setTab] = useState("code");
  const [code, setCode] = useState("");
  const [username, setUsername] = useState("");
  const [focus, setFocus] = useState("general");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(e) {
    e.preventDefault();
    setResult("");
    setError("");
    setLoading(true);

    try {
      const endpoint = tab === "code" ? "/api/review/code" : "/api/review/github";
      const apiFocus = focus === "bestPractices" ? "best_practices" : focus;
      const body = tab === "code" ? { code, focus: apiFocus } : { username, focus: apiFocus };

      const res = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });

      if (!res.ok) {
        const data = await res.json();
        setError(data.error || "Something went wrong.");
        return;
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop(); // keep incomplete last line

        for (const line of lines) {
          if (!line.startsWith("data: ")) continue;
          const payload = line.slice(6);
          if (payload === "[DONE]") { setLoading(false); return; }
          try {
            const parsed = JSON.parse(payload);
            if (parsed.error) { setError(parsed.error); return; }
            if (parsed.token) setResult((prev) => prev + parsed.token);
          } catch { /* skip malformed chunk */ }
        }
      }
    } catch {
      setError("Could not reach the backend. Is it running on port 5000?");
    } finally {
      setLoading(false);
    }
  }

  const canSubmit =
    !loading && (tab === "code" ? code.trim() : username.trim());

  return (
    <div className="app">
      <header className="app-header">
        <div className="header-icon">⚙</div>
        <div>
          <h1>AI Code Review</h1>
          <p>Powered by Ollama · llama3.2</p>
        </div>
      </header>

      <main className="app-main">
        <div className="card">
          <div className="tabs">
            <button
              className={`tab ${tab === "code" ? "active" : ""}`}
              onClick={() => { setTab("code"); setResult(""); setError(""); }}
            >
              Code Snippet
            </button>
            <button
              className={`tab ${tab === "github" ? "active" : ""}`}
              onClick={() => { setTab("github"); setResult(""); setError(""); }}
            >
              GitHub Profile
            </button>
          </div>

          <form onSubmit={handleSubmit} className="form">
            {tab === "code" ? (
              <div className="field">
                <label>Paste your code</label>
                <textarea
                  value={code}
                  onChange={(e) => setCode(e.target.value)}
                  placeholder="// paste your code here..."
                  rows={12}
                  spellCheck={false}
                />
              </div>
            ) : (
              <div className="field">
                <label>GitHub username</label>
                <input
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="e.g. torvalds"
                />
              </div>
            )}

            <div className="field">
              <label>Review focus</label>
              <FocusSelector value={focus} onChange={setFocus} />
            </div>

            {error && <p className="error-msg">{error}</p>}

            <button
              type="submit"
              className="submit-btn"
              disabled={!canSubmit}
            >
              {loading ? (
                <span className="spinner-row">
                  <span className="spinner" /> Analyzing…
                </span>
              ) : (
                "Run Review"
              )}
            </button>
          </form>
        </div>

        <ResultPanel result={result} streaming={loading} />
      </main>
    </div>
  );
}
