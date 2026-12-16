# Optional live setup

All checkpoints work without a key. A live run sends the fictional trip to OpenAI and uses your project’s API credit. The specialists use the same local sample listings.

1. In the folder containing `workshop.py`, create a private file named `.env`. If it already exists, keep your settings. The example below shows the two names the server reads.
2. In Codex, select the OpenAI Developers API key skill. Ask it to set up the key in that ignored file without displaying it. Confirm your project, expiration and local path in the secure prompts.
3. Choose a model your project can access that supports function calling. Keep your key out of source code, the browser, screenshots and chat.

```dotenv
# Only --live needs a project key. Store it in your private .env.
OPENAI_API_KEY=
# Choose a model your project can access.
OPENAI_MODEL=gpt-5.4-mini
```

After Lesson 6 or 8, stop the offline server with Ctrl+C. Run the command below from the project folder with the lab environment activated.

```sh
# Start the local server with a live model. Submitting a trip uses API credit.
python web.py --live
```

Open [the form](http://127.0.0.1:8000/). Submit the fictional London trip and compare the route with practice mode. When you finish, stop the server. To return to the offline model, start it again with `python web.py --practice`.

To check that Git ignores the settings file, run this command. It prints the name of the file without showing its contents.

```sh
# Expect .env. If nothing prints, check your Git ignore rules before committing.
git check-ignore .env
```
