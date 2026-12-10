"""Тесты формирования XML."""

from xml.etree.ElementTree import fromstring

from config_tool.evaluator import Number
from config_tool.xml_writer import to_xml


def parse_xml(text):
    """Разбирает XML и тем самым проверяет его корректность."""
    return fromstring(text.encode("utf-8"))


def test_number_document():
    """Число превращается в элемент number."""
    root = parse_xml(to_xml(Number("1.5e3")))
    assert root.tag == "number"
    assert root.text == "1.5e3"


def test_dict_document():
    """Словарь превращается в dict/entry с атрибутом name."""
    root = parse_xml(to_xml({"A": Number("1"), "B": Number("2")}))
    assert root.tag == "dict"
    assert [entry.get("name") for entry in root] == ["A", "B"]
    assert root[0][0].text == "1"


def test_nested_document():
    """Вложенный словарь вкладывается в entry."""
    root = parse_xml(to_xml({"A": {"B": Number("3")}}))
    assert root.find("entry/dict/entry/number").text == "3"


def test_empty_dict():
    """Пустой словарь даёт пустой элемент dict."""
    root = parse_xml(to_xml({}))
    assert root.tag == "dict"
    assert list(root) == []


def test_xml_header():
    """Документ начинается с XML-декларации."""
    assert to_xml(Number("1")).startswith('<?xml version="1.0"')
