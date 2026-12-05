import unittest
from dxgi import windows_adapters
from hardware import detect_gpus
from intelligence import estimate_weights_gib, model_estimates, readiness, cpu_info


class IntelligenceTests(unittest.TestCase):
    def test_weight_math(self):
        self.assertAlmostEqual(estimate_weights_gib(1, 4), 500_000_000 / 1024**3)

    def test_invalid_estimates(self):
        for params, bits in [(0, 4), (-1, 8), (float("nan"), 4), (1, 3)]:
            with self.assertRaises(ValueError):
                estimate_weights_gib(params, bits)

    def test_precision_and_budget(self):
        low = model_estimates(5, 4)
        high = model_estimates(5, 16)
        self.assertTrue(low[0]["ram_budget_met"])
        self.assertGreater(high[-1]["planning_budget_gib"], low[-1]["planning_budget_gib"])
        self.assertFalse(high[-1]["ram_budget_met"])

    def test_readiness_boundaries(self):
        self.assertEqual(readiness(3.99)["level"], "limited")
        self.assertEqual(readiness(4)["level"], "small_models")
        self.assertEqual(readiness(8)["level"], "moderate")
        self.assertEqual(readiness(16)["level"], "more_headroom")

    def test_dxgi_preferred(self):
        cards = [{"name": "AMD test", "vram_mib": 512, "shared_system_mib": 4096, "source": "DXGI"}]
        def forbidden(args):
            self.fail("DXGI result should avoid duplicate probes")
        self.assertEqual(detect_gpus("Windows", forbidden, dxgi_probe=lambda: cards), cards)

    def test_cpu_schema(self):
        info = cpu_info()
        self.assertIn("architecture", info)
        self.assertEqual(set(info["instructions"]), {"avx", "avx2"})

    def test_native_probe_returns_list(self):
        self.assertIsInstance(windows_adapters(), list)
