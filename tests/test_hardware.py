import tempfile
import unittest
from pathlib import Path
from hardware import detect_gpus, parse_nvidia, model_tier


class HardwareTests(unittest.TestCase):
    def test_nvidia_multiple(self):
        cards = parse_nvidia("GPU A, 2048\nGPU B, 12288\nGPU C, N/A")
        self.assertEqual([c["vram_mib"] for c in cards], [2048, 12288, None])

    def test_windows_without_nvidia(self):
        def run(args):
            return '[{"Name":"AMD Radeon"},{"Name":"Intel Graphics"}]' if args[0] == "powershell.exe" else None
        cards = detect_gpus("Windows", run, dxgi_probe=lambda: [])
        self.assertEqual(len(cards), 2)
        self.assertIsNone(cards[0]["vram_mib"])

    def test_linux_drm(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            device = root / "card0/device"
            device.mkdir(parents=True)
            (device / "vendor").write_text("0x1002")
            (device / "mem_info_vram_total").write_text(str(8 * 1024**3))
            cards = detect_gpus("Linux", lambda args: None, root)
            self.assertEqual(cards[0]["vram_mib"], 8192)

    def test_mac_unified_memory_unknown(self):
        def run(args):
            return '{"SPDisplaysDataType":[{"sppci_model":"Apple GPU"}]}' if args[0] == "system_profiler" else None
        self.assertIsNone(detect_gpus("Darwin", run)[0]["vram_mib"])

    def test_no_tools(self):
        self.assertEqual(detect_gpus("Windows", lambda args: None, dxgi_probe=lambda: []), [])

    def test_tier_boundaries(self):
        self.assertEqual(model_tier(3.99), "insufficient_headroom")
        self.assertEqual(model_tier(4), "1-3B")
        self.assertEqual(model_tier(8), "3-7B")
        self.assertEqual(model_tier(16), "7-13B")
