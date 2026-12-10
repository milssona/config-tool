"""Преобразование вычисленного значения в XML."""

from xml.etree.ElementTree import Element, SubElement, indent, tostring

from config_tool.evaluator import Number

XML_HEADER = '<?xml version="1.0" encoding="UTF-8"?>\n'


def build_element(value):
    """Число -> <number>, словарь -> <dict> из <entry name=...>."""
    if isinstance(value, Number):
        element = Element("number")
        element.text = value.text
        return element
    element = Element("dict")
    for name, item in value.items():
        entry = SubElement(element, "entry", {"name": name})
        entry.append(build_element(item))
    return element


def to_xml(value):
    """Возвращает XML-документ (строку) с отступами."""
    root = build_element(value)
    indent(root, space="  ")
    return XML_HEADER + tostring(root, encoding="unicode") + "\n"
