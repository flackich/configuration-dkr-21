"""Командный интерфейс конвертера."""

import argparse
import json
from pathlib import Path
import sys

from src.translator import ConfigError, translate


def convert(input_path, output_path):
    """Прочитать конфигурацию и сохранить JSON в UTF-8."""
    text = input_path.read_text(encoding="utf-8")
    data = translate(text)
    output = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output + "\n", encoding="utf-8")


def build_parser():
    """Создать настройки аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description="Конвертер конфигурационного языка (вариант 21)"
    )
    parser.add_argument(
        "-i", "--input", type=Path, required=True,
        help="путь к входному файлу"
    )
    parser.add_argument(
        "-o", "--output", type=Path, required=True,
        help="путь к выходному JSON-файлу"
    )
    return parser


def main():
    """Запустить конвертацию; при ошибке вернуть ненулевой код."""
    args = build_parser().parse_args()
    try:
        convert(args.input, args.output)
    except (OSError, UnicodeError, ConfigError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    print(f"JSON сохранён: {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
