#!/usr/bin/env python3
"""End-to-end check against a real Data Boar with its API key enabled.

Usage: python lab/e2e_real_boar.py /path/to/data-boar
Scans two synthetic files in a temporary directory. The checkout is only read.
"""

import asyncio
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
from mcp.client import Client

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from server import make_server  # noqa: E402


async def call(tool, **args):
    async with Client(make_server()) as client:
        result = await client.call_tool(tool, args)
    return result.is_error, result.content[0].text


def check(name, ok):
    print("PASS" if ok else "FAIL", name)
    if not ok:
        raise SystemExit(1)


def main():
    repo = Path(sys.argv[1]).resolve()
    boar = [str(repo / ".venv/bin/python"), str(repo / "main.py"), "--config", "config.json"]
    key = secrets.token_urlsafe(32)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    with tempfile.TemporaryDirectory() as tmp:
        corpus = Path(tmp, "corpus")
        corpus.mkdir()
        (corpus / "a.txt").write_text("Cliente CPF: 529.982.247-25 email: teste@example.com\n")
        (corpus / "b.csv").write_text("nome,cpf,email\nTeste,111.444.777-35,lab@example.com\n")
        Path(tmp, "config.json").write_text(json.dumps({
            "targets": [{"name": "lab", "type": "filesystem", "path": str(corpus)}],
            "file_scan": {"extensions": [".txt", ".csv"], "recursive": True},
            "report": {"output_dir": tmp},
            "sqlite_path": str(Path(tmp, "audit.db")),
            "api": {"host": "127.0.0.1", "port": port, "require_api_key": True,
                    "api_key_from_env": "LAB_BOAR_KEY"},
        }))
        env = os.environ | {"LAB_BOAR_KEY": key, "PYTHONDONTWRITEBYTECODE": "1"}
        scan = subprocess.run(boar, cwd=tmp, env=env, capture_output=True, text=True, timeout=180)
        if scan.returncode:
            raise SystemExit(f"scan failed: {scan.stderr[-1500:]}")
        with open(Path(tmp, "web.log"), "w") as log:
            web = subprocess.Popen([*boar, "--web", "--allow-insecure-http"], cwd=tmp, env=env,
                                   stdout=log, stderr=log)
        try:
            url = f"http://127.0.0.1:{port}"
            for _ in range(60):
                try:
                    if httpx.get(f"{url}/health", timeout=1).status_code == 200:
                        break
                except httpx.HTTPError:
                    pass
                if web.poll() is not None:
                    break
                time.sleep(0.5)
            else:
                web.terminate()
            if web.poll() is not None:
                raise SystemExit(Path(tmp, "web.log").read_text()[-1500:])

            os.environ.update(BOAR_BASE_URL=url, BOAR_ALLOWED_SESSIONS="*")
            os.environ.pop("BOAR_API_KEY", None)
            check("no key is rejected", asyncio.run(call("get_scan_status"))[0])
            os.environ["BOAR_API_KEY"] = "wrong"
            check("wrong key is rejected", asyncio.run(call("get_scan_status"))[0])
            os.environ["BOAR_API_KEY"] = key
            error, text = asyncio.run(call("get_findings_summary"))
            check("right key reads the summary", not error and json.loads(text)["count"] > 0)
            check("no raw values or file names", not any(
                v in text for v in ("529.982", "example.com", "a.txt", "b.csv")))
            os.environ["BOAR_ALLOWED_SESSIONS"] = json.loads(text)["session_id"]
            check("session in scope", not asyncio.run(call("get_findings_summary"))[0])
            os.environ["BOAR_ALLOWED_SESSIONS"] = "another"
            check("session out of scope is denied", asyncio.run(call("get_findings_summary"))[0])
        finally:
            web.terminate()
            web.wait(timeout=20)


if __name__ == "__main__":
    main()
