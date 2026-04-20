# AI Code Review Assistant

A local AI-powered code review tool with a React UI. Paste a code snippet or enter a GitHub username and get a streamed review — no API keys required.

Built on [Ollama](https://ollama.com) running `llama3.2` locally.

---

## Features

- **Code review** — paste any snippet and get instant feedback
- **GitHub profile review** — analyze a developer's public repos and activity
- **4 review modes** — General, Security, Performance, Best Practices
- **Streaming output** — tokens appear as they're generated, no waiting
- **Fully local** — no data leaves your machine

---

## Prerequisites

- [Python 3.9+](https://www.python.org/downloads/)
- [Node.js 18+](https://nodejs.org/)
- [Ollama](https://ollama.com) with `llama3.2` pulled

```bash
ollama pull llama3.2
```

---

## Getting Started

**1. Clone the repo**

```bash
git clone <repo-url>
cd "AI Code Roast generator"
```

**2. Start the backend**

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Runs on `http://localhost:5000`.

**3. Start the frontend**

```bash
cd frontend
npm install
npm run dev
```

Runs on `http://localhost:3000`.

**4. Start Ollama**

```bash
ollama serve
```

Then open `http://localhost:3000` in your browser.

---

## Project Structure

```
.
├── roast.py              # Core review logic (Ollama integration)
├── backend/
│   ├── app.py            # Flask API — streams reviews via SSE
│   └── requirements.txt
└── frontend/
    ├── index.html
    ├── vite.config.js
    └── src/
        ├── main.jsx
        ├── App.jsx       # UI — tabs, focus selector, streaming result panel
        └── App.css
```

---

## Review Modes

| Mode | Focus |
|------|-------|
| General | Code quality, readability, maintainability |
| Security | Vulnerabilities, input validation, insecure practices |
| Performance | Efficiency, bottlenecks, resource usage |
| Best Practices | Design patterns, coding standards, modern conventions |
