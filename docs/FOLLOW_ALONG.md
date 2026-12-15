# Eight lessons, one workshop.py

**Practice starter.** The eight functions in `workshop.py` are yours to implement.
After setup, run `python sdk_lab.py` to see a working tool call. Then begin
lesson 1 in `docs/FOLLOW_ALONG.md`. Its checkpoint raises `NotImplementedError` until you
implement `make_researcher`. The live browser and Bedrock examples use the workshop
functions you build in the lessons.

Download and unzip the practice starter from Fieldwork. If you have access to the private GitHub repository, you can instead clone its codex/starter branch. Open the local folder containing workshop.py, web.py and .env.example as your project in Codex. For the live track, install OpenAI Developers and follow [the private .env setup](../README.md#connect-your-own-project-in-lesson-1). Paste this prompt in your local Codex chat:

```text
$openai-developers:openai-platform-api-key Help me configure this travel lab. Check for an existing OPENAI_API_KEY without displaying it. Ask whether I want to reuse it or create a project key, and confirm the destination before saving a key to the ignored .env beside workshop.py. Preserve my existing settings.

Help me choose an OPENAI_MODEL my project can use with the Responses API and hosted web search. The starter suggests gpt-5.4-mini. Confirm my choice before updating that line. Report only whether the key and model are set. Stop before sending a model request.
```

Confirm the destination beside workshop.py and variable OPENAI_API_KEY. With the lab environment active, [check readiness](../README.md#check-your-local-settings). After step 02 passes, [send your first real turn](../README.md#send-your-first-live-turn-after-lesson-2). You can run every workshop checkpoint offline. [Compare the working solution](../README.md#compare-your-work-with-a-running-solution).

[Trace the SDK import and its first caller](../README.md#where-does-agent-come-from) before editing lesson 1.

## How to use a checkpoint

Work in `workshop.py`, in the same folder as `tests/`, with your virtual environment active. Keep the supplied imports and all eight function signatures. For each lesson, predict the result, try the task, and run the named test. Open the worked answer for a hint or comparison. If using a terminal Markdown viewer that shows all code by default, stop reading at **Worked answer** until you've tried the task.

When using the practice starter, replace the matching function in place and save the file. The other TODOs can stay until their lessons. The cumulative test checks your earlier work, too. Every checkpoint runs offline.

## Lesson 1: Give the researcher a job

Start in `workshop.py` with `make_researcher`.

**Predict.** When Python constructs an agent, has it already sent a model request? Find the separate operation that starts a run.

**Edit:** in workshop.py, replace the entire definition of make_researcher. Keep its name and parameters unchanged. Return a configured Agent. Give it a name, pass through the supplied model, and tell it to cite evidence and report gaps.

<details>
<summary>Worked answer</summary>

```python
def make_researcher(model):
    # An agent holds the job description and the configured model.
    return Agent(
        name="Travel researcher",
        instructions="Find dated venue evidence. Cite sources and report gaps.",
        model=model,
    )
```

</details>

**Check this lesson:**

```sh
python -m pytest -q tests/test_workshop.py -k step_01
```

Expect one passing test. Deselected tests have not been checked by this command.

**Check everything completed so far:**

```sh
python -m pytest -q tests/test_workshop.py -k "step_01"
```

Expect 1 passing test. If an earlier one fails, repair it before continuing.

## Lesson 2: Send one conversation turn

**Starting point:** your saved file after lesson 1; keep those completed functions.

**Predict.** In the offline tour, the local tool returned a value before the model produced its answer. How many model steps did that take? This workshop function is for hosted search, which can run inside a provider request.

**Edit:** in workshop.py, replace the entire definition of run_turn. Keep its name and parameters unchanged. Send the supplied messages through the runner, await its result, limit the run to one turn and turn tracing off for this exercise.

<details>
<summary>Worked answer</summary>

```python
async def run_turn(agent, messages):
    # The runner sends the conversation and waits for the model's result.
    return await Runner.run(
        agent, messages, max_turns=1,
        run_config=RunConfig(tracing_disabled=True),
    )
```

</details>

**Check this lesson:**

```sh
python -m pytest -q tests/test_workshop.py -k step_02
```

Expect one passing test. Deselected tests have not been checked by this command.

**Check everything completed so far:**

```sh
python -m pytest -q tests/test_workshop.py -k "step_01 or step_02"
```

Expect 2 passing tests. If an earlier one fails, repair it before continuing.

## Lesson 3: Send the traveler’s profile

**Starting point:** your saved file after lesson 2; keep those completed functions.

**Predict.** Which message tells the model that the traveler needs step-free access? Predict the role and the field that should contain that preference.

**Edit:** in workshop.py, replace the entire definition of profile_message. Keep its name and parameters unchanged. Return a user message containing the validated profile as JSON text. The checkpoint uses a traveler looking for step-free access.

<details>
<summary>Worked answer</summary>

```python
def profile_message(profile):
    # Serialize the validated trip so the model can read the traveler's preferences.
    return {"role": "user", "content": profile.model_dump_json()}
```

</details>

**Check this lesson:**

```sh
python -m pytest -q tests/test_workshop.py -k step_03
```

Expect one passing test. Deselected tests have not been checked by this command.

**Check everything completed so far:**

```sh
python -m pytest -q tests/test_workshop.py -k "step_01 or step_02 or step_03"
```

Expect 3 passing tests. If an earlier one fails, repair it before continuing.

## Lesson 4: Give the agent a search tool

**Starting point:** your saved file after lesson 3; keep those completed functions.

**Predict.** If a test finds a search tool in the agent’s tools list, what else would you need to see to know it actually ran? Recall the tool request and returned value from the offline tour.

**Edit:** in workshop.py, replace the entire definition of enable_search. Keep its name and parameters unchanged. Return a copy of the supplied agent with one hosted web search tool. Preserve the starting agent so it can still be used without search.

<details>
<summary>Worked answer</summary>

```python
def enable_search(agent):
    # The hosted tool lets the model request evidence during its turn.
    return agent.clone(tools=[WebSearchTool()])
```

</details>

**Check this lesson:**

```sh
python -m pytest -q tests/test_workshop.py -k step_04
```

Expect one passing test. Deselected tests have not been checked by this command.

**Check everything completed so far:**

```sh
python -m pytest -q tests/test_workshop.py -k "step_01 or step_02 or step_03 or step_04"
```

Expect 4 passing tests. If an earlier one fails, repair it before continuing.

## Lesson 5: Keep menu claims and kitchen practices separate

**Starting point:** your saved file after lesson 4; keep those completed functions.

**Predict.** A café describes a gluten-friendly menu and says nothing about shared equipment. Write one sentence the researcher could support and one question for the venue.

**Edit:** in workshop.py, replace the entire definition of apply_food_policy. Keep its name and parameters unchanged. Add a food research rule that separates menu wording from preparation evidence and directs the traveler to ask the venue when evidence is missing.

<details>
<summary>Worked answer</summary>

```python
def apply_food_policy(agent):
    # Preserve the original job and add a rule for questions about food.
    return agent.clone(
        instructions=agent.instructions + (
            " Separate menu claims from preparation evidence."
            " Ask the venue about unknown preparation practices."
        ),
    )
```

</details>

**Check this lesson:**

```sh
python -m pytest -q tests/test_workshop.py -k step_05
```

Expect one passing test. Deselected tests have not been checked by this command.

**Check everything completed so far:**

```sh
python -m pytest -q tests/test_workshop.py -k "step_01 or step_02 or step_03 or step_04 or step_05"
```

Expect 5 passing tests. If an earlier one fails, repair it before continuing.

## Lesson 6: Anchor research to a date

**Starting point:** your saved file after lesson 5; keep those completed functions.

**Predict.** A museum publishes normal Tuesday hours, and the traveler will visit on a holiday Tuesday. Which date would you look for in a source?

**Edit:** in workshop.py, replace the entire definition of date_the_research. Keep its name and parameters unchanged. Extend the instructions with today’s ISO date and ask the researcher to check visit dates, holiday closures and source conflicts.

<details>
<summary>Worked answer</summary>

```python
def date_the_research(agent, today):
    # Give 'today' a precise meaning and distinguish it from the visit date.
    return agent.clone(
        instructions=agent.instructions + (
            f" Today is {today.isoformat()}. Check actual visit dates,"
            " holiday closures and conflicts on official venue pages."
        ),
    )
```

</details>

**Check this lesson:**

```sh
python -m pytest -q tests/test_workshop.py -k step_06
```

Expect one passing test. Deselected tests have not been checked by this command.

**Check everything completed so far:**

```sh
python -m pytest -q tests/test_workshop.py -k "step_01 or step_02 or step_03 or step_04 or step_05 or step_06"
```

Expect 6 passing tests. If an earlier one fails, repair it before continuing.

## Lesson 7: Show an answer with its sources

**Starting point:** your saved file after lesson 6; keep those completed functions.

**Predict.** Suppose the model says “The museum is closed.” Predict what the traveler sees with zero citations. Then imagine the only citation lists regular hours. What would the formatter display, and what would you still need to verify?

**Edit:** in workshop.py, replace the entire definition of format_answer. Keep its name and parameters unchanged. Return an uncertainty message when the reply or citations are missing. Otherwise show the final answer followed by the titles and URLs.

<details>
<summary>Worked answer</summary>

```python
def format_answer(result, sources):
    # An uncited answer stays out of both the display and the conversation.
    if not sources or not result.final_output:
        return "I could not verify an answer from a cited web source."
    links = [f"- {title} — {url}" for url, title in sources.items()]
    return str(result.final_output) + "\n\nSources\n" + "\n".join(links)
```

</details>

**Check this lesson:**

```sh
python -m pytest -q tests/test_workshop.py -k step_07
```

Expect one passing test. Deselected tests have not been checked by this command.

**Check everything completed so far:**

```sh
python -m pytest -q tests/test_workshop.py -k "step_01 or step_02 or step_03 or step_04 or step_05 or step_06 or step_07"
```

Expect 7 passing tests. If an earlier one fails, repair it before continuing.

## Lesson 8: Carry the displayed reply into a follow-up

**Starting point:** your saved file after lesson 7; keep those completed functions.

**Predict.** The traveler saw an uncertainty message. Should a follow-up get that message or an unsupported guess the traveler never saw? Look for the previous assistant message in the history experiment.

**Edit:** in workshop.py, replace the entire definition of remember_answer. Keep its name and parameters unchanged. Append one assistant message to the existing history. Rerun `python sdk_lab.py --history` and compare the displayed input lists.

<details>
<summary>Worked answer</summary>

```python
def remember_answer(messages, answer):
    # Save exactly the reply the traveler saw for their next question.
    messages.append({"role": "assistant", "content": answer})
```

</details>

**Check this lesson:**

```sh
python -m pytest -q tests/test_workshop.py -k step_08
```

Expect one passing test. Deselected tests have not been checked by this command.

**Check everything completed so far:**

```sh
python -m pytest -q tests/test_workshop.py -k "step_01 or step_02 or step_03 or step_04 or step_05 or step_06 or step_07 or step_08"
```

Expect 8 passing tests. If an earlier one fails, repair it before continuing.

## Final handoff

```sh
python -m compileall -q workshop.py
python -m pytest -q
```

After completing all eight functions, expect the full offline suite to pass. To demonstrate what you learned, attempt the [holiday evidence challenge](holiday-challenge.md) before opening its answer key. For the optional provider setup, return to the [README](../README.md#configure-a-live-provider).
