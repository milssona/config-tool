"""Тесты синтаксического разбора."""

import pytest

from config_tool.errors import ConfigError
from config_tool.parser import parse

ERROR_LINE = 3

VALID_NUMBERS = [
    "0", "42", "-7", "3.14", "-3.14", "5.", "-5.", ".5", "-.5",
    "1e3", "1E3", "1e+3", "1e-3", "2.5e10", ".5e-2", "5.E2",
]

INVALID_SOURCES = [
    "",
    "var A := 1;",
    "{ a = 1; }",
    "{ A = 1 }",
    "{ A = 1;",
    "{ A 1; }",
    "var A := 1 2",
    "var a := 1; 2",
    "!(a)",
    "!A",
    "1 2",
    "+5",
    "1e",
    "{ A = ; }",
]


@pytest.mark.parametrize("number", VALID_NUMBERS)
def test_number_forms(number):
    """Все формы чисел из регулярного выражения принимаются."""
    assert parse(number) is not None


def test_empty_dict():
    """Пустой словарь допустим."""
    assert parse("{}") is not None


def test_nested_dicts():
    """Словари вкладываются друг в друга."""
    assert parse("{ A = { B = { C = 1; }; }; D = 2; }") is not None


def test_declaration_and_reference():
    """Объявление константы и обращение к ней."""
    assert parse("var A := 1; var B := !(A); !(B)") is not None


def test_whitespace_is_free():
    """Пробелы и переводы строк не значимы."""
    assert parse("var\nA\t:=\n1 ;\n{\nB=!( A );\n}") is not None


@pytest.mark.parametrize("source", INVALID_SOURCES)
def test_syntax_errors(source):
    """Некорректный текст приводит к ConfigError."""
    with pytest.raises(ConfigError):
        parse(source)


def test_error_has_position():
    """Ошибка содержит номер строки и столбца."""
    with pytest.raises(ConfigError) as info:
        parse("{\n  A = 1\n}")
    assert info.value.line == ERROR_LINE
    assert f"строка {ERROR_LINE}" in str(info.value)
