import unittest
from privacy import share_safe
from intelligence import CATALOG, processor_name


class PreviewTests(unittest.TestCase):
    def test_share_safe(self):
        original = {"models": [{"name": "private-model", "capabilities": ["tools"]}],
                    "cpu": {"name": "private-cpu", "architecture": "AMD64"},
                    "gpus": [{"name": "private-gpu", "vram_mib": 2048}],
                    "local_api": {"status": "reachable", "models": ["private-api"]}}
        result = share_safe(original)
        self.assertNotIn("private", str(result))
        self.assertTrue(result["share_safe"])
        self.assertEqual(result["gpus"][0]["vram_mib"], 2048)
        self.assertEqual(result["local_api"]["model_count_reported"], 1)
        self.assertEqual(original["models"][0]["name"], "private-model")

    def test_share_safe_empty(self):
        self.assertEqual(share_safe({"models": []})["models"], [])

    def test_catalog_sources(self):
        self.assertGreaterEqual(len(CATALOG), 5)
        self.assertEqual(len(set(row[0] for row in CATALOG)), len(CATALOG))
        self.assertTrue(all(row[1] > 0 and row[2].startswith("https://huggingface.co/") for row in CATALOG))

    def test_processor_name(self):
        name = processor_name()
        self.assertTrue(name is None or isinstance(name, str))
