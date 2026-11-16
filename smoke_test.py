"""Run all eleven demos against real services and persist an honest readiness report."""

import argparse
import json
import os
import secrets
import socket
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx

from demo_support import MODEL, PROJECT_ENDPOINT, ROOT, require

DEMOS = [
    "00_basic.py",
    "01_streaming.py",
    "02_function_tools.py",
    "03_conversation.py",
    "04_structured_output.py",
    "05_human_in_the_loop.py",
    "06_sequential_agents.py",
    "07_parallel_agents.py",
    "08_local_mcp.py",
    "09_workiq.py",
    "10_devui.py",
]


def stop_process_tree(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    if sys.platform == "win32":
        stopped = subprocess.run(
            ["taskkill", "/PID", str(process.pid), "/T", "/F"],
            capture_output=True,
            text=True,
            check=False,
        )
        if stopped.returncode and process.poll() is None:
            raise RuntimeError(f"Could not stop demo process {process.pid}: {stopped.stderr}")
    else:
        process.terminate()
    process.wait(timeout=15)


def run_console_demo(filename: str, timeout: int) -> tuple[str, str]:
    arguments = [sys.executable, "-u", str(ROOT / filename)]
    if filename == "05_human_in_the_loop.py":
        arguments.append("--smoke")
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    process = subprocess.Popen(
        arguments,
        cwd=ROOT,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
    )
    try:
        output, _ = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        stop_process_tree(process)
        output, _ = process.communicate(timeout=15)
        return "FAIL", f"{output}\nTIMEOUT: exceeded {timeout} seconds."
    finally:
        stop_process_tree(process)
    if process.returncode != 0:
        return "FAIL", output
    if "PASS:" not in output:
        return "FAIL", f"{output}\nThe demo exited without confirming its behavioral checks."
    return "PASS", output


def response_text(payload: dict) -> str:
    return "".join(
        content.get("text", "")
        for item in payload.get("output", [])
        if item.get("type") == "message"
        for content in item.get("content", [])
        if content.get("type") == "output_text"
    )


def run_devui_demo(timeout: int) -> tuple[str, str]:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    token = secrets.token_urlsafe(32)
    env = {**os.environ, "DEVUI_AUTH_TOKEN": token, "PYTHONIOENCODING": "utf-8"}
    log_path = ROOT / "artifacts" / "10_devui.server.log"
    with log_path.open("w", encoding="utf-8") as log:
        process = subprocess.Popen(
            [sys.executable, "-u", str(ROOT / "10_devui.py"), "--port", str(port)],
            cwd=ROOT,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=timeout, trust_env=False) as client:
                deadline = time.monotonic() + 40
                while True:
                    require(process.poll() is None, "DevUI exited before it became ready; see its server log.")
                    try:
                        health = client.get("/health", timeout=2)
                    except (httpx.ConnectError, httpx.ConnectTimeout, httpx.ReadTimeout):
                        if time.monotonic() >= deadline:
                            raise RuntimeError("DevUI did not become ready within 40 seconds.") from None
                        time.sleep(0.5)
                        continue
                    health.raise_for_status()
                    break
                ui = client.get("/")
                ui.raise_for_status()
                require("<html" in ui.text.lower(), "DevUI did not serve its HTML interface.")
                require(client.get("/v1/entities").status_code == 401, "DevUI API allowed unauthenticated access.")
                headers = {"Authorization": f"Bearer {token}"}
                discovery = client.get("/v1/entities", headers=headers)
                discovery.raise_for_status()
                entities = discovery.json()["entities"]
                by_name = {item["name"]: item["id"] for item in entities}
                require({"port-demo", "foundry-chat"} <= by_name.keys(), "DevUI did not register both agents.")
                response = client.post(
                    "/v1/responses",
                    headers=headers,
                    json={
                        "input": "Use the tool: when is berth B7 available and what is its maximum draft?",
                        "stream": False,
                        "metadata": {"entity_id": by_name["port-demo"]},
                    },
                )
                response.raise_for_status()
                payload = response.json()
                require(payload.get("status") == "completed", f"DevUI execution was not completed: {payload}")
                text = response_text(payload)
                require("14:30" in text and "12.5" in text, f"DevUI answer missing synthetic tool facts: {text}")
                require(
                    any(item.get("type") == "function_call" for item in payload.get("output", [])),
                    "DevUI response did not contain a visible function call.",
                )
                stream_response = client.post(
                    "/v1/responses",
                    headers=headers,
                    json={
                        "input": "Reply with exactly DEVUI_STREAM_OK and nothing else.",
                        "stream": True,
                        "metadata": {"entity_id": by_name["foundry-chat"]},
                    },
                )
                stream_response.raise_for_status()
                events = [
                    json.loads(line[6:])
                    for line in stream_response.text.splitlines()
                    if line.startswith("data: ") and line[6:] != "[DONE]"
                ]
                streamed_text = "".join(
                    event["delta"] for event in events if event.get("type") == "response.output_text.delta"
                )
                require(streamed_text == "DEVUI_STREAM_OK", f"Streaming text duplicated or changed: {streamed_text}")
                require(
                    any(event.get("type") == "response.completed" for event in events),
                    "DevUI streaming chat did not complete successfully.",
                )
                return "PASS", (
                    "PASS: real DevUI server, HTML, health, auth rejection, entity discovery, "
                    "Luna tool call, structured response, and SSE streaming chat.\n"
                    f"Tool-grounded answer: {text}"
                )
        finally:
            stop_process_tree(process)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", choices=[Path(name).stem[:2] for name in DEMOS])
    parser.add_argument("--timeout", type=int, default=240, help="Per-demo inference timeout in seconds.")
    args = parser.parse_args()
    require(args.timeout > 0, "--timeout must be positive.")
    artifacts = ROOT / "artifacts"
    artifacts.mkdir(exist_ok=True)
    results = []
    selected = [name for name in DEMOS if not args.only or name[:2] in args.only]
    for filename in selected:
        print(f"Running {filename} on {MODEL} ...", flush=True)
        start = time.monotonic()
        try:
            status, output = (
                run_devui_demo(args.timeout) if filename == "10_devui.py" else run_console_demo(filename, args.timeout)
            )
        except Exception as error:
            # A test runner must record a failure and continue checking the other demos.
            status, output = "FAIL", f"{type(error).__name__}: {error}"
        log_path = artifacts / f"{Path(filename).stem}.log"
        log_path.write_text(output, encoding="utf-8")
        results.append(
            {
                "demo": filename,
                "status": status,
                "seconds": round(time.monotonic() - start, 1),
                "log": str(log_path.relative_to(ROOT)),
            }
        )
        print(f"  {status} ({results[-1]['seconds']}s)", flush=True)
        if status != "PASS":
            print(output[-4000:], flush=True)
    report = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "model": MODEL,
        "project_endpoint": PROJECT_ENDPOINT,
        "authentication": "AzureCliCredential / Entra",
        "scope": "all eleven demos" if not args.only else f"selected: {', '.join(args.only)}",
        "results": results,
    }
    report_path = artifacts / ("readiness.json" if not args.only else "readiness-selected.json")
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"\n{sum(row['status'] == 'PASS' for row in results)}/{len(results)} passed. Report: {report_path}")
    sys.exit(0 if all(row["status"] == "PASS" for row in results) else 1)


if __name__ == "__main__":
    main()
