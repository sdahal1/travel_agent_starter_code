# Build a travel planner with the OpenAI Agents SDK

Start with a travel form that gives everyone the same café reply. Build a planner that sends a trip to Restaurants and Events, takes back control after each lookup, and shows the traveler two stops in date order. Then add Activities yourself.

**Start with the [eight-lesson guide](docs/FOLLOW_ALONG.md).** All your edits go in [workshop.py](workshop.py). The form, tools, fictional examples and offline tests are ready to use.

## Get the starter

You need basic Python, Python 3.11 or newer, Git, a browser and a terminal. Sign in to GitHub with access to the repository. If you already cloned the starter, open its folder and skip to setup. Lines beginning with `#` explain the commands.

```sh
# Download the starter branch into a new folder.
git clone --branch codex/planner-starter https://github.com/sdahal1/travel_agent_starter_code.git travel-planner
# Run the remaining commands inside the project.
cd travel-planner
```

## Set up Python

On macOS or Linux, run these commands in the project folder.

```sh
# Create a separate home for this project's Python packages.
python3 -m venv .venv
# Use that environment in this terminal.
source .venv/bin/activate
```

On Windows, use PowerShell.

```powershell
# Create the environment using Python 3.11 or your installed newer version.
py -3.11 -m venv .venv
# Activate it in this PowerShell window.
.\.venv\Scripts\Activate.ps1
```

On either system, install the packages and start the demo.

```sh
# Install the versions tested together, then check for conflicts.
python -m pip install -r requirements.txt -c requirements.lock
python -m pip check
# Start the fixed café example. This works before you edit workshop.py.
python web.py
```

Open [the form](http://127.0.0.1:8000/). Confirm York and submit. Now try London and a different question. Why does the café answer stay the same? Press Ctrl+C in the terminal to stop the server. Follow [Lessons 1–6](docs/FOLLOW_ALONG.md) to connect the form to the team.

## Check your work

```sh
# After Lesson 6, start the planner with the offline practice model.
python web.py --practice
```

Choose London, United Kingdom, for 7–9 May 2027. Confirm the place. Ask for a comedy show, lunch and a free museum. Look at the handoffs and the stops on the page.

| Checkpoint | What you should see | Total |
| --- | --- | --- |
| Lesson 6 | Planner → Restaurants → Planner → Events → Planner. River Comedy and Canal Café appear in date order. | £40 |
| Lesson 7 | The Activities agent passes its own test. The planner still shows two stops until you connect it. | £40 |
| Lesson 8 | Six handoffs. Print Museum appears before River Comedy and Canal Café. Each stop has a source and something to confirm. | £40 |

Restart the server after editing Python. In practice mode the SDK runs the handoffs and tools. A local model follows a fixed sequence so everyone can reproduce the results. The London and York listings are fictional.

```sh
# Stop the server with Ctrl+C first. After Lesson 8, all 12 tests should pass.
python -m pytest -q
```

## Compare with the solution

[Read the completed workshop on GitHub](https://github.com/sdahal1/travel_agent_starter_code/blob/codex/planner-solution/workshop.py) without changing your files. To run the solution locally, stop the server and save your work first.

```sh
# Check your branch and files. If you edited workshop.py, save that file in a commit.
git status
git add workshop.py
git commit -m "Save my planner lab"
```

If your working tree is already clean, skip the commit. From the starter branch, use this command.

```sh
# Switch to the finished project with all three specialists.
git switch codex/planner-solution
```

Run the tests and start practice mode again. When you finish comparing, stop the server.

```sh
# Switch back to the branch you were working on.
git switch -
```

## Optional live model

After Lesson 6 or 8 you can try the same tools with an OpenAI model. This uses paid API requests, sends the sample trip to OpenAI and can produce a different route or fail a check. Use fictional details. The lookup data remains local and fictional.

Copy `.env.example` to `.env` in this folder. Set `OPENAI_API_KEY` and choose an `OPENAI_MODEL` your project can use. Keep this file private. Never put a key in the browser, a screenshot, a Git commit or a chat.

```sh
# Start the live planner only if you want to use your API credit.
python web.py --live
```

If a live run fails, stop it and retry with `--practice` to check the team before you troubleshoot model access.
