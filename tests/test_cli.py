"""Интеграционные тесты командной строки и примеров."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from src.translator import translate


ROOT = Path(__file__).resolve().parents[1]
SUCCESS = 0


def run_cli(source, target):
    """Вызвать конвертер как отдельный процесс."""
    return subprocess.run(
        [
            sys.executable, "-m", "src.main",
            "--input", str(source), "--output", str(target)
        ],
        cwd=ROOT, capture_output=True, text=True, check=False
    )


class CliTests(unittest.TestCase):
    """Проверка файлового ввода-вывода."""

    def test_success(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.conf"
            target = Path(folder) / "subdir" / "output.json"
            source.write_text("struct {a = 1.0}", encoding="utf-8")
            result = run_cli(source, target)
            self.assertEqual(result.returncode, SUCCESS)
            data = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(data, {"a": 1.0})

    def test_invalid_input(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "input.conf"
            target = Path(folder) / "output.json"
            source.write_text("struct {a = 1}", encoding="utf-8")
            result = run_cli(source, target)
            self.assertNotEqual(result.returncode, SUCCESS)
            self.assertIn("Синтаксическая ошибка", result.stderr)
            self.assertFalse(target.exists())

    def test_missing_input(self):
        with tempfile.TemporaryDirectory() as folder:
            result = run_cli(
                Path(folder) / "missing.conf", Path(folder) / "out.json"
            )
            self.assertNotEqual(result.returncode, SUCCESS)
            self.assertIn("Ошибка:", result.stderr)

    def test_three_examples(self):
        expected = {
            "server": {
                "port": 8080.0, "timeout": 30.0,
                "limits": {"memory_mb": 512.0, "connections": 100.0}
            },
            "weather": {
                "interval_minutes": 5.0,
                "temperature": {"min": -20.0, "max": 40.0},
                "humidity": {"threshold": 75.5}
            },
            "shop": {
                "catalog": {
                    "discount_percent": 10.0, "tax_percent": 20.0
                },
                "delivery": {"price": 350.0, "free_from": 5000.0}
            }
        }
        for name, data in expected.items():
            with self.subTest(name=name):
                source = ROOT / "examples" / f"{name}.conf"
                self.assertEqual(
                    translate(source.read_text(encoding="utf-8")), data
                )
