"""Pure evidence checks; no network access or execution of retrieved text."""
from datetime import date
from urllib.parse import urlsplit

def event_fits(event_date: date, start: date, end: date) -> bool:
    return start <= event_date <= end

def preparation_followup(menu_claim: str, preparation_evidence: str) -> str:
    if not preparation_evidence or preparation_evidence.lower() == "unknown":
        return "Ask the venue about preparation and shared equipment."
    return "Review the dated preparation evidence directly with the venue."


def citation_sources(result):
    """Only present researched claims when the provider returned source annotations."""
    sources = {}
    for response in result.raw_responses:
        for item in response.output:
            if item.type != "message":
                continue
            for block in item.content:
                if block.type != "output_text":
                    continue
                for annotation in block.annotations:
                    if annotation.type != "url_citation":
                        continue
                    url = annotation.url
                    try:
                        parsed = urlsplit(url)
                        usable = parsed.scheme in ("http", "https") and parsed.hostname and not parsed.username
                    except ValueError:
                        usable = False
                    if usable:
                        sources[url] = annotation.title or url
    return sources

