# Eight lessons, one workshop.py

Follow README.md first: extract the starter once, create the Python 3.11+ environment, install the pinned dependencies, and check the fixture UI. Run every command below from the folder containing workshop.py and tests/, with that environment active. No checkpoint calls a live model.

## Keep this structure

Keep the supplied imports at the top of workshop.py. Keep all eight function definitions in their original order. Each example below replaces just its matching function, including the def/async def line; do not replace the whole file or nest a new function inside the old one. Save before testing. Later unfinished functions may still raise NotImplementedError.

```python
from agents import Agent, Runner, RunConfig, WebSearchTool
```

Standard: inspect the commented example, then implement it. Challenge: try the prompt or code first, then reveal/compare. This document contains solutions; use it for recovery after your attempt. LMS edits never write to local files automatically.

## Lesson 1: Give the researcher a job

**Starting point:** the unchanged starter; all eight functions are unfinished.

**Edit:** in workshop.py, replace the entire definition of make_researcher. Keep its name and parameters unchanged. Return a configured Agent. Give it a name, pass through the supplied model, and tell it to cite evidence and report gaps.

```python
def make_researcher(model):
    # An agent holds the job description and the configured model.
    return Agent(
        name="Travel researcher",
        instructions="Find dated venue evidence. Cite sources and report gaps.",
        model=model,
    )
```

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

**Edit:** in workshop.py, replace the entire definition of run_turn. Keep its name and parameters unchanged. Send the supplied messages through the runner, await its result, limit the run to one turn and turn tracing off for this exercise.

```python
async def run_turn(agent, messages):
    # The runner sends the conversation and waits for the model's result.
    return await Runner.run(
        agent, messages, max_turns=1,
        run_config=RunConfig(tracing_disabled=True),
    )
```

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

**Edit:** in workshop.py, replace the entire definition of profile_message. Keep its name and parameters unchanged. Return a user message containing the validated profile as JSON text. The checkpoint uses a traveler looking for step-free access.

```python
def profile_message(profile):
    # Serialize the validated trip so the model can read the traveler's preferences.
    return {"role": "user", "content": profile.model_dump_json()}
```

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

**Edit:** in workshop.py, replace the entire definition of enable_search. Keep its name and parameters unchanged. Return a copy of the supplied agent with one hosted web search tool. Preserve the starting agent so it can still be used without search.

```python
def enable_search(agent):
    # The hosted tool lets the model request evidence during its turn.
    return agent.clone(tools=[WebSearchTool()])
```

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

**Edit:** in workshop.py, replace the entire definition of apply_food_policy. Keep its name and parameters unchanged. Add a food research rule that separates menu wording from preparation evidence and directs the traveler to ask the venue when evidence is missing.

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

**Edit:** in workshop.py, replace the entire definition of date_the_research. Keep its name and parameters unchanged. Extend the instructions with today’s ISO date and ask the researcher to check visit dates, holiday closures and source conflicts.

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

**Edit:** in workshop.py, replace the entire definition of format_answer. Keep its name and parameters unchanged. Return an uncertainty message when the reply or citations are missing. Otherwise show the final answer followed by the titles and URLs.

```python
def format_answer(result, sources):
    # An uncited answer stays out of both the display and the conversation.
    if not sources or not result.final_output:
        return "I could not verify an answer from a cited web source."
    links = [f"- {title} — {url}" for url, title in sources.items()]
    return str(result.final_output) + "\n\nSources\n" + "\n".join(links)
```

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

## Lesson 8: Carry a verified reply into a follow-up

**Starting point:** your saved file after lesson 7; keep those completed functions.

**Edit:** in workshop.py, replace the entire definition of remember_answer. Keep its name and parameters unchanged. Append one assistant message to the existing history. Run every checkpoint, then try two turns using the transport test or your own enabled provider.

```python
def remember_answer(messages, answer):
    # Save exactly the reply the traveler saw for their next question.
    messages.append({"role": "assistant", "content": answer})
```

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

The full offline suite must pass. Your first seven functions are used by openai_web.py for the optional live browser path. remember_answer is tested as a reusable follow-up helper; the supplied browser starts a fresh request each time. Return to README.md for optional live setup. Passing fixtures does not verify provider access, live search or travel facts.
