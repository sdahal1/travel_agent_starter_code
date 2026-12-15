# Fieldwork travel assistant lab

**By the end, you can explain a tool call and show exactly what the agent receives on a follow-up.** A traveler visiting York has two questions. Does a museum tour fit the trip dates? Will the museum be open on a holiday? Python can calculate the first answer. The second needs evidence that covers the actual day.

**Practice starter.** The eight functions in `workshop.py` are yours to implement.
After setup, run `python sdk_lab.py` to see a working tool call. Then begin
lesson 1 in `docs/FOLLOW_ALONG.md`. Its checkpoint raises `NotImplementedError` until you
implement `make_researcher`. The live browser and Bedrock examples use the workshop
functions you build in the lessons.

## Connect your own project in lesson 1

1. **Get the practice files.** If you’re enrolled in Fieldwork, download its starter ZIP and extract it. This works without a GitHub account. Continue to step 2 with the extracted folder. If you have access to the private GitHub repository and prefer Git, clone the starter branch instead and open `travel-practice`.

   ```sh
   git clone --branch codex/starter https://github.com/sdahal1/travel_agent_starter_code.git travel-practice
   ```

2. **Open that folder as a local project in Codex.** Look for `workshop.py`, `web.py` and `.env.example` together in the file list. The prompt below belongs in a Codex chat opened **in this folder**. Install **OpenAI Developers** from the Codex plugin directory and connect **OpenAI Platform** if prompted.
3. **Prepare a private file.** If this folder has no `.env` yet, duplicate [.env.example](.env.example) and name the copy `.env`. Keep any existing `.env`. Before secure setup, the two OpenAI lines in a fresh copy look like this:

   ```dotenv
   OPENAI_API_KEY=
   OPENAI_MODEL=gpt-5.4-mini
   ```

   `OPENAI_API_KEY` identifies your API project. `OPENAI_MODEL` selects the model that runs your researcher. Live requests use that project's billing or credits. The model above supports the Responses API and hosted web search used later in the workshop. If an older download has `gpt-5-mini`, change only the `OPENAI_MODEL` line in your existing `.env`. [Model capabilities](https://developers.openai.com/api/docs/models/gpt-5.4-mini)

4. **Paste this prompt into local Codex.** The official key skill can set up your project without putting the key into a chat message or a terminal command.

```text
$openai-developers:openai-platform-api-key Help me configure this travel lab. Check for an existing OPENAI_API_KEY without displaying it. Ask whether I want to reuse it or create a project key, and confirm the destination before saving a key to the ignored .env beside workshop.py. Preserve my existing settings.

Help me choose an OPENAI_MODEL my project can use with the Responses API and hosted web search. The starter suggests gpt-5.4-mini. Confirm my choice before updating that line. Report only whether the key and model are set. Stop before sending a model request.
```

For a new key, choose your organization and project in the secure OpenAI Platform picker. Confirm the offered destination only if it is this starter’s `.env` and the variable is `OPENAI_API_KEY`. For an existing key, choose reuse. When Codex reports that both settings are present, continue to Python setup. The first live reply after lesson 2 checks model access. Keep the key value out of Fieldwork, Codex messages, browser code, and Git.

Without Codex, create or manage a key in your OpenAI Platform project and enter it directly in your private `.env`. You can also proceed with every offline lesson checkpoint while arranging API access. [OpenAI API keys](https://platform.openai.com/api-keys)

Start with [Python setup](#set-up-your-computer) and [watch a tool run offline](#watch-the-sdk-call-a-python-tool). [First live turn after lesson 2](#send-your-first-live-turn-after-lesson-2) · [Optional Bedrock extension](#run-with-amazon-bedrock).

## Set up your computer

You'll need Python 3.11 or newer, a terminal, a text editor, a browser, and internet access for the initial package installation. Python 3.11 is a tested choice for the pinned packages. [Download Python](https://www.python.org/downloads/).

1. If you downloaded a ZIP, extract it first. Open the folder containing **this README**, `web.py`, and `requirements.txt` in your editor. In VS Code, choose **Terminal → New Terminal**. Run `ls` to check that those files appear. Run all commands below from this folder.
2. Create a **virtual environment** called `.venv`. It gives this project its own Python packages. Use the block for your operating system.

**macOS or Linux**

```sh
python3 --version
python3 -m venv .venv
source .venv/bin/activate
```

If the version check shows a Python older than 3.11, install Python 3.11 and use `python3.11` in the first two commands.

**Windows PowerShell**

```powershell
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If you installed another supported version, use that version in place of `-3.11`. If PowerShell blocks activation, use `.\.venv\Scripts\python.exe` in place of `python` in the commands below.

**Install and check the packages** on either system. The two requirements files keep the class on the same package versions.

```sh
python -m pip install -r requirements.txt -c requirements.lock
python -m pip check
```

Expect `No broken requirements found.` When you open a new terminal, return to the lab folder and repeat the activation command for your system.

### Check your local settings

After installing the packages, run this in the starter folder with the lab’s Python environment active. It prints the status of each setting and makes no API request.

```sh
python -c "import os; from dotenv import load_dotenv; load_dotenv('.env'); print({k: 'set' if os.getenv(k, '').strip() else 'missing' for k in ('OPENAI_API_KEY', 'OPENAI_MODEL')})"
```

For the live track, expect both setting names to show `set`. If either is missing, return to [the Codex setup prompt](#connect-your-own-project-in-lesson-1). For the offline track, continue to the fixture and workshop checkpoints.

## Check the browser connection (optional)

```sh
python web.py
```

1. Leave that terminal running and open [the travel form](http://127.0.0.1:8000).
2. Keep the prefilled York trip and dates. Check **I confirm this is the place I mean**, then select **Research my trip**.
3. Look for **Example data — not live results** and the fictional museum café answer. Change the question and submit again. The same reply is expected because this mode uses a *fixture*, a fixed example that lets you test the form without a model.

Press **Ctrl+C** in the terminal to stop the server before the SDK exercise. To see the example as a structured report in the terminal, run `python main.py`. It prints a JSON travel report followed by `{"evaluation_findings": []}`.

## Where does Agent come from?

Open `workshop.py` and look above the first function. The install command in the setup section installs the package named `openai-agents`. Its Python module is named `agents`. When Python loads this file, this line gives the whole file four names from that module:

```python
from agents import Agent, Runner, RunConfig, WebSearchTool
```

`Agent` is a class supplied by the SDK. Calling `Agent(...)` creates one configured researcher. Later lessons use `Runner` to start a run, `RunConfig` to supply settings for that run, and `WebSearchTool` to give the researcher access to hosted web search. Leave the import line in place when replacing a function.

**Follow one value through lesson 1.** Open `tests/test_workshop.py` and find these two lines inside `test_step_01_agent_definition`:

```python
    agent = workshop.make_researcher("offline-model")
    assert isinstance(agent, Agent) and agent.model == "offline-model"
```

The test is the **caller** here. Python gives the parameter named `model` the value `"offline-model"` for this call. Inside the worked function, the right-hand `model` in `model=model` reads that value. The left-hand `model` names the setting on the SDK constructor. The function returns the researcher, and the test stores it in its own lowercase variable `agent`. The assertion checks both the kind of object and the model setting it retained.

**Find the real caller.** Open `travel_lab/providers/openai_web.py` and find `agent = make_researcher(os.environ["OPENAI_MODEL"])`. This file imports your function from `workshop` and passes the model name from the live configuration. Later in the same file, `run_turn(agent, messages)` receives that configured researcher and the traveler’s messages.

Before filling in any functions, try this with the lab’s Python environment active:

```sh
python -c "import workshop; print(workshop.Agent.__name__)"
```

It prints `Agent`. This checks that Python can load the SDK import even with all eight workshop bodies unfinished. The step 01 checkpoint then tests what **your function returns**.

For help understanding lesson 1, paste this separate prompt into Codex:

> Use $agents with the Python Agents SDK. Read make_researcher and its step_01 test. Explain what constructing an Agent does and which operation later contacts the model. Give me a hint and let me write the function.

## Send your first live turn after lesson 2

After completing **lessons 1 and 2**, you can send one fictional question through your own `make_researcher` and `run_turn`. From the starter folder, start Python with your project settings:

```sh
python -m dotenv -f .env run --no-override -- python
```

At the `>>>` Python prompt, enter these lines. The `asyncio.run` line sends one billable request. The last line displays the reply.

```python
import asyncio
import os
from workshop import make_researcher
from workshop import run_turn

model = os.environ["OPENAI_MODEL"]
agent = make_researcher(model)
question = "Ask me for my trip dates."
turn = run_turn(agent, question)
result = asyncio.run(turn)
print(result.final_output)
```

Expect a generated question about your trip dates. Exact wording varies. Enter `exit()` to return to your terminal. A passing offline test checks your Python function. A live reply also establishes that your key and model worked for this request. At this stage your researcher has no search tool. After lesson 7, send a dated venue question in the live browser and inspect the supporting link.

If the command reports `NotImplementedError`, finish the first two checkpoints. For an authentication error, ask the key skill to check the project and local configuration. For a quota or model-access error, check billing and model access for that project. You can still complete the offline checkpoints.

## Watch the SDK call a Python tool

A traveler will be in York from **May 10 through May 12, 2027**. A fictional museum offers a tour on May 12. Predict whether the tour fits, including what should happen on the last day of the trip.

```sh
python sdk_lab.py
```

Read the run from top to bottom. The model is scripted so everyone sees the same exchange. The **runner** is the real OpenAI Agents SDK component that passes messages between the model and tools.

1. The scripted model requests the date-checking tool and supplies the tour date, trip start, and trip end. Find May 12 among the arguments.
2. The runner calls the registered Python function on your computer. Its result says the tour fits. In [tools.py](travel_lab/tools.py), the comparison includes both ends of the trip.
3. The runner gives the result back to the scripted model. Its second step produces the answer you see. One traveler question took two model steps.

Compare the last four lines of your run with this output.

```text
Tool request: check_tour_date {"event_date": "2027-05-12", "start": "2027-05-10", "end": "2027-05-12"}
Tool returned: True
Scripted model steps: 2
Final answer: The tour on 2027-05-12 fits inside your trip.
```

This establishes that the date fits the trip. Confirming that a museum actually offers a tour that day would require a dated source.

**Change one input.** Move the tour one day later. Predict which argument, tool result, and final answer will change, then check them.

```sh
python sdk_lab.py --tour-date 2027-05-13
```

Look for `Tool returned: False` on May 13. Open [sdk_lab.py](sdk_lab.py) and locate `@function_tool`, which exposes a Python function to the model. Then find the agent's `tools` list. The list shows which tools are available. The call and returned value in your terminal show which tool actually ran. The [scripted model](travel_lab/scripted_travel_model.py) supplies the example requests and uses the tool result to select its final sentence.

## What does the next question receive?

Imagine the traveler now asks **“What about the next day?”** What date would you use if that sentence were the only message you received?

```sh
python sdk_lab.py --history
```

Compare the input lists printed for the same follow-up. With the question alone, the scripted model asks which trip and tour date you mean. With the history, it can request a check for May 13. Find the message with the trip dates, the earlier question, and the exact assistant reply. In the final example, the earlier reply expressed uncertainty. Which words carry over? What date does the traveler still need to supply?

This is how the interactive Bedrock chat remembers a conversation: the application sends earlier messages again. The browser sends a fresh profile and question each time. You can observe the difference here without setting up either live provider.

## Practice the eight lessons

Open [FOLLOW_ALONG.md](docs/FOLLOW_ALONG.md) for the lesson tasks, worked answers, and checkpoint commands. Start with `make_researcher()`. Predict what an agent definition supplies before running its checkpoint. In the practice starter, complete each function as you reach it.

```sh
python -m pytest -q tests/test_workshop.py -k step_01
```

Once step 1 is complete, expect one passing test. After lesson 8, run all eight checkpoints and then the full suite. The full suite includes the SDK tool exercise and simulated provider responses. [Visual walkthrough of the browser and lessons](docs/diagrams/walkthrough.html).

```sh
python -m pytest -q tests/test_workshop.py
python -m pytest -q
```

**Try a new museum on your own.** Use a regular timetable and a dated holiday notice to decide what a traveler can rely on. Then take the holiday notice away. Can you identify which claim the remaining citation supports and what the agent should carry into the next question? The challenge includes four criteria and a separate answer key. [Holiday evidence challenge](docs/holiday-challenge.md).

## Compare your work with a running solution

The course offers a **starter ZIP** with the eight exercises and a **completed ZIP** with working functions. Extract the completed ZIP into a second folder named `travel-solution`. Open both copies of `workshop.py` side by side to inspect one function. To run the solution, stop your practice server with Ctrl+C, open a terminal in `travel-solution`, activate the lab environment, and run `python -m pytest -q tests/test_workshop.py`. Expect eight passing tests. This comparison needs no Git account.

### Put both versions on local Git branches

A branch gives a version of your files a name. If you have Git 2.28 or newer, you can build both branches **on your computer** from those same downloads. First extract the starter ZIP again into a **new, untouched** folder named `travel-practice` next to `travel-solution`. Keep any folder containing your earlier work separate. Open a terminal in this new `travel-practice` and run `git status`. Continue only if Git says this is **not a git repository**. If you want to continue using a clone that already has both local branches, skip the setup and use the comparison command below.

1. Create a branch containing the eight unfinished functions. Git tracks only `workshop.py` for this comparison. The app, tests and guides stay available in the folder.

   ```sh
   git init -b codex/starter
   git add -- workshop.py
   git commit -m "Save the untouched workshop starter"
   ```

2. Create the solution branch and copy in the completed function definitions. Run this only in your new untouched practice copy, after the first commit succeeds. Keep both extracted folders from the same pair of downloads.

   ```sh
   git switch -c codex/solution
   python -c "from shutil import copyfile; copyfile('../travel-solution/workshop.py', 'workshop.py')"
   git add -- workshop.py
   git commit -m "Save the completed workshop solution"
   git switch -c my-lab codex/starter
   ```

3. You are now on `my-lab` with the eight exercises. Edit one function here. To inspect the working file while keeping your edits open, run `git show codex/solution:workshop.py`. Press `q` if Git opens a pager.

To try the entire completed workshop temporarily, first save your work on `my-lab`. Run these commands one at a time. After the solution’s eight tests pass, switch back and check that your own edits are visible.

```sh
git add -- workshop.py
git commit -m "Save my workshop checkpoint"
git switch codex/solution
python -m pytest -q tests/test_workshop.py
git switch my-lab
```

If Git asks for a name or email on your first commit, configure Git’s author identity for this local project or use the side-by-side ZIP comparison. The key in your ignored `.env` belongs to your local project and stays out of these commits.

## How the app works, file by file

Run commands from the folder containing `README.md`. Begin in `workshop.py` for lesson 1. The supplied interface, provider connections, and tests have their own folders so you can follow a request one file at a time.

```text
├── .agents/skills/             Codex companions for SDK guidance and secure key setup
├── workshop.py                 The eight functions you build
├── web.py                      Start the local travel form
├── sdk_lab.py                  Try a tool call and a follow-up offline
├── main.py                     Run a terminal report or a Bedrock chat
├── .env.example                Copy to .env for a live provider
├── requirements.txt            Packages to install
├── requirements.lock           Exact versions used in the lab
├── ui/                         HTML form, JavaScript, and styles
├── travel_lab/
│   ├── profile_model.py        Validate trip details and reports
│   ├── tools.py                Read citations and check dates
│   ├── travel_agent.py         Configure the report agent
│   ├── evaluator.py            Check the finished report
│   ├── scripted_travel_model.py  Supply offline replies for sdk_lab.py
│   └── providers/              OpenAI browser and Bedrock chat adapters
├── examples/                   Fictional report and sample trip profile
├── tests/                      Lesson checkpoints and app tests
└── docs/                       Follow-along guide, diagrams, and challenges
```

The **OpenAI Agents SDK** is the `openai-agents` Python package you installed. In [workshop.py](workshop.py), the line `from agents import Agent, Runner, RunConfig, WebSearchTool` imports the pieces that define the researcher, run it, and give it access to search. Follow one live browser question through the files below.

| Step | File | What to look for |
| --- | --- | --- |
| 1. Send the trip | [ui/index.html](ui/index.html), [ui/app.js](ui/app.js), [ui/style.css](ui/style.css) | The form collects the question and trip. JavaScript sends them together to `POST /api/plan` and renders the answer and links. CSS controls the layout. |
| 2. Validate the inputs | [web.py](web.py), [profile_model.py](travel_lab/profile_model.py) | The server checks the question, confirmed location and dates. Pydantic turns valid fields into a `TravelerProfile`. In example mode, `fixture_answer()` supplies the fixed café reply here. |
| 3. Configure one agent | [openai_web.py](travel_lab/providers/openai_web.py), [workshop.py](workshop.py) | `live_answer()` calls `make_researcher()` to create an SDK `Agent` with a name, instructions and model. The workshop uses `agent.clone(...)` to add search and instructions about food preparation, dates and holiday closures. |
| 4. Run the agent | [workshop.py](workshop.py) | `profile_message()` turns the profile into a user message. The adapter adds the question as a second message. `run_turn()` awaits `Runner.run(..., max_turns=1)` and receives a result with the answer and the provider's response items. |
| 5. Display the evidence | [tools.py](travel_lab/tools.py), [workshop.py](workshop.py) | `citation_sources()` extracts usable HTTP(S) links from the provider's citation annotations and removes duplicates. `format_answer()` displays the model text with those sources. If text or citations are missing, it returns the uncertainty message. |

![A trip profile and question pass through the agent, hosted search, and citation check before the browser displays the reply.](docs/diagrams/live-research.png)

**What tool can the model call?** `enable_search()` attaches the SDK's `WebSearchTool()`. For the museum question, the model can request a search, the provider runs it, and the model can use the results in the same turn. Registering search gives the model that option on each request. On Bedrock, [bedrock_travel.py](travel_lab/providers/bedrock_travel.py) uses `OpenAIResponsesModel` with an AWS-signed client and allows up to two hosted tool calls against AWS's search index and cached pages. Hosted web search is the only model-callable tool on the live routes. In the offline tour exercise the SDK calls a local function that uses the date helper in [tools.py](travel_lab/tools.py). [SDK tool guide](https://openai.github.io/openai-agents-python/tools/).

**How does the report CLI differ?** [main.py](main.py) reads [fixture.json](examples/fixture.json) in example mode. With `--live`, it reads the traveler JSON, calls `build_agent()` in [travel_agent.py](travel_lab/travel_agent.py), and runs `Runner.run_sync(..., max_turns=8)`. This agent also has web search. Its `output_type=TravelReport` asks the SDK to return recommendations in the schema from [profile_model.py](travel_lab/profile_model.py). [evaluator.py](travel_lab/evaluator.py) flags missing source URLs and unreported uncertainty about preparation. Those checks inspect the report fields. Checking the linked page is how you confirm a claim.

### What does the app remember?

| Mode | What the next question can use |
| --- | --- |
| Browser | Each submission sends the current form values and question. A new submission starts a fresh run. If you want the model to consider an earlier detail, include it in the form. |
| Bedrock interactive chat | `run_conversation()` starts a Python list called `history` with the optional traveler profile. Each turn appends your question, sends the list to the runner, then calls `remember_answer()` to append the exact reply you saw, including its sources or uncertainty message. The next question gets this history. Exiting the process clears it. |
| One-time terminal commands | Bedrock `--ask` and the OpenAI report command exit after one answer. Each invocation starts over. |

The application manages the interactive history in process memory. It saves no chat database and uses no SDK `Session`. Browser research and Bedrock requests set `store=False`. The SDK runs in all three live paths disable tracing, which controls recording the run for debugging. [SDK sessions](https://openai.github.io/openai-agents-python/sessions/).

## Configure a live provider

Use the OpenAI browser for individual research questions, the OpenAI report command for a structured report, or Bedrock for terminal chat. The live browser uses lessons 1–7. Interactive Bedrock uses all eight. Complete those functions before running the corresponding route in the practice starter. Each sends your input to the selected provider and can incur model and search charges. Use the sample trip for your first run.

Create your local configuration file **once**, next to `web.py`. If you already have a `.env`, edit that file. The following command copies the supplied [.env.example](.env.example) template.

| macOS or Linux | Windows PowerShell |
| --- | --- |
| `cp .env.example .env` | `Copy-Item .env.example .env` |

Open **`.env`** in your editor, fill in the section for your provider, and save. Git ignores this file. Keep real keys there and out of the example file. Both live entry points read `.env` at startup. An existing environment variable in the terminal takes precedence. Restart the command after editing the file.

## Run with OpenAI

1. Confirm that you have completed [OpenAI setup in lesson 1](#connect-your-own-project-in-lesson-1) and the [first live turn after lesson 2](#send-your-first-live-turn-after-lesson-2). After your first seven workshop functions pass their checks, use the browser to test hosted web search.

2. Stop the example server with **Ctrl+C** if it is running. Start the live browser app.

   ```sh
   python web.py --live
   ```

3. Open or refresh [the travel form](http://127.0.0.1:8000). Look for **Live OpenAI research**. Confirm York and ask “What hours does York Castle Museum publish for my visit dates? Cite its visitor page.” A successful run displays an answer with sources, or a message that the app couldn't verify an answer from a cited source. Open a citation to check whether it covers the actual visit dates.

**For a structured report in the terminal**, run the separate OpenAI example. It takes a traveler profile as input, produces a JSON report, and prints any findings from the local report checks. To customize the trip, save a copy of `examples/profile.example.json` as `profile.json`, edit the fields, and pass that filename after `--profile`.

```sh
python main.py --live --profile examples/profile.example.json
```

## Run with Amazon Bedrock

Bedrock runs the travel researcher as a **terminal chat**. You use AWS credentials for this route and can leave `OPENAI_API_KEY` blank. The app sends signed requests to the Bedrock Mantle Responses API in **US East (Ohio), `us-east-2`**.

**1. Get AWS access.** Install AWS CLI v2 and run `aws --version`. Ask your lab administrator for access to the chosen model in Ohio, permission to run inference on the Mantle project (`bedrock-mantle:CreateInference`), and the hosted search permissions `bedrock-websearch:InvokeSearch` and `bedrock-websearch:InvokeFetch`. [Install the AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) · [Mantle inference permissions](https://docs.aws.amazon.com/aws-managed-policy/latest/reference/AmazonBedrockMantleInferenceAccess.html) · [Search permissions](https://docs.aws.amazon.com/bedrock/latest/userguide/security-web-search.html).

**2. Sign in and check your identity.** An AWS *profile* is a name for the account and sign-in settings the CLI and Python can reuse. The examples use `travel-lab`. If you already have a working profile, substitute its name and go straight to the identity check.

- For **AWS console sign-in**, use CLI v2.32.0 or later with permission for local development sign-in. Run `aws login --profile travel-lab` and complete the browser sign-in. Enter `us-east-2` if prompted for the service region. [AWS console sign-in instructions](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sign-in.html).
- If your organization uses **IAM Identity Center (SSO)**, run `aws configure sso --profile travel-lab` once. Use your organization's start URL and SSO region, select the assigned account and role, and enter `us-east-2` for the default client region. Then run `aws sso login --profile travel-lab`. [AWS SSO instructions](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html).

```sh
aws sts get-caller-identity --profile travel-lab
```

Check that the returned account and role match your lab. Your first travel question below exercises the separate Bedrock permissions.

**3. Select the profile and model in `.env`.** In your copy of the template, remove the leading `#` from the `AWS_PROFILE` line and use your profile name. If your environment already provides AWS role credentials, leave that line commented. [Configuration file setup](#configure-a-live-provider).

```dotenv
AWS_PROFILE=travel-lab
BEDROCK_MODEL=openai.gpt-5.6-luna
```

To try Terra, change the second line to `BEDROCK_MODEL=openai.gpt-5.6-terra` and rerun the command. For any other model, check that it supports **in-region Mantle Responses and hosted web search in Ohio**. Copy its `bedrock-mantle` model ID from the AWS model card. [Luna model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-56-luna.html) · [Terra model card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-openai-gpt-56-terra.html) · [Bedrock web search support](https://docs.aws.amazon.com/bedrock/latest/userguide/web-search.html).

**4. Ask one question** from the activated lab terminal. The command prints the answer and exits. Look for a **Sources** list or the message that a cited answer could not be verified.

```sh
python main.py --bedrock --ask "What hours does York Castle Museum in England publish for 26 December 2026? Cite the museum."
```

**5. Try a follow-up** by starting interactive mode with the sample trip. At `You:`, enter “What are York Castle Museum's hours on my first day?” and then “What about the next day?” Type `/quit` to end the chat. You can omit `--profile examples/profile.example.json` and describe the trip in your question. Here `--profile` means the **traveler's JSON file**. The `AWS_PROFILE` setting in `.env` selects your AWS sign-in.

```sh
python main.py --bedrock --profile examples/profile.example.json
```

## Troubleshooting

| What you see | What to try |
| --- | --- |
| Python can't find `web.py` or `requirements.txt` | Open the terminal in the folder containing this README. Run `ls` and look for both files. |
| `No module named agents`, `dotenv`, or `pytest` | Reactivate `.venv` and repeat the install command. Run `python -c "import sys; print(sys.executable)"` to see which interpreter you're using. |
| A workshop checkpoint reports `NotImplementedError` | In the practice starter, implement that lesson in `workshop.py`, save, then rerun its checkpoint. The offline tour runs immediately with `python sdk_lab.py`. |
| Port 8000 is in use or you still see the fictional café | Stop your earlier lab server with Ctrl+C. Run the command for your chosen mode and refresh the page. |
| OpenAI reports a missing setting, authentication error, or unavailable model | Check the filename is exactly `.env` beside `web.py`. Verify the key, project credits and `OPENAI_MODEL`, then restart. Existing terminal variables take precedence. |
| AWS reports a missing profile or expired credentials | Check the profile name against `aws configure list-profiles`, repeat the sign-in for your profile, then rerun the identity check. |
| Bedrock denies access or rejects the model | Check `BEDROCK_MODEL` against the in-region model card and have the lab administrator verify the role's inference and search permissions in Ohio. |
| A live answer has no verified source | Ask about a specific venue, place and date. The browser and Bedrock chat display the uncertainty message whenever the response lacks usable citation evidence or answer text. |
