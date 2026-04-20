"""Flask API wrapper for roast.py — exposes code/GitHub review as streaming SSE endpoints."""

import json
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS
from roast import REVIEW_PROMPTS, call_ollama_stream
import requests as req

app = Flask(__name__)
CORS(app)

SSE_HEADERS = {
    "Cache-Control": "no-cache",
    "X-Accel-Buffering": "no",
}


def sse(payload: dict) -> str:
    return f"data: {json.dumps(payload)}\n\n"


def stream_review(system_prompt: str, user_message: str):
    try:
        for token in call_ollama_stream(system_prompt, user_message):
            yield sse({"token": token})
    except Exception as e:
        yield sse({"error": str(e)})
    yield "data: [DONE]\n\n"


@app.route("/api/review/code", methods=["POST"])
def api_review_code():
    data = request.get_json()
    code = data.get("code", "").strip()
    focus = data.get("focus", "general")

    if not code:
        return jsonify({"error": "No code provided."}), 400

    system_prompt = REVIEW_PROMPTS.get(focus, REVIEW_PROMPTS["general"])
    user_message = f"Review this code:\n\n```\n{code}\n```"

    return Response(
        stream_with_context(stream_review(system_prompt, user_message)),
        content_type="text/event-stream",
        headers=SSE_HEADERS,
    )


@app.route("/api/review/github", methods=["POST"])
def api_review_github():
    data = request.get_json()
    username = data.get("username", "").strip()
    focus = data.get("focus", "general")

    if not username:
        return jsonify({"error": "No GitHub username provided."}), 400

    user_resp = req.get(f"https://api.github.com/users/{username}", timeout=10)
    if user_resp.status_code != 200:
        return jsonify({"error": f"Couldn't find GitHub user '{username}'."}), 404

    user = user_resp.json()
    repos_resp = req.get(
        f"https://api.github.com/users/{username}/repos?sort=updated&per_page=10",
        timeout=10,
    )
    repos = repos_resp.json() if repos_resp.status_code == 200 else []

    profile = (
        f"GitHub Username: {user.get('login')}\n"
        f"Display Name: {user.get('name', 'Not set')}\n"
        f"Bio: {user.get('bio', 'No bio')}\n"
        f"Public Repos: {user.get('public_repos', 0)}\n"
        f"Followers: {user.get('followers', 0)}\n"
        f"Following: {user.get('following', 0)}\n"
        f"Account Created: {user.get('created_at', 'Unknown')}\n\nTop Repositories:\n"
    )
    for repo in repos[:10]:
        profile += (
            f"  - {repo['name']} ({repo.get('language', 'Unknown')}, "
            f"{repo.get('stargazers_count', 0)} stars): {repo.get('description', 'No description')}\n"
        )

    system_prompt = REVIEW_PROMPTS.get(focus, REVIEW_PROMPTS["general"])
    user_message = f"Review this developer's GitHub profile:\n\n{profile}"

    return Response(
        stream_with_context(stream_review(system_prompt, user_message)),
        content_type="text/event-stream",
        headers=SSE_HEADERS,
    )


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(port=5000, debug=True)
