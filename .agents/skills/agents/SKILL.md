---
name: agents
description: Fieldwork travel-lab companion for applying the OpenAI Developers Agents skill to one Python workshop lesson.
---

# Teach the travel researcher

Use the installed **OpenAI Developers** plugin’s **openai-developers:agents** skill. This repository uses the Python OpenAI Agents SDK. Open the SDK workflow in the plugin skill. The local file is a course companion. The installed plugin supplies the official instructions.

For a request to explain a lesson, read its function in `workshop.py` and its matching `step_NN` test in `tests/test_workshop.py`. Explain what the function receives, what it should return, and which part of a traveler’s request changes. Unless the learner asks for a worked solution, invite a prediction and let the learner write the edit. Show the exact checkpoint and what a pass establishes.

For API-backed implementation or execution, follow the installed **openai-developers:openai-platform-api-key** skill first. Use a single researcher, the supplied model and the lesson’s existing function signature. Keep other lesson functions and the learner’s earlier work intact.

If the official skill is unavailable, help the learner find **OpenAI Developers** in Codex’s plugin directory, install it, then reopen the project in Codex. For an offline concept question, the learner can also read the lab’s README and tests.
