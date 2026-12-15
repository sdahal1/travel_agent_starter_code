"""A local stand-in for the model. It understands only the examples in sdk_lab.py."""

import json
import re
from datetime import date, timedelta

from agents import Model, ModelResponse, Usage
from openai.types.responses import ResponseFunctionToolCall, ResponseOutputMessage, ResponseOutputText


FOLLOW_UP = "What about the next day?"
ISO_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")


def reply(text):
    return ResponseOutputMessage(
        id="local-reply", type="message", role="assistant", status="completed",
        content=[ResponseOutputText(type="output_text", text=text, annotations=[])],
    )


def scripted_item(messages):
    last_item = messages[-1]
    if last_item.get("type") == "function_call_output":
        # The runner added the function call and its actual Python result to the next input.
        arguments = json.loads(messages[-2]["arguments"])
        tour_date = arguments["event_date"]
        if last_item["output"] == "True":
            return reply(f"The tour on {tour_date} fits inside your trip.")
        if last_item["output"] == "False":
            return reply(f"The tour on {tour_date} falls outside your trip.")
        return reply("I could not check the date because the tool returned an unexpected result.")

    if last_item["content"] == FOLLOW_UP:
        previous_reply = next((m["content"] for m in reversed(messages) if m.get("role") == "assistant"), "")
        if not previous_reply:
            return reply("Which trip and tour date do you mean?")
        mentioned_date = ISO_DATE.search(previous_reply)
        if not mentioned_date:
            return reply("I still need the first tour date before I can check the next day.")
        first_date = date.fromisoformat(mentioned_date.group())
        if first_date == date.max:
            return reply("The next day falls outside the supported calendar.")
        tour_date = (first_date + timedelta(days=1)).isoformat()
    else:
        mentioned_date = ISO_DATE.search(last_item["content"])
        if not mentioned_date:
            return reply("I need the tour date before I can check whether it fits your trip.")
        tour_date = mentioned_date.group()

    start, end = ISO_DATE.findall(messages[0]["content"])
    return ResponseFunctionToolCall(
        type="function_call", call_id="local-date-check", name="check_tour_date",
        arguments=json.dumps({"event_date": tour_date, "start": start, "end": end}),
    )


class ScriptedTourModel(Model):
    async def get_response(self, system_instructions, input, *args, **kwargs):
        return ModelResponse(output=[scripted_item(input)], usage=Usage(), response_id=None)

    def stream_response(self, *args, **kwargs):
        raise NotImplementedError("The tour exercise uses complete responses.")
