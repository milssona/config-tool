"""Интерфейс командной строки."""

import argparse
import sys

from config_tool.errors import ConfigError
from config_tool.evaluator import evaluate
from config_tool.parser import parse
from config_tool.xml_writer import to_xml

EXIT_OK = 0
EXIT_ERROR = 1


def build_arg_parser():
    """Создаёт разбор аргументов командной строки."""
    arg_parser = argparse.ArgumentParser(
        prog="config_tool",
        description="Перевод учебного конфигурационного языка в XML.",
    )
    arg_parser.add_argument(
        "-i", "--input", required=True, help="путь к входному файлу"
    )
    arg_parser.add_argument(
        "-o", "--output", required=True, help="путь к выходному XML-файлу"
    )
    return arg_parser


def translate(text):
    """Переводит текст конфигурации в текст XML."""
    return to_xml(evaluate(parse(text)))


def run(input_path, output_path):
    """Читает входной файл, транслирует и пишет результат в файл."""
    with open(input_path, encoding="utf-8") as source:
        text = source.read()
    xml_text = translate(text)
    with open(output_path, "w", encoding="utf-8") as target:
        target.write(xml_text)


def main(argv=None):
    """Точка входа: возвращает код завершения процесса."""
    args = build_arg_parser().parse_args(argv)
    try:
        run(args.input, args.output)
    except ConfigError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return EXIT_ERROR
    except OSError as error:
        print(f"Ошибка ввода-вывода: {error}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_OK
