#!/usr/bin/env python3
"""Integration tests for the localhost README editor."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import editor


class LocalEditorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.readme_path = Path(self.temp_dir.name) / "README.md"
        self.original_readme = editor.README
        self.readme_path.write_bytes(self.original_readme.read_bytes())
        editor.README = self.readme_path

        self.token = "integration-test-token"
        self.server = ThreadingHTTPServer(
            ("127.0.0.1", 0), BaseHTTPRequestHandler
        )
        self.server.RequestHandlerClass = editor.make_handler(
            self.token, self.server.server_port
        )
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        editor.README = self.original_readme
        self.temp_dir.cleanup()

    def request(
        self,
        path: str,
        method: str = "GET",
        headers: dict[str, str] | None = None,
        body: bytes | None = None,
    ) -> tuple[int, bytes]:
        request = urllib.request.Request(
            self.base + path, method=method, headers=headers or {}, data=body
        )
        try:
            with urllib.request.urlopen(request) as response:
                return response.status, response.read()
        except urllib.error.HTTPError as error:
            body = error.read()
            error.close()
            return error.code, body

    def test_serves_browser_ui_but_protects_readme_api(self) -> None:
        status, page = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn(self.token.encode("ascii"), page)
        self.assertNotIn(b"__EDITOR_TOKEN__", page)

        status, core = self.request("/editor-core.js")
        self.assertEqual(status, 200)
        self.assertIn(b"ProfileCore", core)

        status, _ = self.request("/api/readme")
        self.assertEqual(status, 403)

    def test_saves_locally_and_recomputes_the_language_table(self) -> None:
        status, response = self.request(
            "/api/readme", headers={"X-Editor-Token": self.token}
        )
        self.assertEqual(status, 200)
        original = json.loads(response)
        first_stack = next(
            line for line in original["text"].splitlines() if line.startswith("> `")
        )
        updated_text = original["text"].replace(
            first_stack,
            first_stack.replace(" —", " `EditorTestTechnology` —", 1),
            1,
        )
        headers = {
            "X-Editor-Token": self.token,
            "Origin": self.base,
            "If-Match": original["sha"],
            "Content-Type": "text/plain;charset=utf-8",
        }

        status, response = self.request(
            "/api/readme", "PUT", headers, updated_text.encode("utf-8")
        )

        self.assertEqual(status, 200)
        saved = json.loads(response)
        self.assertIn("| EditorTestTechnology | 1 |", saved["text"])
        projects = editor.update_signals.stacks(updated_text)
        mentions = sum(count for _, count in editor.update_signals.tally(projects))
        self.assertIn(
            f"{mentions} named mentions across {len(projects)} projects",
            saved["text"],
        )
        actual = self.readme_path.read_bytes().decode("utf-8").replace("\r\n", "\n")
        self.assertEqual(actual, saved["text"])

    def test_rejects_unauthorized_cross_origin_and_stale_writes(self) -> None:
        status, response = self.request(
            "/api/readme", headers={"X-Editor-Token": self.token}
        )
        self.assertEqual(status, 200)
        original = json.loads(response)
        body = original["text"].encode("utf-8")
        base_headers = {
            "Content-Type": "text/plain",
            "If-Match": original["sha"],
        }

        status, _ = self.request("/api/readme", "PUT", base_headers, body)
        self.assertEqual(status, 403)

        status, _ = self.request(
            "/api/readme",
            "PUT",
            dict(base_headers, **{
                "X-Editor-Token": self.token,
                "Origin": "http://example.invalid",
            }),
            body,
        )
        self.assertEqual(status, 403)

        status, _ = self.request(
            "/api/readme",
            "PUT",
            dict(base_headers, **{
                "X-Editor-Token": self.token,
                "Origin": self.base,
                "If-Match": "stale",
            }),
            body,
        )
        self.assertEqual(status, 409)
        self.assertEqual(self.readme_path.read_bytes(), self.original_readme.read_bytes())


if __name__ == "__main__":
    unittest.main()
