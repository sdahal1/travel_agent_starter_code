# Build the Fieldwork travel assistant

Build one Python project across eight lessons: configure a researcher, send a turn, pass a traveler profile, add search, preserve food/date rules, format cited answers, and retain a reply for a follow-up. Start with the fixture UI and offline tests; live research is a separate optional step.

## Choose the right download

- **`travel-assistant-starter.zip`**: use this to follow the lessons. `workshop.py` contains eight unfinished functions.
- **`travel-assistant.zip`** or the repository's `content/travel-assistant/` directory: completed reference code. Use it to compare or recover, not as proof you completed the exercises.

Extract the starter **once** into a folder such as `fieldwork-travel-lab`. Keep using that folder through lesson 8. Do not unzip a fresh starter over your work between lessons. Use the Fieldwork download for this course; the linked [GitHub starter repository](https://github.com/sdahal1/travel_agent_starter_code) is not required.

You can read the three diagrams alongside the steps below. After extracting the ZIP, open the [visual walkthrough](docs/diagrams/walkthrough.html) in your browser to step through them or play them in sequence.

## What you need

- **Python 3.11 or newer**, with `pip` and the built-in `venv` module. Use the supplied dependency versions together; a newer interpreter is not a guarantee that every dependency supports it.
- A terminal, an editor and a web browser. A coding assistant is optional.
- Internet access to install dependencies initially. The fixture UI and checkpoint tests then work without an API key or AWS project.

You do **not** need Node.js, npm, Finch, or the Fieldwork LMS source to run this lab. `requirements.txt` pins the direct packages; `requirements.lock` records the full environment. Do not upgrade `openai-agents` or `openai` independently while following these lessons.

## 1. Open the correct folder

Open the extracted folder in your editor. Open its terminal, or use `cd` to enter it. The folder you run commands from must contain these files directly:

```text
fieldwork-travel-lab/
├── README.md
├── FOLLOW_ALONG.md       # exact solutions and checks for all eight steps
├── requirements.txt
├── requirements.lock
├── workshop.py          # the only file you change for lessons 1–8
├── web.py               # local browser server
├── openai_web.py        # optional live wiring; leave supplied code intact
├── profile_model.py     # supplied validation
├── tools.py             # supplied evidence helpers
├── ui/                  # supplied browser interface
└── tests/               # supplied offline checks
```

If using this repository rather than a ZIP, run `cd content/travel-assistant` from the repository root. That folder contains completed code. Terminal commands go in the terminal; Python function examples go in `workshop.py`; English Challenge prompts go in the LMS or your coding assistant. Never paste shell commands into a Python file.

## 2. Create your Python environment

A virtual environment keeps this project's packages separate from other Python projects. Choose the commands for your system.

### macOS / Linux

```sh
python3 --version
# Continue only if this is Python 3.11 or newer.
python3 -m venv .venv
source .venv/bin/activate
python --version
python -m pip install -r requirements.txt -c requirements.lock
```

If `python3` is older, install a supported Python first, then use that interpreter (for example `python3.11`) to create `.venv`. Installing packages does not upgrade the interpreter inside an existing environment.

### Windows PowerShell

```powershell
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install -r requirements.txt -c requirements.lock
```

If you installed another supported version, substitute it for `-3.11`. If PowerShell blocks activation, do not change system policy just for the course. Use the environment's interpreter directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -c requirements.lock
.\.venv\Scripts\python.exe web.py
# For each later command, replace python with .\.venv\Scripts\python.exe.
```

### Check the installation

```sh
python -c "import sys; print(sys.executable); assert sys.version_info >= (3, 11), 'Python 3.11+ required'"
python -m pip check
python -c "from agents import Agent, Runner, WebSearchTool; print('SDK imports OK')"
```

The interpreter path should point inside your project's `.venv`. Expect `No broken requirements found.` and `SDK imports OK`. These checks do not call a model. Activate `.venv` again whenever you open a new terminal, or use its Python executable directly.

## 3. Confirm the browser connection

From the lab folder, with the environment active:

```sh
python web.py
```

Open [http://127.0.0.1:8000](http://127.0.0.1:8000), confirm York as the destination and select **Research my trip**. The browser sends your question and profile together. Follow the arrows to see why you can try the form before writing any lesson code.

![The form sends the question and profile to POST /api/plan. The local server validates the trip, returns a fixed fictional café reply, and the browser displays it.](docs/diagrams/browser-request.png)

The fields and submit button live in [ui/index.html](ui/index.html). [ui/style.css](ui/style.css) lays out the form and result beside each other on a wide screen. [ui/app.js](ui/app.js) sends the request and displays the reply. On the server, [web.py](web.py) uses [profile_model.py](profile_model.py) to check the trip. For example, if the end date precedes the start date, the server returns an error for the form to display. A valid trip reaches `fixture_answer()`, which supplies the fictional café text.

**Try it.** Change the question and submit again. Expect the same café answer under **Example data — not live results**. That confirms the local round trip. To check a change to your Python function, use its lesson test below.

Press Ctrl+C to stop the server before running checkpoints in the same terminal. You can also open a second terminal in the same folder and activate the same environment.

## 4. Complete one function per lesson

In the starter, [workshop.py](workshop.py) holds the eight functions you implement. Each checkpoint in [tests/test_workshop.py](tests/test_workshop.py) calls one function and checks an observable result. For example, lesson 4 checks that `enable_search` returns a researcher with a web search tool and leaves the original agent’s tools alone.

![Study a lesson, replace the matching function in workshop.py, and run its checkpoint. The lesson 4 example selects step_04 and expects one passing test.](docs/diagrams/edit-and-test.png)

When you reach lesson 4, run its checkpoint from the project folder.

```sh
python -m pytest -q tests/test_workshop.py -k step_04
```

Start with lesson 1. The [eight-step follow-along guide](FOLLOW_ALONG.md) gives the exact function, commented solution and test command for each lesson.

For **every lesson**:

1. Keep your previous completed functions. Find the named function in `workshop.py`.
2. In Standard, study the worked example. In Challenge, write a plan or attempt the blanks before revealing the solution. LMS drafts are saved in your browser; they do **not** update files on your computer.
3. Transfer the completed Python to `workshop.py`. A full example beginning with `def` or `async def` replaces the **entire matching function**, including its old header, TODO comment and `raise NotImplementedError(...)`. Do not paste a second function inside the old function. Keep the imports and every other function.
4. Save the file. Run that lesson's checkpoint from the lab folder. Expect **one passing test**; other tests are deselected, not passed.
5. Run the cumulative check listed in FOLLOW_ALONG.md to ensure earlier work still passes. Continue only after fixing a failing checkpoint.

Before implementation, `NotImplementedError: Lesson N` is expected for that lesson. Do not remove or weaken the tests to make a checkpoint pass. Compare your function with the commented solution and the assertion that failed.

A coding assistant is optional. Give it a narrow task:

> Read README.md, FOLLOW_ALONG.md and tests/test_workshop.py. Explain the current lesson's function, then help me implement only that function in workshop.py. Preserve completed functions and imports. Run its offline checkpoint and the cumulative checks. Do not make live API calls or edit tests.

## 5. Check the finished project

After lesson 8, from the same lab folder:

```sh
python -m compileall -q workshop.py
python -m pytest -q tests/test_workshop.py
python -m pytest -q
```

Expect all eight workshop checkpoints to pass, then the full offline suite to exit successfully. The broader tests use simulated provider results where needed; they do not establish that a model is available to you or that a real venue's hours are correct.

The optional `python web.py --live` path imports your functions through `openai_web.py`. Lesson 8's `remember_answer` is a reusable history exercise tested offline; the supplied browser submits independent requests and does not retain a multi-turn chat. `main.py` is a separate reference CLI, not the command that assembles your eight browser-lab functions.

## If something goes wrong

| Symptom                                           | Check and fix                                                                                                                                                                       |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Python is missing or too old                      | Install Python 3.11+; create the environment with that interpreter.                                                                                                                 |
| `No module named agents` or `pytest`              | Check `python -c "import sys; print(sys.executable)"`; activate the lab environment and rerun the pinned install command.                                                           |
| `requirements.txt` or a test file cannot be found | Return to the folder containing `web.py`, `workshop.py` and `tests/`.                                                                                                               |
| `IndentationError` / `SyntaxError`                | Keep the function header at the left margin and body indented with four spaces. Remove Markdown fences and shell commands from the file. Run `python -m compileall -q workshop.py`. |
| `NotImplementedError: Lesson N`                   | That function still contains its starter body. Replace only its complete definition with your solution.                                                                             |
| Zero tests selected                               | Copy the exact `step_01`…`step_08` selector; use a leading zero.                                                                                                                    |
| Earlier checkpoints stop passing                  | Check that you did not overwrite the whole file, remove imports or duplicate/nest a function. Use FOLLOW_ALONG.md to restore only the affected function.                            |
| Port 8000 is in use                               | Stop your earlier lab server with Ctrl+C. Do not terminate an unrelated process.                                                                                                    |
| The browser always returns the fictional café     | Expected in fixture mode. Use checkpoint results to assess your code.                                                                                                               |
| Dependency installation fails on a newer Python   | Record the interpreter/version and install error; use a Python version supported by all pinned packages rather than changing individual dependency versions.                        |

## Opt in to OpenAI research

The main lab uses the OpenAI API directly. Complete the workshop checkpoints first. You need an OpenAI API project with an API key and access to a Responses model that supports hosted web search. API calls may incur charges. Use a fictional question for your first run.

Use the plugin’s secure setup or the [OpenAI API key page](https://platform.openai.com/api-keys) to obtain a project key. Set `OPENAI_API_KEY` in the terminal that starts the backend. For example, in bash or zsh you can enter it without echoing it or including it in shell history:

```sh
read -r -s OPENAI_API_KEY
export OPENAI_API_KEY
export OPENAI_MODEL=gpt-5-mini
python web.py --live
```

Press Enter after entering the key. If your project needs a different model, use its model ID with Responses and web search support. The sample `.env.example` lists the variable names. The web server reads shell variables and does not load a `.env` file automatically. Keep keys out of Fieldwork, chat, JavaScript and Git. On PowerShell 7.2+, set the key with `$env:OPENAI_API_KEY = Read-Host -MaskInput` and the model with `$env:OPENAI_MODEL = "gpt-5-mini"`.

At the same browser address, submit a question with a venue and visit dates. The server now passes the validated trip to [openai_web.py](openai_web.py). This file calls the first seven workshop functions to configure the researcher, send the trip and turn its result into a reply.

![The live adapter prepares the researcher and calls run_turn. The evidence helper reads cited URLs. format_answer shows a sourced answer when text and citations are present or an uncertainty message when either is missing.](docs/diagrams/live-research.png)

For a holiday-hours question, [tools.py](tools.py) extracts usable URLs from the provider’s citation annotations. Open the linked visitor page and look for the holiday date itself. A link to regular opening hours can leave that specific question unresolved.

Each browser submission starts a fresh turn. Lesson 8’s `remember_answer` saves a displayed reply to a message list for a follow-up. You can observe that behavior in the offline test. Tracing is off in this lab.

## Optional Amazon Bedrock extension

The separate terminal example in `main.py --bedrock` requires an AWS CLI profile with access to the model and hosted search configured in `bedrock_travel.py`. That reference adapter targets Bedrock Mantle in `us-east-2`; verify model availability and authorization for your AWS project separately. The browser lab does not require Bedrock. [Amazon Bedrock web search](https://docs.aws.amazon.com/bedrock/latest/userguide/web-search.html)
