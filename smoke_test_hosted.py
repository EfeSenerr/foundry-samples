"""Rehearse the two hosted Responses applications locally against real Foundry services.

Does not deploy or provision anything. Demo 12 needs an existing real toolbox.
"""

import argparse
import json
import os
import secrets
import socket
import subprocess
import sys
import time
from datetime import UTC, datetime

import httpx

from demo_support import MODEL, ROOT, require, validate_configuration
from smoke_test import response_text, stop_process_tree

HOSTED_DEMOS = {
    "11": ROOT / "11_hosted_basic" / "src" / "agent-framework-agent-basic-responses" / "main.py",
    "12": ROOT / "12_hosted_toolbox" / "src" / "agent-framework-agent-with-foundry-toolbox-responses" / "main.py",
}


def completed(payload: dict) -> str:
    require(payload.get("status") == "completed", f"Response did not complete: {payload}")
    text = response_text(payload)
    require(bool(text.strip()), f"Response has no visible text: {payload}")
    return text


def post(client: httpx.Client, body: dict) -> dict:
    response = client.post("/responses", json=body)
    require(response.is_success, f"Responses HTTP {response.status_code}: {response.text}")
    payload = response.json()
    completed(payload)
    return payload


def check_basic(client: httpx.Client) -> None:
    reference = f"SHIP-{secrets.token_hex(8).upper()}"
    first = post(
        client,
        {"input": f"Remember this synthetic shipment reference: {reference}. Confirm it.", "store": True},
    )
    followup = post(
        client,
        {"input": "What exact shipment reference did I give you?", "previous_response_id": first["id"], "store": True},
    )
    require(reference in response_text(followup), "Responses history lost the random reference.")
    retrieved = client.get(f"/responses/{first['id']}")
    retrieved.raise_for_status()
    require(retrieved.json()["id"] == first["id"], "Stored response could not be retrieved.")
    fresh = post(client, {"input": "What shipment reference did I give you?", "store": False})
    require(reference not in response_text(fresh), "A fresh request leaked another conversation's reference.")
    response = client.post(
        "/responses",
        json={"input": "Reply with exactly HOSTED_STREAM_OK and nothing else.", "stream": True, "store": False},
    )
    response.raise_for_status()
    events = [
        json.loads(line[5:].strip())
        for line in response.text.splitlines()
        if line.startswith("data:") and line[5:].strip() != "[DONE]"
    ]
    text = "".join(event["delta"] for event in events if event.get("type") == "response.output_text.delta")
    require(text == "HOSTED_STREAM_OK", f"Streaming changed or duplicated text: {text}")
    require(any(event.get("type") == "response.completed" for event in events), "SSE response did not complete.")


def check_toolbox(client: httpx.Client) -> None:
    payload = post(
        client,
        {
            "input": (
                "Use your Microsoft Learn search tool to find how Microsoft Foundry hosted agents "
                "authenticate with managed identity. Give one short explanation with a documentation URL."
            ),
            "store": False,
        },
    )
    (ROOT / "artifacts" / "12_hosted_toolbox.response.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    calls = {
        item["call_id"]
        for item in payload.get("output", [])
        if item.get("type") == "function_call"
        and item.get("name") == "microsoft_learn___microsoft_docs_search"
        and item.get("status") == "completed"
    }
    require(bool(calls), "No completed Learn search call; see artifacts/12_hosted_toolbox.response.json.")
    raw_outputs = [
        item["output"]
        for item in payload.get("output", [])
        if item.get("type") == "function_call_output"
        and item.get("call_id") in calls
        and item.get("status") == "completed"
    ]
    outputs = []
    for output in raw_outputs:
        try:
            outputs.append(json.loads(output))
        except json.JSONDecodeError as error:
            raise RuntimeError(f"Learn search returned a failed or non-JSON tool result: {output[:300]}") from error
    require(
        any(
            isinstance(output, dict)
            and any(
                result.get("contentUrl", "").startswith("https://learn.microsoft.com/")
                for result in output.get("results", [])
            )
            for output in outputs
        ),
        "Learn search returned no successful documentation result; see artifacts/12_hosted_toolbox.response.json.",
    )
    require("https://learn.microsoft.com/" in response_text(payload), "Toolbox answer has no Learn citation.")


def run_demo(number: str, timeout: int) -> None:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = {
        **os.environ,
        "PORT": str(port),
        "PYTHONIOENCODING": "utf-8",
        "AGENTSERVER_STATE_ROOT": str(ROOT / "artifacts" / f"{number}_hosted.state"),
    }
    log_path = ROOT / "artifacts" / f"{number}_hosted.server.log"
    with log_path.open("w", encoding="utf-8") as log:
        process = subprocess.Popen(
            [sys.executable, "-u", str(HOSTED_DEMOS[number])],
            cwd=ROOT,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            with httpx.Client(base_url=f"http://127.0.0.1:{port}", timeout=timeout, trust_env=False) as client:
                deadline = time.monotonic() + 60
                while True:
                    require(process.poll() is None, f"Demo {number} exited during startup; see {log_path.name}.")
                    try:
                        response = client.get("/readiness", timeout=2)
                    except (httpx.ConnectError, httpx.ConnectTimeout, httpx.ReadTimeout):
                        if time.monotonic() >= deadline:
                            raise RuntimeError(f"Demo {number} was not ready after 60 seconds.") from None
                        time.sleep(0.5)
                        continue
                    response.raise_for_status()
                    break
                (check_basic if number == "11" else check_toolbox)(client)
        finally:
            stop_process_tree(process)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", nargs="+", choices=list(HOSTED_DEMOS))
    parser.add_argument("--timeout", type=int, default=240)
    args = parser.parse_args()
    require(args.timeout > 0, "--timeout must be positive.")
    validate_configuration()
    (ROOT / "artifacts").mkdir(exist_ok=True)
    results = []
    for number in args.only or HOSTED_DEMOS:
        started = time.monotonic()
        print(f"Running hosted demo {number} locally on {MODEL} ...", flush=True)
        try:
            run_demo(number, args.timeout)
        except Exception as error:
            # Preserve a real failure while allowing the other independent check to run.
            result = {"demo": number, "status": "FAIL", "error": f"{type(error).__name__}: {error}"}
        else:
            result = {"demo": number, "status": "PASS"}
        result["seconds"] = round(time.monotonic() - started, 1)
        results.append(result)
        print(json.dumps(result), flush=True)
    report = {
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "model": MODEL,
        "scope": "local Responses hosts, real model and toolbox; NOT cloud deployment verification",
        "results": results,
    }
    (ROOT / "artifacts" / "readiness-hosted-local.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    raise SystemExit(0 if all(result["status"] == "PASS" for result in results) else 1)


if __name__ == "__main__":
    main()
