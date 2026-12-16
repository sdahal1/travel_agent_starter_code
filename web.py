"""Run the fixed example, offline SDK practice or an optional live model locally."""

import argparse
import json
import os
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from dotenv import load_dotenv
from pydantic import ValidationError

from profile_model import TravelerProfile, UnknownDestination

ROOT = Path(__file__).parent
# Serve only the three files the browser needs to display the lab.
ASSETS = {
    "/": ("index.html", "text/html"),
    "/app.js": ("app.js", "text/javascript"),
    "/style.css": ("style.css", "text/css"),
}


def fixture_answer():
    # A fixture is a saved example. Every valid trip gets this same café reply.
    return {
        "mode": "fixture",
        "answer": (
            "The fictional museum café lists a gluten-friendly menu. "
            "Shared preparation and holiday hours are unknown. Ask the venue directly."
        ),
    }


def answer_request(payload, answer=fixture_answer):
    # JavaScript sends the question separately from the traveler's preferences.
    if not isinstance(payload, dict):
        return 400, {"error": "Send a travel question and a profile."}
    question = payload.get("question")
    profile = payload.get("profile")
    # A 400 tells the browser to show the traveler what to fix.
    if not isinstance(question, str) or not 1 <= len(question.strip()) <= 500:
        return 400, {"error": "Enter a travel question of 1–500 characters."}
    if not isinstance(profile, dict):
        return 400, {"error": "Supply a traveler profile."}
    # Ask for an exact place and dates before any research starts.
    if profile.get("location_confirmed") is not True:
        return 400, {"error": "Please confirm the city and country."}
    if not profile.get("start_date") or not profile.get("end_date"):
        return 400, {"error": "Enter the first and last days of the trip."}
    try:
        # Read the dates and reject an end date that comes before the start.
        trip = TravelerProfile.model_validate(profile)
    except ValidationError:
        return 400, {"error": "Enter a budget, valid dates in order, and a city and country."}
    # The fixture ignores every valid question. Both planner modes use the submitted trip.
    if answer is fixture_answer:
        return 200, fixture_answer()
    try:
        # In --inspect mode, answer is the inspect_planner function.
        return 200, answer(question.strip(), trip)
    except UnknownDestination as error:
        # Ask the traveler to use one of the cities in the local catalog.
        return 400, {"error": str(error)}


class LabHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, answer, mode="fixture", **kwargs):
        self.answer = answer
        self.mode = mode
        super().__init__(*args, **kwargs)

    def send_data(self, status, body, media_type):
        # Tell the browser what arrived and how many bytes to read.
        self.send_response(status)
        self.send_header("Content-Type", media_type + "; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'self'; frame-ancestors 'none'")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, payload):
        # Convert the Python reply to JSON text and then to bytes for the browser.
        self.send_data(status, json.dumps(payload).encode(), "application/json")

    def do_GET(self):
        # The page checks which mode is running through /health.
        if self.path == "/health":
            # Tell the form which services are connected. Never send credentials.
            integrations = []
            if self.mode == "live":
                from travel_tools import available_integrations
                integrations = available_integrations()
            self.send_json(200, {"ok": True, "mode": self.mode, "integrations": integrations})
        elif self.path in ASSETS:
            name, media_type = ASSETS[self.path]
            self.send_data(200, (ROOT / "ui" / name).read_bytes(), media_type)
        else:
            self.send_json(404, {"error": "Page not found."})

    def do_POST(self):
        # Accept trip submissions only at the local lab's /api/plan address.
        host = self.headers.get("Host", "")
        port = self.server.server_port
        allowed = {f"127.0.0.1:{port}", f"localhost:{port}"}
        if self.path != "/api/plan":
            self.send_json(404, {"error": "Route not found."})
            return
        origin = self.headers.get("Origin")
        if host not in allowed or (origin and origin != f"http://{host}"):
            self.send_json(403, {"error": "Open the lab on the local server address."})
            return
        try:
            # Check the type and size before reading the request body.
            length = int(self.headers.get("Content-Length", "0"))
            if self.headers.get_content_type() != "application/json" or not 0 < length <= 8192:
                raise ValueError()
            # Read the JSON sent by app.js as a Python dictionary.
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError()
        except (ValueError, UnicodeError, RecursionError):
            self.send_json(400, {"error": "Send a small JSON travel request."})
            return
        try:
            # Validate the trip and run the answer function chosen at startup.
            status, response = answer_request(payload, self.answer)
        except NotImplementedError:
            step = "Lesson 1" if self.mode == "inspect" else "Lessons 1–6"
            status, response = 409, {"error": f"Finish {step} in workshop.py, then restart the server."}
        except Exception as error:
            # Preserve the error type for debugging. Never log the trip, model input or key.
            self.log_error("Planner stopped (%s)", type(error).__name__)
            status = 502
            message = "Check workshop.py, run the offline test for this lesson and restart the server."
            if self.mode == "live":
                message = "Live research could not finish. Check model access, web search and the handoffs. Try again."
                # Explain billing, authentication and temporary failures without exposing API errors.
                if getattr(error, "code", None) in {"credit_balance_exhausted", "insufficient_quota"}:
                    message = "This OpenAI project has no API credit available. Check billing or restart with --practice."
                elif getattr(error, "status_code", None) == 401:
                    message = "OpenAI rejected the key. Check your private .env and restart the server."
                elif getattr(error, "status_code", None) == 429:
                    message = "The API is busy or has reached a limit. Wait a moment before trying again."
            response = {"error": message}
        self.send_json(status, response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--inspect", action="store_true", help="Run only make_planner and inspect its inputs")
    modes.add_argument("--practice", action="store_true", help="Use the SDK with the local practice model")
    modes.add_argument("--live", action="store_true", help="Use your OpenAI project and API credit")
    args = parser.parse_args()
    # The starter page works even before the first workshop function is written.
    mode, answer = "fixture", fixture_answer
    if args.inspect:
        from planner import inspect_planner
        mode, answer = "inspect", inspect_planner
    elif args.practice:
        from planner import practice_answer
        mode, answer = "practice", practice_answer
    elif args.live:
        load_dotenv(ROOT / ".env")
        if not all(os.getenv(name, "").strip() for name in ("OPENAI_API_KEY", "OPENAI_MODEL")):
            parser.error("--live requires OPENAI_API_KEY and OPENAI_MODEL in .env or the environment")
        from planner import live_answer
        mode, answer = "live", live_answer
    # Listen on this computer only, usually at http://127.0.0.1:8000.
    port = int(os.getenv("PORT", "8000"))
    with ThreadingHTTPServer(("127.0.0.1", port), partial(LabHandler, answer=answer, mode=mode)) as server:
        print(f"Travel lab ({mode}): http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
