# ask-daemon

A lightweight, streaming command-line AI assistant that runs locally on your computer. Query Gemini directly from your terminal with `ask`, automatically detect the host OS, work with files in your current directory (text, PDFs, images, audio), search the web, save notes, and keep recent conversation context in memory—without opening a browser or paying Python's startup overhead on every prompt.

> **New to this?** You do not need Git or programming experience. Choose the instructions for your computer below. You will install Python once, create a Google Gemini API key, and copy a few commands into your terminal.

---

## What you need

- **A Windows, macOS, or Linux computer** connected to the internet.
- **Python 3.10 or later.** If it is not already installed, the steps below show where to get it.
- **A Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey). Google may have usage limits or charges depending on your account and current plan; check Google's terms and usage before using it.
- **Your computer's terminal app** (PowerShell / Windows Terminal on Windows; Terminal on macOS and Linux) with `curl` available (`curl.exe` is built into Windows 10/11, and `curl` is preinstalled on macOS and most Linux distributions).

---

## 1. Download the project (all platforms)

If you are viewing this project on GitHub, choose **Code** and then **Download ZIP** (or clone the repository with Git). Extract the ZIP and note the full path to the `ask-daemon` folder.

---

## 2. Install Python and packages (choose your platform)

Follow the steps for **one** platform. Run each command inside the extracted `ask-daemon` folder.
The package installation commands use the project's [`requirements.txt`](./requirements.txt), so all platforms install the same dependencies.

### Windows

#### Install Python
If Python is not installed, download and install it from [python.org/downloads](https://www.python.org/downloads/). During installation, select **Add python.exe to PATH** if that option appears, then close and reopen PowerShell.

#### Open PowerShell in the project folder
1. Open the extracted `ask-daemon` folder in File Explorer.
2. Right-click an empty area inside the folder and choose **Open in Terminal** (under **Show more options** on some Windows versions).

#### Create the virtual environment and install packages
Check that Python is available:
```powershell
py --version
```

Run these commands one at a time:
```powershell
py -m venv .venv
```
```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
```
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### macOS

#### Install Python
Open **Terminal** (**Finder > Applications > Utilities > Terminal**) and check your Python version:
```bash
python3 --version
```
You need version 3.10 or later. If it is missing or older, install Python from [python.org/downloads](https://www.python.org/downloads/), then close and reopen Terminal.

#### Open Terminal in the project folder
Type `cd ` (including the space), drag the extracted `ask-daemon` folder from Finder into Terminal, and press **Return**.

#### Create the virtual environment and install packages
Run these commands one at a time:
```bash
python3 -m venv .venv
```
```bash
./.venv/bin/python -m pip install --upgrade pip
```
```bash
./.venv/bin/python -m pip install -r requirements.txt
```

### Linux

#### Install Python
Open your terminal and check whether Python 3.10+ is installed:
```bash
python3 --version
```
On Ubuntu or Debian, install Python, `venv`, `pip`, and `curl` with:
```bash
sudo apt update && sudo apt install -y python3 python3-venv python3-pip curl
```
*(On other distributions, install Python 3, `venv`, `pip`, and `curl` via your package manager.)*

#### Open a terminal in the project folder
Open the extracted `ask-daemon` folder in your file manager, right-click an empty area, and choose **Open in Terminal** (or `cd /path/to/ask-daemon`).

#### Create the virtual environment and install packages
Run these commands one at a time:
```bash
python3 -m venv .venv
```
```bash
./.venv/bin/python -m pip install --upgrade pip
```
```bash
./.venv/bin/python -m pip install -r requirements.txt
```

---

## 3. Add your Gemini API key (all platforms)

Visit [Google AI Studio](https://aistudio.google.com/apikey) to create an API key. Keep it private and never commit it to GitHub.

Create a file named `.env` directly inside the `ask-daemon` folder containing this single line (no quotes or extra spaces):

```text
GEMINI_API_KEY=paste_your_key_here
```

- **Windows:** Run `notepad .env` in PowerShell, paste the line, and save (choose **All files** so Windows does not save it as `.env.txt`).
- **macOS:** Run `touch .env && open -e .env`, paste the line, ensure **Format > Make Plain Text** is selected if using TextEdit, and save.
- **Linux:** Run `nano .env`, paste the line, press **Ctrl+O** then **Enter** to save, and **Ctrl+X** to exit.

---

## 4. Set up the `ask` and `ask-reset` terminal commands (all platforms)

Add two small shell functions so typing `ask "your question"` from **any** folder sends your current directory (`cwd`), automatically wakes `ask-daemon` silently in the background if it isn't running yet, and streams the answer straight to your terminal.

### Windows (PowerShell)

1. Open your PowerShell profile:
   ```powershell
   notepad $PROFILE
   ```
   *(If Notepad asks to create the file, choose **Yes**.)*
2. Add the following functions, replacing `C:\Path\To\ask-daemon` with the actual folder path where you extracted `ask-daemon`:
   ```powershell
   function ask {
       $text = $args -join " "
       $cwd = (Get-Location).Path
       $url = "http://127.0.0.1:8000/ask"
       $projectDir = "C:\Path\To\ask-daemon"
       $uvicornExe = Join-Path $projectDir ".venv\Scripts\uvicorn.exe"

       # Stream immediately if the background daemon is already running
       curl.exe -sN -f -G $url --data-urlencode "prompt=$text" --data-urlencode "cwd=$cwd"

       # Otherwise, start the daemon silently in the background and retry
       if ($LASTEXITCODE -ne 0) {
           Start-Process -FilePath $uvicornExe `
               -ArgumentList "local_server:app --host 127.0.0.1 --port 8000" `
               -WorkingDirectory $projectDir `
               -WindowStyle Hidden

           for ($i = 0; $i -lt 10; $i++) {
               Start-Sleep -Milliseconds 500
               curl.exe -sN -f -G $url --data-urlencode "prompt=$text" --data-urlencode "cwd=$cwd"
               if ($LASTEXITCODE -eq 0) { return }
           }
           Write-Host "Could not reach ask-daemon."
       }
   }

   function ask-reset {
       curl.exe -s -X POST "http://127.0.0.1:8000/reset" | Out-Null
       Write-Host "ask-daemon memory cleared."
   }
   ```
3. Save the file and open a new PowerShell window (or run `. $PROFILE`).

### macOS (`zsh`) and Linux (`bash` / `zsh`)

1. Open your shell configuration file (`~/.zshrc` on macOS, or `~/.bashrc` / `~/.zshrc` on Linux):
   ```bash
   nano ~/.bashrc
   ```
   *(Use `nano ~/.zshrc` on macOS or if your Linux shell uses `zsh`.)*
2. Add the following functions, replacing `/path/to/ask-daemon` with the actual folder path where you extracted `ask-daemon`:
   ```bash
   ask() {
       local text="$*"
       local cwd="$PWD"
       local url="http://127.0.0.1:8000/ask"
       local project_dir="/path/to/ask-daemon"
       local uvicorn_bin="$project_dir/.venv/bin/uvicorn"

       # Stream immediately if the background daemon is already running
       curl -sN -f -G "$url" --data-urlencode "prompt=$text" --data-urlencode "cwd=$cwd"

       # Otherwise, detach and start the daemon silently in the background and retry
       if [ $? -ne 0 ]; then
           (
               cd "$project_dir" || exit 1
               setsid "$uvicorn_bin" local_server:app --host 127.0.0.1 --port 8000 >"$project_dir/daemon.log" 2>&1 < /dev/null &
           )

           for _ in $(seq 1 10); do
               sleep 0.5
               curl -sN -f -G "$url" --data-urlencode "prompt=$text" --data-urlencode "cwd=$cwd"
               if [ $? -eq 0 ]; then
                   return 0
               fi
           done
           echo "Could not reach ask-daemon. Check $project_dir/daemon.log"
       fi
   }

   ask-reset() {
       curl -s -X POST "http://127.0.0.1:8000/reset" >/dev/null
       echo "ask-daemon memory cleared."
   }
   ```
3. Save and reload your shell configuration:
   ```bash
   source ~/.bashrc
   ```
   *(Or `source ~/.zshrc` if using `zsh`.)*

---

## 5. Usage

Open any terminal window and run `ask` from anywhere:

- **Chat & follow-up memory:**
  ```bash
  ask "hey there"
  ask "what did I just say?"
  ```
- **Work with files in your current folder (`cd` into any folder first):**
  ```bash
  cd /path/to/your/folder
  ask "what files are in this folder?"
  ask "analyze notes.txt and summarize the key points"
  ask "review resume.pdf and suggest improvements"
  ```
  `ask-daemon` automatically detects your host OS (Windows, macOS, or Linux), resolves relative filenames against the folder you are currently in, lists directories when asked, and reads plain-text files as well as PDFs, images, and audio files via Gemini.
- **Live web search:**
  ```bash
  ask "search for today's top tech headlines"
  ```
- **Save and read notes:**
  ```bash
  ask "save a note: review project roadmap before Friday"
  ask "read my saved notes"
  ```
- **Clear conversation history (keeps your saved notes):**
  ```bash
  ask-reset
  ```

Responses in the terminal include lightweight ANSI formatting for headings, lists, bold text, links, and fenced code blocks. To receive unformatted text instead from the API, add `&plain=true` to `/ask` (for example, `http://127.0.0.1:8000/ask?prompt=hello&plain=true`).

> **Optional browser UI:** While the daemon is running in the background, you can also open `http://127.0.0.1:8000/docs` in your browser to test `/ask` and `/reset` visually.

---

## Where your information is stored & privacy notes

- **Conversation history** is saved locally in `history.json` inside the `ask-daemon` folder.
- **Saved notes** are stored locally in `my_notes.txt` inside the `ask-daemon` folder.
- **Daemon log (macOS/Linux):** Background startup output and errors are written to `daemon.log` inside the `ask-daemon` folder.
- **External services:** Questions and any file contents you ask the assistant to inspect are sent to Google's Gemini API to generate responses, and web searches are sent to DuckDuckGo. Avoid passing sensitive credentials, financial records, or confidential files.

---

## Stopping or restarting the background daemon

The daemon stays idle in memory between prompts using minimal resources. If you update `agent.py` or `local_server.py` (or want to stop it completely), run:

- **Windows (PowerShell):**
  ```powershell
  Stop-Process -Name uvicorn -Force
  ```
- **macOS / Linux:**
  ```bash
  pkill -f "uvicorn local_server:app"
  ```

The next time you run `ask`, it will automatically start back up with your latest changes.

---

## Troubleshooting

- **`Could not reach ask-daemon.`:** Verify that `$projectDir` / `project_dir` in your shell profile matches the exact folder path, `.venv` is installed in the project folder, `.env` exists in the project root with a valid `GEMINI_API_KEY`, and port `8000` is not occupied by another app. On macOS/Linux, inspect `daemon.log` in the project folder for startup errors.
- **`No module named ...`:** Re-run the package installation commands from Step 2 inside the `ask-daemon` folder, then restart the background daemon.
- **Gemini is temporarily overloaded (`503`):** `ask-daemon` automatically falls back to its secondary model when the primary model is busy. If both are busy, wait a minute and retry.