# Fieldwork travel assistant lab

Download the starter ZIP from Fieldwork and extract it. The [GitHub starter repository](https://github.com/sdahal1/travel_agent_starter_code) is linked for later; use the Fieldwork ZIP for the lab. Open a terminal in the folder containing `web.py`. Use **Python 3.11 or later** and an editor such as Codex. The browser demo and checkpoints need no API key or AWS project.

## Run the UI and fixture backend

Check `python3 --version` first. If it reports an older Python, use the path to the newer interpreter for the first command.

```sh
python3 -m venv .venv
source .venv/bin/activate
python --version
python -m pip install -r requirements.txt
python web.py
```

On Windows PowerShell, use `py -3.11 -m venv .venv` (or select your installed newer version) and `.venv\Scripts\Activate.ps1`.

Open [http://127.0.0.1:8000](http://127.0.0.1:8000), confirm the example destination and submit the form. You should see **Example data — not live results** and a fictional café answer. The form sends JSON to `POST /api/plan`. `web.py` serves both the UI and backend on the same port. The fixture reply is hardcoded, so changing the question does not change the example. Press Ctrl+C to stop the server.

## Work through the functions

- `ui/` holds the browser form, styles and JavaScript.
- `web.py` serves the UI, validates requests and returns the example by default.
- `workshop.py` holds the eight functions you implement. Edit this file one function at a time.
- `openai_web.py` connects the completed functions to the browser for the optional live run.
- `profile_model.py`, `tools.py`, and `tests/` define the trip data, evidence helpers and offline checks.

Install the [OpenAI Developers plugin for Codex](https://developers.openai.com/learn/developers-codex-plugin) if you want help building. In Codex, open Plugins (or use `/plugins` in the CLI), search for **OpenAI Developers**, install it and start a new chat in the extracted folder. The plugin provides Agents SDK guidance for your coding assistant. The Python package installed from `requirements.txt` runs your program.

Try this first prompt in Codex:

> Use the OpenAI Developers Agents SDK guidance. Read the README, workshop.py and tests/test_workshop.py. Explain how the form reaches the fixture response. Then explain what I need to implement in make_researcher. Keep all requests offline and leave the remaining functions alone.

In Standard, read the worked prompt and code together, then answer the quick check. In Challenge, draft your own prompt, fill in the code gaps and compare with the revealed solution. Transfer your code to the local starter and run the checkpoint for each step:

```sh
python -m pytest -q tests/test_workshop.py -k step_01
```

Change `step_01` to the current lesson number. A checkpoint is expected to fail until you finish its function. When you finish all eight, run `python -m pytest -q`. The fixture UI works even while the functions are unfinished.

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

Use the same local address and submit a specific question with a destination and dates. The API should return an answer with a source you can open, or say it could not verify the answer. Check whether the source supports the claim. A menu claim does not establish kitchen practices. Tracing is off in the lab; each browser submission starts a fresh research turn. Lesson 8 shows how to retain a reply for a follow-up and test that behavior offline.

## Optional Amazon Bedrock extension

The separate terminal example in `main.py --bedrock` requires an AWS CLI profile with access to the model and hosted search configured in `bedrock_travel.py`. That reference adapter targets Bedrock Mantle in `us-east-2`; verify model availability and authorization for your AWS project separately. The browser lab does not require Bedrock. [Amazon Bedrock web search](https://docs.aws.amazon.com/bedrock/latest/userguide/web-search.html)
