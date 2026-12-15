import asyncio
from datetime import date
import json
import socket
import sys
from unittest.mock import Mock

import pytest

import sdk_lab


@pytest.fixture(autouse=True)
def offline_only(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    def unexpected_connection(*args, **kwargs):
        pytest.fail("The scripted tour exercise attempted a network connection.")

    monkeypatch.setattr(socket.socket, "connect", unexpected_connection)


@pytest.mark.parametrize(("flags", "tour_day", "fits"), [
    ([], 12, True),
    (["--tour-date", "2027-05-13"], 13, False),
])
def test_tour_command_runs_the_python_tool(monkeypatch, capsys, flags, tour_day, fits):
    date_check = Mock(wraps=sdk_lab.event_fits)
    monkeypatch.setattr(sdk_lab, "event_fits", date_check)
    monkeypatch.setattr(sys, "argv", ["sdk_lab.py", *flags])
    sdk_lab.main()

    event = date(2027, 5, tour_day)
    date_check.assert_called_once_with(event, date(2027, 5, 10), date(2027, 5, 12))
    output = capsys.readouterr().out
    assert "Tool request: check_tour_date" in output
    assert f"Tool returned: {fits}" in output
    assert "Scripted model steps: 2" in output
    assert f"Final answer: The tour on {event}" in output
    assert ("fits inside" if fits else "falls outside") in output


def test_scripted_reply_uses_the_dispatched_result(monkeypatch, capsys):
    # Change only the tool. The final answer should reflect the value the runner sent back.
    monkeypatch.setattr(sdk_lab, "event_fits", lambda event_date, start, end: False)
    asyncio.run(sdk_lab.demonstrate(date(2027, 5, 12), compare_history=False))
    assert "Final answer: The tour on 2027-05-12 falls outside" in capsys.readouterr().out


def test_history_command_uses_the_displayed_reply(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["sdk_lab.py", "--history"])
    sdk_lab.main()
    transcripts = capsys.readouterr().out.split("Runner input\n")[1:]
    messages = [json.JSONDecoder().raw_decode(turn)[0] for turn in transcripts]
    replies = [turn.split("Final answer: ")[1].splitlines()[0] for turn in transcripts]

    follow_up = {"role": "user", "content": "What about the next day?"}
    assert messages[1] == [follow_up]
    assert "Which trip" in replies[1]
    assert messages[2] == [*messages[0], {"role": "assistant", "content": replies[0]}, follow_up]
    assert "2027-05-13 falls outside" in replies[2]
    assert "I need the tour date" in replies[3]
    assert messages[4] == [*messages[3], {"role": "assistant", "content": replies[3]}, follow_up]
    assert "still need the first tour date" in replies[4]
    assert "Tool request:" not in transcripts[4]
