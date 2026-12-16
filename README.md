# Build a travel planner with the OpenAI Agents SDK

Start with a travel form that gives everyone the same café reply. Build a planner that sends a trip to Restaurants and Events, takes back control after each lookup, and shows the traveler two stops in date order. Then add Activities yourself.

**Start with the [eight-lesson guide](docs/FOLLOW_ALONG.md).** All your edits go in [workshop.py](workshop.py). Every checkpoint works without an API key. Live web research is optional.

| When | Start the server | What to look for |
| --- | --- | --- |
| Before editing | `python web.py` | The same café answer for every valid trip. |
| After Lesson 1 | `python web.py --inspect` | Your planner’s instructions and the submitted trip as JSON. No model runs. |
| After Lesson 6 or 8 | `python web.py --practice` | The SDK runs the team against fictional London and York listings. |
| After Lesson 6 or 8, optional | `python web.py --live` | Specialists research the confirmed destination and dates. This uses API credit. |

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

## Inspect your first planner

After saving `make_planner` in Lesson 1, run the checkpoint and start the server in inspect mode.

```sh
# Test only the planner you just created.
python -m pytest -q tests/test_workshop.py -k step_01
# Keep this terminal running while you use the browser or a second terminal.
python web.py --inspect
```

Refresh [the form](http://127.0.0.1:8000/). Try Paris, France and ask for a museum near the Seine. Change the question and submit again. The trip input changes while your planner’s instructions stay the same. [Send the Paris request with curl](docs/FOLLOW_ALONG.md#send-the-same-trip-from-a-terminal) to see the same reply without using the browser.

Press **Ctrl+C** in the server terminal before changing modes. Restart the server after editing Python, then refresh the form.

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
# Stop the server with Ctrl+C first. After Lesson 8, run the full offline suite.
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

## Optional live web research

After Lesson 6 or 8, try any confirmed destination with upcoming dates. The lab keeps your team's handoffs and replaces the local lookups with live research. Every specialist gets web search. Restaurants and Activities can also use Google Places, Restaurants can query a connected catalog, Events can use Ticketmaster and Activities can check Open-Meteo forecasts.

Follow [the live setup guide](docs/LIVE_MODEL.md) to configure your OpenAI project key, model and any optional services in a private `.env`. Live requests send the trip to OpenAI and may share search details with other services. Use invented traveler information. Keep keys out of Git, the form, curl requests and chat.

```sh
# Start the live planner only if you want to use your API credit.
python web.py --live
```

Refresh the page and look for **Live web research**. Open each source link and compare it with the suggestion. Check uncertain times, prices, accessibility and availability directly with the venue. Missing evidence can leave a gap in the trip. You will see a total only for a complete set of known pound prices or free stops.

Press **Ctrl+C** when you finish. If a live run fails, start `python web.py --practice` and retry the London trip to check the team before troubleshooting model access.
