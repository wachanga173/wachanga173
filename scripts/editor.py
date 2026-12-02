#!/usr/bin/env python3
"""Run the local README editor with no GitHub credentials or remote writes.

    python scripts/editor.py
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import stat
import tempfile
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import update_signals

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
UI = Path(__file__).with_name("editor.html")
CORE = Path(__file__).with_name("editor-core.js")
MAX_BODY = 1_000_000
LANGS_START = "<!-- LANGS:START -->"
LANGS_END = "<!-- LANGS:END -->"


class ConflictError(Exception):
    """The README changed after it was loaded into the editor."""


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def read_readme() -> tuple[str, str, bytes]:
    raw = README.read_bytes()
    text = raw.decode("utf-8")
    return text.replace("\r\n", "\n"), digest(raw), raw


def refresh_language_table(text: str) -> str:
    projects = update_signals.stacks(text)
    if not projects:
        raise ValueError("README.md contains no project stack lines")
    if LANGS_START not in text or LANGS_END not in text:
        raise ValueError("README.md is missing the generated language-table markers")
    body = update_signals.language_table(projects)
    return update_signals.replace_block(text, LANGS_START, LANGS_END, body)


def save_readme(text: str, expected_digest: str) -> tuple[str, str]:
    current = README.read_bytes()
    if not secrets.compare_digest(digest(current), expected_digest):
        raise ConflictError("README.md changed on disk; reload before saving")

    original = current.decode("utf-8")
    newline = "\r\n" if "\r\n" in original else "\n"
    normalized = text.replace("\r\n", "\n")
    updated = refresh_language_table(normalized)
    output = updated.replace("\n", newline).encode("utf-8")

    mode = stat.S_IMODE(README.stat().st_mode)
    temp_path: str | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="wb", prefix=".README-", suffix=".tmp", dir=ROOT, delete=False
        ) as temp:
            temp_path = temp.name
            temp.write(output)
            temp.flush()
            os.fsync(temp.fileno())
        os.chmod(temp_path, mode)
        os.replace(temp_path, README)
    finally:
        if temp_path and os.path.exists(temp_path):
            os.unlink(temp_path)

    return updated, digest(output)


def make_handler(token: str, port: int) -> type[BaseHTTPRequestHandler]:
    expected_host = f"127.0.0.1:{port}"
    expected_origin = f"http://{expected_host}"

    class LocalEditorHandler(BaseHTTPRequestHandler):
        server_version = "LocalReadmeEditor/1"
        sys_version = ""

        def log_message(self, fmt: str, *args: object) -> None:
            print(f"[editor] {fmt % args}")

        def _send(self, status: int, body: bytes, content_type: str) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self' 'unsafe-inline'; "
                "style-src 'self' 'unsafe-inline'; connect-src 'self'; "
                "img-src 'self' data:; object-src 'none'; base-uri 'none'; "
                "frame-ancestors 'none'",
            )
            self.end_headers()
            self.wfile.write(body)

        def _json(self, status: int, data: dict[str, str]) -> None:
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self._send(status, body, "application/json; charset=utf-8")

        def _allowed_request(self, write: bool = False, require_token: bool = True) -> bool:
            if not self.client_address[0] == "127.0.0.1":
                self._json(403, {"error": "local connections only"})
                return False
            if self.headers.get("Host") != expected_host:
                self._json(403, {"error": "invalid host"})
                return False
            if write and self.headers.get("Origin") != expected_origin:
                self._json(403, {"error": "same-origin requests only"})
                return False
            supplied = self.headers.get("X-Editor-Token", "")
            if require_token and not secrets.compare_digest(supplied, token):
                self._json(403, {"error": "invalid editor session"})
                return False
            return True

        def do_GET(self) -> None:
            if not self._allowed_request(
                require_token=self.path not in ("/", "/editor-core.js")
            ):
                return
            if self.path == "/":
                html = UI.read_text(encoding="utf-8")
                if "__EDITOR_TOKEN__" not in html:
                    self._json(500, {"error": "editor token placeholder is missing"})
                    return
                body = html.replace("__EDITOR_TOKEN__", token).encode("utf-8")
                self._send(200, body, "text/html; charset=utf-8")
            elif self.path == "/editor-core.js":
                self._send(200, CORE.read_bytes(), "text/javascript; charset=utf-8")
            elif self.path == "/api/readme":
                try:
                    text, sha, _ = read_readme()
                except (OSError, UnicodeDecodeError) as error:
                    self._json(500, {"error": f"cannot read README.md: {error}"})
                    return
                self._json(200, {"text": text, "sha": sha})
            else:
                self._json(404, {"error": "not found"})

        def do_PUT(self) -> None:
            if not self._allowed_request(write=True):
                return
            if self.path != "/api/readme":
                self._json(404, {"error": "not found"})
                return
            if self.headers.get_content_type() != "text/plain":
                self._json(415, {"error": "text/plain content is required"})
                return
            try:
                length = int(self.headers.get("Content-Length", ""))
            except ValueError:
                self._json(411, {"error": "valid Content-Length is required"})
                return
            if length < 0 or length > MAX_BODY:
                self._json(413, {"error": "README.md is too large to save"})
                return
            try:
                content = self.rfile.read(length).decode("utf-8")
                text, sha = save_readme(content, self.headers.get("If-Match", ""))
            except ConflictError as error:
                self._json(409, {"error": str(error)})
            except (OSError, UnicodeDecodeError, ValueError) as error:
                self._json(400, {"error": str(error)})
            else:
                self._json(200, {"text": text, "sha": sha})

    return LocalEditorHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="Edit this checkout's README in a local browser UI.")
    parser.add_argument("--no-browser", action="store_true", help="print the local URL without opening it")
    args = parser.parse_args()

    if not README.is_file():
        parser.error(f"README.md not found at {README}")

    token = secrets.token_urlsafe(32)
    server = ThreadingHTTPServer(("127.0.0.1", 0), BaseHTTPRequestHandler)
    server.RequestHandlerClass = make_handler(token, server.server_port)
    server.daemon_threads = True
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"README editor: {url}")
    print("Local only. Press Ctrl+C to stop.")
    if not args.no_browser:
        threading.Timer(0.25, webbrowser.open, args=(url,)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping README editor.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
