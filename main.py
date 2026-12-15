"""Offline fixture by default. --live is an explicit opt-in model request."""
import argparse
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from travel_lab.evaluator import evaluate
from travel_lab.profile_model import TravelerProfile, TravelReport, clarification_questions

def main():
    parser = argparse.ArgumentParser()
    provider = parser.add_mutually_exclusive_group()
    provider.add_argument("--live", action="store_true", help="Run the original OpenAI profile workflow")
    provider.add_argument("--bedrock", action="store_true", help="Chat using Bedrock's built-in web search")
    parser.add_argument("--ask", help="Ask one Bedrock travel question and exit")
    parser.add_argument("--profile", type=Path)
    args = parser.parse_args()
    if args.live or args.bedrock:
        load_dotenv(Path(__file__).with_name(".env"))
    if args.ask is not None and (not args.bedrock or not args.ask.strip()):
        parser.error("--ask requires --bedrock and a nonempty question")
    if args.bedrock:
        profile = None
        if args.profile:
            try:
                profile = TravelerProfile.model_validate_json(args.profile.read_text())
            except (OSError, ValueError) as error:
                parser.error(f"Could not read the trip profile: {error}")
            questions = clarification_questions(profile.model_dump())
            if questions:
                parser.error(" ".join(questions))
        from travel_lab.providers.bedrock_travel import run_bedrock
        run_bedrock(args.ask, profile)
        return
    if not args.live:
        print("Example data — not live results")
        report = TravelReport.model_validate_json((Path(__file__).parent / "examples" / "fixture.json").read_text())
    else:
        if not args.profile or not os.getenv("OPENAI_API_KEY") or not os.getenv("OPENAI_MODEL"):
            parser.error("Live mode requires --profile and both OPENAI_API_KEY and OPENAI_MODEL in .env or the environment")
        raw = json.loads(args.profile.read_text())
        questions = clarification_questions(raw)
        if questions:
            print(json.dumps({"clarification_questions": questions}, indent=2))
            return
        profile = TravelerProfile.model_validate(raw)
        from agents import Runner, RunConfig
        from travel_lab.travel_agent import build_agent
        result = Runner.run_sync(build_agent(os.environ["OPENAI_MODEL"]), profile.model_dump_json(),
                                 max_turns=8, run_config=RunConfig(tracing_disabled=True))
        report = result.final_output
    print(report.model_dump_json(indent=2))
    print(json.dumps({"evaluation_findings": evaluate(report)}))

if __name__ == "__main__":
    main()
