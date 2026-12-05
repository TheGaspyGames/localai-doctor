import io
import unittest
from rich.console import Console
from doctor import diagnose
from display import render_report


class DisplayTests(unittest.TestCase):
    def test_spanish_without_ollama(self):
        def fetch(*args):
            raise OSError("offline")
        report = diagnose(fetch, gpu_probe=lambda: [])
        output = io.StringIO()
        render_report(report, "es", Console(file=output, width=120, color_system=None))
        self.assertIn("Ollama es opcional", output.getvalue())
        self.assertIn("No se identificó una GPU", output.getvalue())

    def test_english_without_ollama(self):
        def fetch(*args):
            raise OSError("offline")
        output = io.StringIO()
        render_report(diagnose(fetch, gpu_probe=lambda: []), "en", Console(file=output, width=120, color_system=None))
        self.assertIn("Ollama is optional", output.getvalue())
