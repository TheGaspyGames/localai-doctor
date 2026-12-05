import json
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError
from integrations import check_local_api, validate_mcp, check_mcp_file


class IntegrationTests(unittest.TestCase):
    def test_api_models(self):
        result = check_local_api(lambda: {"data": [{"id": "example"}, {}]})
        self.assertEqual(result, {"status": "reachable", "models": ["example"]})

    def test_api_invalid(self):
        self.assertEqual(check_local_api(lambda: {"data": {}})["status"], "invalid_response")

    def test_api_auth(self):
        def fetch():
            raise HTTPError("http://127.0.0.1", 401, "auth", {}, None)
        self.assertEqual(check_local_api(fetch)["status"], "auth_required")

    def test_api_offline(self):
        def fetch():
            raise OSError("offline")
        self.assertEqual(check_local_api(fetch)["status"], "unavailable")

    def test_mcp_redaction(self):
        data = {"mcpServers": {"private-name": {"command": "secret-command",
                "args": ["secret-argument"], "env": {"KEY": "secret-token"}}}}
        result = validate_mcp(data)
        self.assertEqual(result, {"status": "checked", "servers": [{"index": 1, "issues": []}]})
        self.assertNotIn("secret", json.dumps(result))
        self.assertNotIn("private-name", json.dumps(result))

    def test_mcp_invalid_fields(self):
        result = validate_mcp({"mcpServers": {"x": {"url": "file:///private", "command": "",
                                "args": [1], "env": {"a": 1}, "headers": []}}})
        self.assertEqual(set(result["servers"][0]["issues"]), {"transport", "command", "url", "args", "env", "headers"})

    def test_mcp_http(self):
        self.assertEqual(validate_mcp({"mcpServers": {"x": {"url": "https://example.invalid/mcp"}}})["servers"][0]["issues"], [])

    def test_mcp_file_errors(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "config.json"
            self.assertEqual(check_mcp_file(path)["status"], "unreadable")
            path.write_text("{")
            self.assertEqual(check_mcp_file(path)["status"], "invalid_json")
            path.write_text("{}")
            self.assertEqual(check_mcp_file(path)["status"], "invalid_root")
            path.write_bytes(b"x" * 1_000_001)
            self.assertEqual(check_mcp_file(path)["status"], "too_large")
