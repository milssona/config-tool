"""Сквозные тесты командной строки."""

import os
import subprocess
import sys
from xml.etree.ElementTree import parse
from pathlib import Path

import pytest

from config_tool.cli import EXIT_ERROR, EXIT_OK, main

ARGPARSE_ERROR_CODE = 2
SRC_DIR = Path(__file__).resolve().parent.parent / "src"


def run_cli(tmp_path, source):
    """Запускает main на тексте source, возвращает (код, путь вывода)."""
    input_path = tmp_path / "in.cfg"
    output_path = tmp_path / "out.xml"
    input_path.write_text(source, encoding="utf-8")
    code = main(["-i", str(input_path), "-o", str(output_path)])
    return code, output_path


def test_success(tmp_path):
    """Корректный вход даёт код 0 и XML-файл."""
    code, output = run_cli(tmp_path, "var A := 1; { X = !(A); }")
    assert code == EXIT_OK
    root = parse(output).getroot()
    assert root.find("entry/number").text == "1"


def test_syntax_error_message(tmp_path, capsys):
    """Синтаксическая ошибка: код 1, сообщение в stderr, файла нет."""
    code, output = run_cli(tmp_path, "{ A = 1 }")
    assert code == EXIT_ERROR
    assert "Ошибка" in capsys.readouterr().err
    assert not output.exists()


def test_semantic_error_message(tmp_path, capsys):
    """Семантическая ошибка также сообщается пользователю."""
    code, _ = run_cli(tmp_path, "!(ABC)")
    assert code == EXIT_ERROR
    assert "ABC" in capsys.readouterr().err


def test_missing_input_file(tmp_path, capsys):
    """Несуществующий входной файл - понятная ошибка."""
    args = ["-i", str(tmp_path / "no.cfg"), "-o", str(tmp_path / "o.xml")]
    assert main(args) == EXIT_ERROR
    assert "ввода-вывода" in capsys.readouterr().err


def test_missing_arguments():
    """Без обязательных ключей argparse завершает работу с кодом 2."""
    with pytest.raises(SystemExit) as info:
        main([])
    assert info.value.code == ARGPARSE_ERROR_CODE


def test_module_launch(tmp_path):
    """Запуск как python -m config_tool работает."""
    input_path = tmp_path / "in.cfg"
    output_path = tmp_path / "out.xml"
    input_path.write_text("{ A = 1; }", encoding="utf-8")
    env = {**os.environ, "PYTHONPATH": str(SRC_DIR)}
    result = subprocess.run(
        [sys.executable, "-m", "config_tool",
         "-i", str(input_path), "-o", str(output_path)],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == EXIT_OK
    assert output_path.exists()
