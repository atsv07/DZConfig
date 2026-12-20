import argparse
import sys

import yaml

from errors import ConfigError
from evaluator import evaluate
from lexer import Lexer
from parser import Parser


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="config21",
        description="Конфигурационный язык (вариант 21): stdin -> YAML-файл.",
    )
    parser.add_argument("-o", "--output", required=True, metavar="ФАЙЛ",
                        help="путь к выходному YAML-файлу")
    args = parser.parse_args(argv)

    try:
        sys.stdin.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    text = sys.stdin.read()

    try:
        tokens = Lexer(text).tokenize()
        program = Parser(tokens).parse_program()
        data = evaluate(program)
        output = yaml.dump(data, allow_unicode=True,
                           default_flow_style=False, sort_keys=False)
    except ConfigError as error:
        print(f"config21: ошибка: {error}", file=sys.stderr)
        return 1

    try:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(output)
    except OSError as error:
        print(f"config21: ошибка записи файла: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())