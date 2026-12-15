"""Serve the lab on localhost. The fixture runs without credentials."""

import argparse
import json
import os
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from dotenv import load_dotenv
from pydantic import ValidationError

from travel_lab.profile_model import TravelerProfile, clarification_questions

ROOT = Path(__file__).parent
ASSETS = {
    "/": ("index.html", "text/html"),
    "/app.js": ("app.js", "text/javascript"),
    "/style.css": ("style.css", "text/css"),
}


def fixture_answer():
    return {
        "mode": "fixture",
        "answer": (
            "The fictional museum café lists a gluten-friendly menu. "
            "Shared preparation and holiday hours are unknown. Ask the venue directly."
        ),
        "observed_on": None,
        "sources": [],
    }


def answer_request(payload, answer=fixture_answer):
    question = payload.get("question")
    profile = payload.get("profile")
    if not isinstance(question, str) or not 1 <= len(question.strip()) <= 500:
        return 400, {"error": "Enter a travel question of 1–500 characters."}
    if not isinstance(profile, dict):
        return 400, {"error": "Supply a traveler profile."}
    missing = clarification_questions(profile)
    if missing:
        return 400, {"error": " ".join(missing)}
    try:
        trip = TravelerProfile.model_validate(profile)
    except ValidationError:
        return 400, {"error": "Enter a budget, valid dates in order, and a city and country."}
    return 200, answer() if answer is fixture_answer else answer(question.strip(), trip)


class LabHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, answer, **kwargs):
        self.answer = answer
        super().__init__(*args, **kwargs)

    def send_data(self, status, body, media_type):
        self.send_response(status)
        self.send_header("Content-Type", media_type + "; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, payload):
        self.send_data(status, json.dumps(payload).encode(), "application/json")

    def do_GET(self):
        if self.path == "/health":
            self.send_json(200, {"ok": True, "mode": "fixture" if self.answer is fixture_answer else "openai"})
        elif self.path in ASSETS:
            name, media_type = ASSETS[self.path]
            self.send_data(200, (ROOT / "ui" / name).read_bytes(), media_type)
        else:
            self.send_json(404, {"error": "Page not found."})

    def do_POST(self):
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
            length = int(self.headers.get("Content-Length", "0"))
            if self.headers.get_content_type() != "application/json" or not 0 < length <= 8192:
                raise ValueError()
            payload = json.loads(self.rfile.read(length))
            if not isinstance(payload, dict):
                raise ValueError()
        except (ValueError, UnicodeError):
            self.send_json(400, {"error": "Send a small JSON travel request."})
            return
        try:
            status, response = answer_request(payload, self.answer)
        except NotImplementedError:
            status, response = 409, {"error": "Complete the workshop functions before using live mode."}
        except RuntimeError as error:
            self.log_error("Live request failed: %s", type(error.__cause__).__name__)
            status, response = 502, {"error": "The live request failed. Check your OpenAI project, model and API access."}
        self.send_json(status, response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Opt in to OpenAI API requests")
    args = parser.parse_args()
    answer = fixture_answer
    if args.live:
        load_dotenv(ROOT / ".env")
        if not os.getenv("OPENAI_API_KEY") or not os.getenv("OPENAI_MODEL"):
            parser.error("--live requires OPENAI_API_KEY and OPENAI_MODEL in .env or the environment")
        from travel_lab.providers.openai_web import live_answer
        answer = live_answer
    port = int(os.getenv("PORT", "8000"))
    with ThreadingHTTPServer(("127.0.0.1", port), partial(LabHandler, answer=answer)) as server:
        print(f"Travel lab: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
