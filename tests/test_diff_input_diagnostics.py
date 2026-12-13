"""CLI contract for machine-readable validation failures on either input."""

import json
from pathlib import Path

import pytest

from arcxiom.cli import main


EXAMPLE = Path(__file__).resolve().parents[1] / "examples/emergency-response.arch.yaml"


@pytest.mark.parametrize("invalid_baseline,invalid_candidate", [(True, False), (False, True), (True, True)])
def test_diff_json_invalid_inputs_are_attributed(tmp_path, capsys, invalid_baseline, invalid_candidate):
    invalid = tmp_path / "invalid.arch.yaml"
    invalid.write_text("[]\n", encoding="utf-8")
    baseline = invalid if invalid_baseline else EXAMPLE
    candidate = invalid if invalid_candidate else EXAMPLE

    assert main(["diff", str(baseline), str(candidate), "--json"]) == 2
    captured = capsys.readouterr()
    assert captured.out.lstrip().startswith("{"), "AC1: missing machine-readable diff input diagnostics"
    assert captured.err == ""
    payload = json.loads(captured.out)

    assert payload["valid"] is False
    for side, is_invalid in (("baseline", invalid_baseline), ("candidate", invalid_candidate)):
        result = payload[side]
        assert result["valid"] is not is_invalid
        assert [item["code"] for item in result["diagnostics"]] == (["AXY006"] if is_invalid else [])


def test_diff_text_keeps_diagnostics_on_stderr(tmp_path, capsys):
    invalid = tmp_path / "invalid.arch.yaml"
    invalid.write_text("[]\n", encoding="utf-8")

    assert main(["diff", str(EXAMPLE), str(invalid)]) == 2
    captured = capsys.readouterr()
    assert "AXY006" in captured.err
    assert "valid  |" in captured.out
