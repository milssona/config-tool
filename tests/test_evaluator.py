"""Тесты вычисления констант."""

import pytest

from config_tool.errors import ConfigError
from config_tool.evaluator import Number, evaluate
from config_tool.parser import parse

ERROR_LINE = 2


def calc(text):
    """Разбирает и вычисляет текст."""
    return evaluate(parse(text))


def test_plain_number():
    """Число хранится в исходной записи."""
    assert calc("-1.50e3") == Number("-1.50e3")


def test_dict_keeps_order():
    """Порядок ключей словаря сохраняется."""
    result = calc("{ B = 1; A = 2; C = 3; }")
    assert list(result) == ["B", "A", "C"]


def test_nested_dict():
    """Вложенные словари вычисляются рекурсивно."""
    result = calc("{ A = { B = 1; }; }")
    assert result == {"A": {"B": Number("1")}}


def test_constant_at_top_level():
    """Константа может быть значением верхнего уровня."""
    assert calc("var X := 5; !(X)") == Number("5")


def test_constant_in_dict():
    """Константа подставляется внутрь словаря."""
    assert calc("var X := 5; { A = !(X); }") == {"A": Number("5")}


def test_constant_is_dict():
    """Константа может хранить словарь целиком."""
    text = "var D := { K = 1; }; { A = !(D); B = !(D); }"
    expected = {"A": {"K": Number("1")}, "B": {"K": Number("1")}}
    assert calc(text) == expected


def test_constant_uses_constant():
    """Константа может ссылаться на ранее объявленную."""
    assert calc("var A := 1; var B := !(A); !(B)") == Number("1")


def test_reference_in_deep_dict():
    """Ссылка работает на любой глубине вложенности."""
    text = "var X := 7; { A = { B = { C = !(X); }; }; }"
    assert calc(text) == {"A": {"B": {"C": Number("7")}}}


def test_key_and_constant_names_differ():
    """Имя ключа словаря не конфликтует с именем константы."""
    result = calc("var A := 1; { A = 2; B = !(A); }")
    assert result == {"A": Number("2"), "B": Number("1")}


def test_undefined_constant():
    """Обращение к необъявленной константе - ошибка."""
    with pytest.raises(ConfigError, match="не объявлена"):
        calc("!(X)")


def test_use_before_declaration():
    """Использование константы до объявления - ошибка."""
    with pytest.raises(ConfigError):
        calc("var A := !(B); var B := 1; !(A)")


def test_redeclaration():
    """Повторное объявление константы - ошибка."""
    with pytest.raises(ConfigError, match="уже объявлена"):
        calc("var A := 1; var A := 2; !(A)")


def test_duplicate_key():
    """Повторный ключ словаря - ошибка."""
    with pytest.raises(ConfigError, match="Повторный ключ"):
        calc("{ A = 1; A = 2; }")


def test_semantic_error_has_position():
    """Семантическая ошибка тоже содержит строку."""
    with pytest.raises(ConfigError) as info:
        calc("{\n  A = !(ZZZ);\n}")
    assert info.value.line == ERROR_LINE
