"""Тесты на примерах конфигураций из папки examples."""

from xml.etree.ElementTree import parse, tostring
from pathlib import Path

import pytest

from config_tool.cli import EXIT_OK, main

EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"
EXAMPLE_FILES = sorted(EXAMPLES_DIR.glob("*.cfg"))
EXPECTED_EXAMPLES = 3


def translate_example(tmp_path, name):
    """Транслирует пример и возвращает корень XML."""
    output = tmp_path / "out.xml"
    source = EXAMPLES_DIR / name
    assert main(["-i", str(source), "-o", str(output)]) == EXIT_OK
    return parse(output).getroot()


def test_examples_exist():
    """В папке examples лежат три примера."""
    assert len(EXAMPLE_FILES) == EXPECTED_EXAMPLES


@pytest.mark.parametrize("path", EXAMPLE_FILES, ids=lambda p: p.name)
def test_example_translates(tmp_path, path):
    """Каждый пример транслируется в корректный XML."""
    root = translate_example(tmp_path, path.name)
    assert root.tag == "dict"


def test_webserver_constants(tmp_path):
    """Константы подставлены в оба места: основной и резервный сервер."""
    root = translate_example(tmp_path, "webserver.cfg")
    xpath = "entry[@name='{}']/dict/entry[@name='LIMITS']/dict"
    main_limits = root.find(xpath.format("SERVER"))
    backup_limits = root.find(xpath.format("BACKUP"))
    assert tostring(main_limits) == tostring(backup_limits)


def test_planet_number_forms(tmp_path):
    """Разные формы чисел сохраняются в исходной записи."""
    root = translate_example(tmp_path, "planet.cfg")
    xpath = "entry[@name='EARTH']/dict/entry[@name='ORBIT']/dict"
    orbit = root.find(xpath)
    values = [entry.find("number").text for entry in orbit]
    assert values == ["365.25", ".0167", "-23.44"]


def test_greenhouse_dict_constants(tmp_path):
    """Константы-словари подставляются во вложенный словарь."""
    root = translate_example(tmp_path, "greenhouse.cfg")
    xpath = "entry[@name='MODES']/dict/entry[@name='NIGHT']"
    night = root.find(xpath + "/dict/entry[@name='HUMIDITY']/number")
    assert night.text == "85.5"
