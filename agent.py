import datetime
import json
import mimetypes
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
CURRENT_CWD = BASE_DIR

TEXT_EXTENSIONS = {
    ".txt", ".md", ".csv", ".tsv", ".json", ".yaml", ".yml", ".xml", ".html",
    ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".c", ".cpp", ".h", ".go",
    ".rs", ".sh", ".ps1", ".sql", ".log", ".ini", ".cfg", ".toml", ".env",
}

BINARY_MIME_MAP = {
    ".pdf": "application/pdf",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".mp3": "audio/mp3",
    ".wav": "audio/wav",
    ".m4a": "audio/mp4",
}

MAX_TEXT_CHARS = 25000
MAX_INLINE_BYTES = 18 * 1024 * 1024  # Keep inline payload safely under 20 MB


def detect_os() -> str:
    system = platform.system()
    release = platform.release()
    machine = platform.machine()
    if system == "Darwin":
        mac_ver = platform.mac_ver()[0]
        return f"macOS {mac_ver} ({machine})".strip()
    if system == "Linux":
        distro = ""
        if os.path.exists("/etc/os-release"):
            with open("/etc/os-release", "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("PRETTY_NAME="):
                        distro = line.split("=", 1)[1].strip().strip('"')
                        break
        return f"Linux ({distro}, {machine})" if distro else f"Linux ({release}, {machine})"
    if system == "Windows":
        return f"Windows {release} ({machine})"
    return f"{system} {release} ({machine})".strip()


OS_INFO = detect_os()
MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]


def resolve_path(target_path: str) -> str:
    cleaned = os.path.expanduser(target_path.strip('"').strip("'").strip())
    if os.path.isabs(cleaned):
        return os.path.normpath(cleaned)
    return os.path.normpath(os.path.join(CURRENT_CWD, cleaned))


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


def list_directory(folder_path: str = ".") -> str:
    """Lists files and folders in a directory. Defaults to the user's current terminal directory."""
    resolved = resolve_path(folder_path or ".")
    if not os.path.exists(resolved):
        return f"Directory not found: {resolved}"
    if not os.path.isdir(resolved):
        return f"Not a directory: {resolved}"
    try:
        items = []
        for name in sorted(os.listdir(resolved)):
            full = os.path.join(resolved, name)
            tag = "[DIR]" if os.path.isdir(full) else f"({os.path.getsize(full)} bytes)"
            items.append(f"{name} {tag}")
        return f"Directory: {resolved}\n" + ("\n".join(items) if items else "(empty directory)")
    except Exception as e:
        return f"Could not list directory: {e}"


def read_local_file(file_path: str, focus: str = "Extract all key text, structure, and details accurately.") -> str:
    """Reads or inspects a local file (text, code, CSV, JSON, PDF, image, or audio) relative to the user's current terminal directory or by full path."""
    resolved = resolve_path(file_path)
    if not os.path.exists(resolved):
        return f"File not found: {resolved}"
    if os.path.isdir(resolved):
        return f"Path is a directory, not a file: {resolved}. Use list_directory instead."

    ext = os.path.splitext(resolved)[1].lower()
    file_size = os.path.getsize(resolved)

    try:
        # 1. Plain-text & source files
        if ext in TEXT_EXTENSIONS or ext == "":
            with open(resolved, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()[:MAX_TEXT_CHARS]
            return f"File: {resolved}\n\n{content}"

        # 2. Native multimodal files (PDFs, images, audio) via Gemini
        mime_type = BINARY_MIME_MAP.get(ext) or mimetypes.guess_type(resolved)[0]
        if mime_type and (
            mime_type == "application/pdf"
            or mime_type.startswith("image/")
            or mime_type.startswith("audio/")
        ):
            if file_size > MAX_INLINE_BYTES:
                return f"File is too large ({file_size} bytes) for inline reading. Keep files under 18 MB."
            with open(resolved, "rb") as f:
                raw_bytes = f.read()

            for model_name in MODELS:
                try:
                    resp = client.models.generate_content(
                        model=model_name,
                        contents=[
                            types.Part.from_bytes(data=raw_bytes, mime_type=mime_type),
                            f"Inspect this file ({os.path.basename(resolved)}) thoroughly. {focus}",
                        ],
                    )
                    return f"File: {resolved} ({mime_type})\n\n{resp.text}"
                except ServerError:
                    continue
            return "Gemini models are temporarily busy while reading the file. Try again in a minute."

        return f"Unsupported file format '{ext}' for {resolved}."
    except Exception as e:
        return f"Could not read file: {e}"


# --- AGENT CONFIG ---
config = types.GenerateContentConfig(
    system_instruction=(
        f"You are a fast, practical CLI personal assistant running locally on the user's {OS_INFO} machine. "
        "Tailor command, path, and shell suggestions to this operating system unless asked otherwise. "
        "Structure responses cleanly using lightweight Markdown (headings, **bold**, bullet points, and fenced code blocks) "
        "for terminal rendering, and avoid wide Markdown tables. "
        "Relative file or folder paths automatically resolve against the user's current terminal working directory. "
        "When the user refers to a file or folder in their current directory (e.g. 'read resume.pdf' or 'what files are here?'), "
        "call list_directory or read_local_file directly. "
        "You have persistent memory across calls—use it naturally. "
        "Use web_search for current news, live facts, or anything after your knowledge cutoff. "
        "Only call tools when relevant to the user's request. "
        "Keep your responses crisp, to the point and avoid responding with long responses and be token efficient. "
    ),
    tools=[web_search, save_note, read_notes, list_directory, read_local_file],
)

saved_history = load_history()
chats = {m: client.chats.create(model=m, config=config, history=saved_history) for m in MODELS}


def stream_reply(prompt: str, cwd: str | None = None):
    global CURRENT_CWD
    if cwd and os.path.isdir(cwd):
        CURRENT_CWD = cwd
    else:
        CURRENT_CWD = BASE_DIR

    now = datetime.datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
    enriched_prompt = f"{prompt}\n\n[Context | Time: {now} | OS: {OS_INFO} | Terminal CWD: {CURRENT_CWD}]"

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
    for part in stream_reply(prompt, cwd=os.getcwd()):
        print(part, end="", flush=True)