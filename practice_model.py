"""A deterministic model for this exercise. The actual SDK runs every handoff and tool."""

import json

from agents import Model, ModelResponse, Usage
from openai.types.responses import ResponseFunctionToolCall, ResponseOutputMessage, ResponseOutputText


def request(name, number):
    # This asks the SDK to do one thing. The model does not call Python directly.
    return ResponseFunctionToolCall(
        type="function_call", call_id=f"practice-{number}", name=name, arguments="{}",
    )


def summary(history):
    # Match tool results to calls by ID. A handoff also has an output, but it is not a stop.
    lookups = {item["call_id"] for item in history
               if item.get("type") == "function_call" and not item["name"].startswith("transfer_to_")}
    stops = [
        json.loads(item["output"]) for item in history
        if item.get("type") == "function_call_output" and item["call_id"] in lookups
    ]
    city = json.loads(history[0]["content"])["profile"]["area"]
    names = ", ".join(stop["title"] for stop in sorted(stops, key=lambda stop: (stop["day"], stop["time"])))
    text = f"Your fictional {city} plan includes {names}. Check each note before making plans."
    return ResponseOutputMessage(
        id="practice-summary", type="message", role="assistant", status="completed",
        content=[ResponseOutputText(type="output_text", text=text, annotations=[])],
    )


class PracticeModel(Model):
    async def get_response(self, system_instructions, input, model_settings, tools,
                           output_schema, handoffs, tracing, **kwargs):
        # The runner includes earlier calls in the next input after each action.
        called = {item["name"] for item in input if item.get("type") == "function_call"}
        if tools:
            # A specialist requests its own tool, then gives control back to the planner.
            name = tools[0].name if tools[0].name not in called else "transfer_to_planner"
            action = request(name, len(input))
        else:
            # The planner visits each connected specialist once, in the order you supplied.
            next_handoff = next((h.tool_name for h in handoffs if h.tool_name not in called), None)
            action = request(next_handoff, len(input)) if next_handoff else summary(input)
        return ModelResponse(output=[action], usage=Usage(), response_id=None)

    def stream_response(self, *args, **kwargs):
        # Our local server waits for the full reply before updating the browser.
        raise NotImplementedError("Practice mode uses complete replies.")
