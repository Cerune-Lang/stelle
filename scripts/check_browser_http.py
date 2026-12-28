#!/usr/bin/env python3
"""Smoke-test the actual local HTTP server with a Cerune child process."""
import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path
import subprocess
import sys
from queue import Empty, Queue
from threading import Thread
from urllib import request

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--binary", default="cerune")
    args = parser.parse_args()
    binary = str(Path(args.binary).resolve()) if Path(args.binary).is_file() else args.binary
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "browser" / "server.py"), "--binary", binary, "--port", "0"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        cwd=ROOT,
    )
    try:
        # A local ephemeral port avoids collisions with developers' servers.
        # The first line is emitted as soon as the HTTP server starts.
        # Windows select() accepts sockets only. Read the pipe on a bounded wait.
        startup = Queue()
        Thread(target=lambda: startup.put(proc.stdout.readline()), daemon=True).start()
        try:
            line = startup.get(timeout=15).strip()
        except Empty:
            raise AssertionError("HTTP server did not announce an address") from None
        assert line.startswith("Stelle: http://127.0.0.1:"), line
        base = line.removeprefix("Stelle: ").rstrip("/")
        with request.urlopen(base + "/", timeout=5) as reply:
            assert reply.status == 200
            page = reply.read()
            assert b'<canvas id="map"' in page
            assert b'id="title-screen"' in page
            assert b'id="title-start"' in page
            assert b'id="title-options"' in page
        with request.urlopen(base + "/game.js", timeout=5) as reply:
            assert reply.status == 200
            assert b"render(state)" in reply.read()
        for name in ("hero", "lyuna", "hero-boy", "hero-girl"):
            with request.urlopen(base + "/assets/" + name + ".svg", timeout=5) as reply:
                assert reply.status == 200
                assert reply.headers.get_content_type() == "image/svg+xml"
                sprite = ET.fromstring(reply.read())
                assert sprite.attrib.get("viewBox") == ("0 0 256 320" if name.startswith("hero-") else "0 0 128 160")
        with request.urlopen(base + "/api/state", timeout=5) as reply:
            before = json.load(reply)
        assert before["event"] == "start"
        assert before["tiles"][1][1] == "@" and before["underfoot"] == "."
        assert before["px"] == 1500 and before["py"] == 1500
        assert before["facing"] == 2

        def send(key):
            req = request.Request(base + "/api/action", data=json.dumps({"key": key}).encode(),
                                  headers={"Content-Type": "application/json"}, method="POST")
            with request.urlopen(req, timeout=5) as reply:
                return json.load(reply)

        after = send("e")
        assert after["event"] == "met_lyuna" and len(after["tiles"]) == 6, after
        for _ in range(20):
            after = send("s")
        assert after["tiles"][3][1] == "@" and after["underfoot"] == "*", after
        taken = send("e")
        assert taken["event"] == "found_shard" and taken["underfoot"] == ".", taken
        assert send("r") == before
        print("PASS browser HTTP: HTML, JS, sprites, initial state, shard underfoot and restart")
    finally:
        proc.terminate()
        try:
            proc.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()


if __name__ == "__main__":
    main()
