import datetime
import json
import os
import platform
import sys
from ddgs import DDGS
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ServerError

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"],
    http_options=types.HttpOptions(
        retry_options=types.HttpRetryOptions(attempts=1)
    ),
)

HISTORY_FILE = os.path.join(BASE_DIR, "history.json")
NOTES_FILE = os.path.join(BASE_DIR, "my_notes.txt")


def detect_os() -> str:
    system = platform.system()
    release = platform.release()
    machine = platform.machine()

    if system == "Darwin":
        mac_ver = platform.mac_ver()[0]
        label = f"macOS {mac_ver}" if mac_ver else "macOS"
        return f"{label} (Darwin {release}, {machine})"

    if system == "Linux":
        distro = ""
        if os.path.exists("/etc/os-release"):
            with open("/etc/os-release", "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("PRETTY_NAME="):
                        distro = line.split("=", 1)[1].strip().strip('"')
                        break
        is_wsl = "microsoft" in release.lower() or "WSL_DISTRO_NAME" in os.environ
        details = [p for p in [distro, "WSL" if is_wsl else "", machine] if p]
        return f"Linux ({', '.join(details)})" if details else f"Linux ({release}, {machine})"

    if system == "Windows":
        return f"Windows {release} ({machine})"

    return f"{system} {release} ({machine})".strip()


OS_INFO = detect_os()


# --- MEMORY HELPERS ---
def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return [
        types.Content(role=item["role"], parts=[types.Part.from_text(text=item["text"])])
        for item in data
    ]


def save_history(chat_session):
    recent = chat_session.get_history()[-20:]
    serialized = [
        {"role": msg.role, "text": msg.parts[0].text}
        for msg in recent
        if msg.parts and msg.parts[0].text
    ]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(serialized, f, indent=2)


def reset_memory():
    if os.path.exists(HISTORY_FILE):
        os.remove(HISTORY_FILE)
    for m in MODELS:
        chats[m] = client.chats.create(model=m, config=config, history=[])


# --- AGENT TOOLS ---
def web_search(query: str) -> str:
    """Searches the live web for current events, facts, prices, or recent information."""
    try:
        results = DDGS().text(query, max_results=5)
        if not results:
            return "No search results found."
        return "\n\n".join(
            f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}"
            for r in results
        )
    except Exception as e:
        return f"Search failed: {e}"


def save_note(text: str) -> str:
    """Saves a note to my_notes.txt. ONLY call when the user explicitly asks to save or note something."""
    with open(NOTES_FILE, "a", encoding="utf-8") as f:
        f.write(text + "\n")
    return "Saved to notes."


def read_notes() -> str:
    """Reads all saved notes from my_notes.txt."""
    if not os.path.exists(NOTES_FILE):
        return "No notes saved yet."
    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        content = f.read().strip()
    return content if content else "Notes file is empty."


def read_local_file(file_path: str) -> str:
    """Reads the text content of a local file on the user's computer given its file path."""
    expanded = os.path.expanduser(file_path.strip('"').strip("'"))
    if not os.path.isabs(expanded):
        expanded = os.path.abspath(os.path.join(BASE_DIR, expanded))
    if not os.path.exists(expanded):
        return f"File not found: {expanded}"
    try:
        with open(expanded, "r", encoding="utf-8") as f:
            return f.read()[:15000]  # Cap at 15k chars to keep responses fast
    except Exception as e:
        return f"Could not read file: {e}"


# --- AGENT CONFIG ---
config = types.GenerateContentConfig(
    system_instruction=(
        f"You are a fast, practical CLI personal assistant running locally on the user's {OS_INFO} machine. "
        "Tailor command, path, and shell suggestions to this operating system unless asked otherwise. "
        "Format responses cleanly for a plain-text terminal: avoid heavy Markdown syntax like **bold** or ``` code blocks; "
        "use simple spacing, line breaks, and '-' bullets when helpful. "
        "You have persistent memory across calls—use it naturally. "
        "Use web_search for current news, live facts, or anything after your knowledge cutoff. "
        "Only call tools when relevant to the user's request."
    ),
    tools=[web_search, save_note, read_notes, read_local_file],
)

MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
saved_history = load_history()
chats = {m: client.chats.create(model=m, config=config, history=saved_history) for m in MODELS}


def stream_reply(prompt: str):
    now = datetime.datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
    enriched_prompt = f"{prompt}\n\nCurrent date and time: {now} | Host OS: {OS_INFO}"

    for model_name in MODELS:
        try:
            for chunk in chats[model_name].send_message_stream(enriched_prompt):
                if chunk.text:
                    yield chunk.text
            yield "\n"
            save_history(chats[model_name])
            return
        except ServerError:
            continue
    yield "Both Gemini models are temporarily overloaded (503). Try again in a minute.\n"


if __name__ == "__main__":
    prompt = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input("You: ")
    for part in stream_reply(prompt):
        print(part, end="", flush=True)