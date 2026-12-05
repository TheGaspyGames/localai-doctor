import unittest
from unittest.mock import patch

from doctor import diagnose


class DoctorTests(unittest.TestCase):
    def test_offline(self):
        def fetch(*args):
            raise OSError("offline")
        result = diagnose(fetch, gpu_probe=lambda: [])
        self.assertFalse(result["ollama_reachable"])
        self.assertEqual(result["models"], [])

    def test_capabilities(self):
        def fetch(path, payload=None):
            if path == "/api/tags":
                return {"models": [{"name": "test-model"}]}
            self.assertEqual(payload, {"model": "test-model"})
            return {"capabilities": ["completion", "tools"]}
        result = diagnose(fetch, gpu_probe=lambda: [])
        self.assertTrue(result["ollama_reachable"])
        self.assertEqual(result["models"][0]["capabilities"], ["completion", "tools"])

    def test_unknown_capabilities(self):
        def fetch(path, payload=None):
            return {"models": [{"name": "test"}]} if path == "/api/tags" else {}
        self.assertIsNone(diagnose(fetch, gpu_probe=lambda: [])["models"][0]["capabilities"])

    def test_invalid_model_list(self):
        self.assertFalse(diagnose(lambda *args: {"models": "bad"}, gpu_probe=lambda: [])["ollama_reachable"])

    def test_empty_models(self):
        result = diagnose(lambda *args: {"models": []}, gpu_probe=lambda: [])
        self.assertTrue(result["ollama_reachable"])
        self.assertEqual(result["models"], [])
