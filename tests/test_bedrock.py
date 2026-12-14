import json
import sys

import boto3
import httpx
import pytest

import bedrock_travel
import main


@pytest.mark.parametrize("with_citation", [True, False])
def test_bedrock_entry_point(monkeypatch, capsys, with_citation):
    # Exercise the real Agents runner, AWS signer, request and citation parsing without a network call.
    requests = []
    def respond(request):
        assert request.url == f"https://{bedrock_travel.HOST}/openai/v1/responses"
        assert request.headers["Authorization"].startswith("AWS4-HMAC-SHA256 ")
        assert request.headers["x-amz-security-token"] == "test-session"
        body = json.loads(request.content)
        assert body["model"] == bedrock_travel.MODEL
        assert body["tools"][0]["type"] == "web_search"
        assert body["max_tool_calls"] == 2 and body["max_output_tokens"] == 1200
        assert body["store"] is False
        requests.append(body)
        annotations = [{"type": "url_citation", "title": "Visitor hours",
                        "url": "https://example.org/hours", "start_index": 0, "end_index": 6}] if with_citation else []
        return httpx.Response(200, json={
            "id": "resp_test", "object": "response", "created_at": 1, "status": "completed",
            "model": body["model"], "parallel_tool_calls": False, "tool_choice": "auto", "tools": [],
            "output": [{"id": "msg_test", "type": "message", "role": "assistant", "status": "completed",
                        "content": [{"type": "output_text", "text": "Closed.", "annotations": annotations}]}],
        })
    session = boto3.Session(aws_access_key_id="test", aws_secret_access_key="test",
                            aws_session_token="test-session", region_name=bedrock_travel.REGION)
    monkeypatch.setattr(bedrock_travel.boto3, "Session", lambda **kwargs: session)
    class MockClient(httpx.AsyncClient):
        def __init__(self, **kwargs):
            super().__init__(transport=httpx.MockTransport(respond), **kwargs)
    monkeypatch.setattr(bedrock_travel.httpx, "AsyncClient", MockClient)
    questions = iter(["Holiday hours in York?", "And the next day?", "/quit"])
    monkeypatch.setattr("builtins.input", lambda _: next(questions))
    monkeypatch.setattr(sys, "argv", ["main.py", "--bedrock"])
    main.main()
    assert len(requests) == 2
    assert "Holiday hours in York?" in str(requests[1]["input"])
    assert "And the next day?" in str(requests[1]["input"])
    output = capsys.readouterr().out
    if with_citation:
        assert "Closed." in output and "https://example.org/hours" in output
    else:
        assert "could not verify" in output and "Closed." not in output
