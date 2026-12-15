from travel_lab.profile_model import TravelReport

def evaluate(report: TravelReport) -> list[str]:
    problems = []
    for option in report.options:
        if not option.source_urls:
            problems.append(f"{option.title}: missing sources")
        if option.preparation_evidence == "unknown" and not option.uncertainties:
            problems.append(f"{option.title}: hidden preparation uncertainty")
    return problems
