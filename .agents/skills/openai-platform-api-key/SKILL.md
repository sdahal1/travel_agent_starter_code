---
name: openai-platform-api-key
description: Fieldwork travel-lab companion that routes secure OpenAI API-key setup to the official OpenAI Developers plugin.
---

# Configure this learner’s project

Invoke the installed **OpenAI Developers** plugin’s **openai-developers:openai-platform-api-key** skill. It owns credential inspection, the reuse-or-create choice, destination confirmation, and secure setup. Use its connector and local helper. This course file supplies project context and does not implement credential handling.

The learner runs Python from the folder containing `workshop.py`. The intended local destination for a project key is the ignored `.env` file in that folder, variable `OPENAI_API_KEY`. The learner selects an accessible model with `OPENAI_MODEL`. Keep secret values out of chat, Fieldwork, browser JavaScript, Git, and terminal output. Do not overwrite an existing configuration.

If the official skill or its secure setup connector is unavailable, explain how to install **OpenAI Developers** in Codex’s plugin directory and connect **OpenAI Platform** when prompted. If the learner skips live setup, point them to the offline workshop checkpoint. A presence check only confirms local configuration. A successful live turn after lesson 2 checks model access.
