import json

import pytest

import smoke_test


@pytest.mark.parametrize(
    ("program", "expected_status", "expected_output"),
    [
        ("print('PASS: real behavioral check')", "PASS", "PASS: real behavioral check"),
        ("print('hello')", "FAIL", "exited without confirming"),
        ("print('PASS: misleading marker'); raise RuntimeError('broken')", "FAIL", "broken"),
    ],
)
def test_console_runner_does_not_report_false_success(tmp_path, monkeypatch, program, expected_status, expected_output):
    (tmp_path / "demo.py").write_text(program, encoding="utf-8")
    monkeypatch.setattr(smoke_test, "ROOT", tmp_path)
    status, output = smoke_test.run_console_demo("demo", timeout=10)
    assert status == expected_status
    assert expected_output in output


def test_timeout_stops_the_owned_process(tmp_path, monkeypatch):
    program = "import time; print('started', flush=True); time.sleep(60)"
    (tmp_path / "slow.py").write_text(program, encoding="utf-8")
    monkeypatch.setattr(smoke_test, "ROOT", tmp_path)
    status, output = smoke_test.run_console_demo("slow", timeout=1)
    assert status == "FAIL"
    assert "started" in output
    assert "TIMEOUT" in output


def test_devui_response_extracts_only_visible_output_text():
    payload = json.loads(
        '{"output":['
        '{"type":"reasoning","content":[{"type":"output_text","text":"not visible"}]},'
        '{"type":"function_call","arguments":"private arguments"},'
        '{"type":"message","content":['
        '{"type":"output_text","text":"Berth B7 "},'
        '{"type":"refusal","refusal":"not output text"},'
        '{"type":"output_text","text":"available at 14:30."}]}]}'
    )
    assert smoke_test.response_text(payload) == "Berth B7 available at 14:30."


def test_folder_demo_can_import_root_shared_support(tmp_path, monkeypatch):
    folder = tmp_path / "00_example"
    folder.mkdir()
    (tmp_path / "shared.py").write_text("VALUE = 'root support'\n", encoding="utf-8")
    (folder / "main.py").write_text("from shared import VALUE\nprint('PASS: ' + VALUE)\n", encoding="utf-8")
    monkeypatch.setattr(smoke_test, "ROOT", tmp_path)
    status, output = smoke_test.run_console_demo("00_example.main", timeout=10)
    assert status == "PASS"
    assert "PASS: root support" in output
