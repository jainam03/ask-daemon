# ask-daemon

A small personal AI assistant that runs on your computer. Chat with it in a web page, ask it to search the web, save notes, and (if you choose) summarize text files.

> **New to this?** You do not need Git or programming experience. Choose the instructions for your computer below. You will need to install Python once, create a Google Gemini API key, and copy a few commands into a terminal.

## What you need

- **A Windows, macOS, or Linux computer** connected to the internet.
- **Python 3.10 or later.** If it is not already installed, the steps below show where to get it. You do not need to understand or write Python.
- **A Gemini API key** from [Google AI Studio](https://aistudio.google.com/apikey). Google may have usage limits or charges depending on your account and current plan; check Google's terms and usage before using it.
- **A web browser** and your computer's terminal app (PowerShell/Windows Terminal on Windows; Terminal on macOS and Linux). You do not need Git or `curl`.

## 1. Download the project (all platforms)

If you are viewing this project on GitHub, choose **Code** and then **Download ZIP**. Otherwise, download the ZIP file provided with the project. Extract the ZIP and remember where the `ask-daemon` folder is. You do not need to clone the project or install Git.

## 2. Choose your computer

Follow the steps for **one** platform. Run each command in the terminal from inside the extracted `ask-daemon` folder. Commands in gray boxes are meant to be copied and pasted.

### Windows

#### Install Python

If Python is not installed, download and install it from [python.org/downloads](https://www.python.org/downloads/). During installation, select **Add python.exe to PATH** if that option appears. Close and reopen PowerShell/Windows Terminal after installing.

#### Open PowerShell in the project folder

1. Open the extracted `ask-daemon` folder in File Explorer.
2. Right-click an empty area inside the folder and choose **Open in Terminal**. (On some Windows versions, this is under **Show more options**.)
3. Check that the terminal prompt shows the `ask-daemon` folder.

If that option is unavailable, see [Opening the project folder in a terminal](#opening-the-project-folder-in-a-terminal).

#### Check Python and install the app's packages

Check that Python is available:

```powershell
py --version
```

You should see a version number such as `Python 3.13.0`. If PowerShell says it cannot find `py`, install Python as described above, reopen the terminal, and try again.

Run these commands one at a time:

```powershell
py -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
```

```powershell
.\.venv\Scripts\python.exe -m pip install google-genai fastapi uvicorn python-dotenv ddgs
```

### macOS

#### Install Python

Check whether Python is already installed by opening **Terminal** (open Finder, then **Applications > Utilities > Terminal**) and running:

```bash
python3 --version
```

You need version 3.10 or later. If the command is not found or shows an older version, install Python from [python.org/downloads](https://www.python.org/downloads/), then close and reopen Terminal.

#### Open Terminal in the project folder

In Terminal, type `cd ` (including the space), drag the extracted `ask-daemon` folder from Finder into the Terminal window, then press **Return**. This fills in the folder's location for you.

#### Install the app's packages

Run these commands one at a time:

```bash
python3 -m venv .venv
```

```bash
./.venv/bin/python -m pip install --upgrade pip
```

```bash
./.venv/bin/python -m pip install google-genai fastapi uvicorn python-dotenv ddgs
```

### Linux

#### Install Python

Open your terminal and check whether Python is installed:

```bash
python3 --version
```

You need version 3.10 or later, plus the Python virtual-environment and package-install tools. On Ubuntu or Debian, install them with:

```bash
sudo apt update
```

```bash
sudo apt install python3 python3-venv python3-pip
```

Enter your computer password if asked. (The terminal may not show characters while you type it; that is normal.) On other Linux distributions, use the distribution's software manager to install Python 3, its `venv` support, and `pip`. If Python is not available, see [python.org/downloads](https://www.python.org/downloads/).

#### Open a terminal in the project folder

In your file manager, open the extracted `ask-daemon` folder, right-click an empty area, and choose **Open in Terminal** (the wording can vary). If that option is not available, open Terminal and change to the folder as described in [Opening the project folder in a terminal](#opening-the-project-folder-in-a-terminal).

#### Install the app's packages

Run these commands one at a time:

```bash
python3 -m venv .venv
```

```bash
./.venv/bin/python -m pip install --upgrade pip
```

```bash
./.venv/bin/python -m pip install google-genai fastapi uvicorn python-dotenv ddgs
```

The `.venv` folder created above keeps this app's packages separate from other programs on your computer.

## 3. Add your Gemini API key (all platforms)

The app needs a key to connect to Google's Gemini service. Visit [Google AI Studio](https://aistudio.google.com/apikey) and follow Google's steps to create one. Keep the key private: do not post or send it to anyone.

Create a file named `.env` in the `ask-daemon` folder. It must contain this one line, with your own key in place of the example:

```text
GEMINI_API_KEY=paste_your_key_here
```

Do not add quotes around the key. Use the instructions for your platform:

- **Windows:** In the project-folder PowerShell, run `notepad .env`. If asked to create the file, choose **Yes**. Add the line, save, and close Notepad. If a **Save As** window appears, choose **All files** and keep the filename exactly `.env` (not `.env.txt`).
- **macOS:** In Terminal, run `touch .env` and then `open -e .env`. Add the line in TextEdit and save. If TextEdit shows rich-text formatting, choose **Format > Make Plain Text** first.
- **Linux:** In the project-folder terminal, run `nano .env`. Add the line, press **Ctrl+O** and **Return** to save, then **Ctrl+X** to close the editor.

The app sends your questions to Google's Gemini service to generate answers. If you ask it to search the web, it also sends the search query to a web-search provider. If you ask it to read a local file, the file's text is sent to Gemini. Avoid using confidential or sensitive information.

## 4. Start the assistant (all platforms)

Run the command for your platform in the project-folder terminal:

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\python.exe -m uvicorn local_server:app --host 127.0.0.1 --port 8000
```

**macOS:**

```bash
./.venv/bin/python -m uvicorn local_server:app --host 127.0.0.1 --port 8000
```

**Linux:**

```bash
./.venv/bin/python -m uvicorn local_server:app --host 127.0.0.1 --port 8000
```

Keep the terminal window open while you use the assistant. It is running only on your computer, not as a public website.

## 5. Chat in your web browser (all platforms)

With the assistant running, open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) in your browser.

1. Find **GET /ask** and expand it.
2. Choose **Try it out**.
3. Enter your question in the `prompt` box.
4. Choose **Execute**. The response appears below.

You can ask follow-up questions; the assistant remembers recent conversation. To save a note, ask it to save one. To read a text file, provide its full path and ask for a summary. For example:

```text
Summarize C:\Users\YourName\Documents\my-file.txt
```

On macOS or Linux, a file path looks like `/Users/yourname/Documents/my-file.txt` or `/home/yourname/Documents/my-file.txt`. Only ask it to read files you are comfortable sending to Gemini.

### Stop the assistant

When you are finished, return to the terminal running the assistant and press **Ctrl+C**. To use it again later, start it with the platform command in Step 4 and reopen the browser page.

## Where your information is stored

- Conversation history is saved in `history.json` in the project folder. The app keeps recent messages to provide context between questions.
- Notes you ask the assistant to save are stored in `my_notes.txt` in the project folder.
- These files are on your computer. Questions and any files you ask the assistant to read are sent to Gemini so it can respond. Web searches use an external search provider.
- To clear conversation history, open `/docs`, expand **POST /reset**, choose **Try it out**, then **Execute**. This does not delete your saved notes.
- To delete your notes, stop the assistant and delete `my_notes.txt` from the project folder.

## Troubleshooting

- **Python command not found:** On Windows, install Python and make sure **Add python.exe to PATH** was selected, then reopen PowerShell. On macOS/Linux, check `python3 --version` and install Python 3.10 or later if needed.
- **`No module named ...`:** From the project folder, rerun the package-install commands for your platform in Step 2.
- **The assistant reports a missing API key:** Check that `.env` is in the project folder (not inside `.venv`) and contains `GEMINI_API_KEY=your_key` on one line. Replace `your_key` with your actual key, without quotes or extra spaces.
- **The browser cannot open the page:** Confirm that the assistant is still running in the terminal and that the address is exactly `http://127.0.0.1:8000/docs`.
- **Port 8000 is already in use:** Another app may be using that port. Close the other app or ask someone comfortable with Python to help choose a different port.
- **Gemini is temporarily overloaded:** Wait a minute and try again. The app automatically tries its backup model when the first model is busy.

### Opening the project folder in a terminal

- **Windows:** In PowerShell, type `cd ` (including the space), paste the folder's address in quotes, and press **Enter**. Example: `cd "C:\Users\YourName\Downloads\ask-daemon-main"`.
- **macOS:** Type `cd ` in Terminal, drag the project folder from Finder into Terminal, then press **Return**.
- **Linux:** In Terminal, type `cd `, drag the project folder from your file manager into the terminal window if supported, then press **Enter**. Or type the folder's path after `cd `.

In each case, use the actual location where you extracted the project.
