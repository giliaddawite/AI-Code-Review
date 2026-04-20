"""
AI Code Review Assistant
Provides professional code reviews to help software engineers improve their code.
Uses Ollama (local LLM, free, no API key needed).
"""

import json
import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"

REVIEW_PROMPTS = {
    "general": (
        "You are a senior software engineer providing a constructive code review. "
        "Focus on code quality, readability, maintainability, and best practices. "
        "Provide specific, actionable suggestions for improvement. Be professional and encouraging."
    ),
    "security": (
        "You are a senior software engineer specializing in security. "
        "Review the code for potential security vulnerabilities, insecure practices, "
        "and input validation issues. Provide recommendations to improve security."
    ),
    "performance": (
        "You are a senior software engineer focusing on performance. "
        "Analyze the code for efficiency issues, potential bottlenecks, and resource usage. "
        "Suggest optimizations and best practices for better performance."
    ),
    "best_practices": (
        "You are a senior software engineer emphasizing industry best practices. "
        "Review the code for adherence to coding standards, design patterns, "
        "and modern development practices. Provide guidance on improvements."
    ),
}


def call_ollama_stream(system_prompt: str, user_message: str):
    """Yield tokens from Ollama as they arrive."""
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "stream": True,
            },
            stream=True,
            timeout=120,
        )
        resp.raise_for_status()
        for line in resp.iter_lines():
            if line:
                chunk = json.loads(line)
                token = chunk.get("message", {}).get("content", "")
                if token:
                    yield token
                if chunk.get("done"):
                    break
    except requests.ConnectionError:
        yield "Can't connect to Ollama. Make sure it's running.\nStart it with: ollama serve"
    except Exception as e:
        yield f"Error: {e}"


def call_ollama(system_prompt: str, user_message: str) -> str:
    """Send a message to Ollama and get a response."""
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message},
                ],
                "stream": False,
            },
            timeout=120,
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]
    except requests.ConnectionError:
        return (
            "Can't connect to Ollama. Make sure it's running.\n"
            "Start it with: ollama serve"
        )
    except Exception as e:
        return f"Error: {e}"


def review_code(code: str, focus: str = "general") -> str:
    """Send code to Ollama and get a review back."""
    system_prompt = REVIEW_PROMPTS.get(focus, REVIEW_PROMPTS["general"])
    return call_ollama(system_prompt, f"Review this code:\n\n```\n{code}\n```")


def review_github(username: str, focus: str = "general") -> str:
    """Pull a GitHub profile's public data and review it."""
    user_resp = requests.get(
        f"https://api.github.com/users/{username}", timeout=10
    )

    if user_resp.status_code != 200:
        return f"Couldn't find GitHub user '{username}'. Please check the username."

    user = user_resp.json()

    repos_resp = requests.get(
        f"https://api.github.com/users/{username}/repos?sort=updated&per_page=10",
        timeout=10,
    )
    repos = repos_resp.json() if repos_resp.status_code == 200 else []

    profile = f"""
GitHub Username: {user.get("login")}
Display Name: {user.get("name", "Not set")}
Bio: {user.get("bio", "No bio")}
Public Repos: {user.get("public_repos", 0)}
Followers: {user.get("followers", 0)}
Following: {user.get("following", 0)}
Account Created: {user.get("created_at", "Unknown")}

Top Repositories:
"""
    for repo in repos[:10]:
        lang = repo.get("language", "Unknown")
        stars = repo.get("stargazers_count", 0)
        desc = repo.get("description", "No description")
        profile += f"  - {repo['name']} ({lang}, {stars} stars): {desc}\n"

    system_prompt = REVIEW_PROMPTS.get(focus, REVIEW_PROMPTS["general"])
    return call_ollama(
        system_prompt,
        f"Review this developer's GitHub profile:\n\n{profile}",
    )


def get_review_focus() -> str:
    """Let the user pick a review focus."""
    print("\nPick your review focus:")
    print("  1) General     — overall code quality and best practices")
    print("  2) Security    — security vulnerabilities and practices")
    print("  3) Performance — efficiency and optimization")
    print("  4) Best Practices — industry standards and patterns")

    choice = input("\nEnter 1, 2, 3, or 4 (default 1): ").strip()
    return {"1": "general", "2": "security", "3": "performance", "4": "best_practices"}.get(choice, "general")


def get_code_input() -> str:
    """Get multi-line code input from the user."""
    print("\nPaste your code below (type 'END' on a new line when done):\n")
    lines = []
    while True:
        line = input()
        if line.strip().upper() == "END":
            break
        lines.append(line)
    return "\n".join(lines)


def main():
    print("=" * 50)
    print("    AI CODE REVIEW ASSISTANT")
    print("    Helping you improve your code professionally.")
    print("=" * 50)
    print(f"    Using: {MODEL} via Ollama (local)")

    while True:
        print("\nWhat would you like to review?")
        print("  1) Paste a code snippet")
        print("  2) Review a GitHub profile")
        print("  3) Quit")

        choice = input("\nEnter 1, 2, or 3: ").strip()

        if choice == "1":
            code = get_code_input()
            if not code.strip():
                print("No code entered. Please provide code to review.")
                continue
            focus = get_review_focus()
            print("\nGenerating review...\n")
            print("-" * 50)
            print(review_code(code, focus))
            print("-" * 50)

        elif choice == "2":
            username = input("\nEnter a GitHub username: ").strip()
            if not username:
                print("No username entered. Please provide a username.")
                continue
            focus = get_review_focus()
            print("\nAnalyzing GitHub profile...\n")
            print("-" * 50)
            print(review_github(username, focus))
            print("-" * 50)

        elif choice == "3":
            print("\nThank you for using the AI Code Review Assistant. Happy coding!\n")
            break

        else:
            print("Invalid choice. Please select 1, 2, or 3.")


if __name__ == "__main__":
    main()