"""Синтаксический разбор с помощью библиотеки lark."""

from lark import Lark
from lark.exceptions import UnexpectedInput

from config_tool.errors import ConfigError

GRAMMAR = r"""
start: declaration* value

declaration: "var" NAME ":=" value ";"

value: number | dict | reference

number: NUMBER
dict: "{" entry* "}"
entry: NAME "=" value ";"
reference: "!" "(" NAME ")"

NAME: /[A-Z]+/
NUMBER: /-?(\d+\.\d*|\.\d+|\d+)([eE][-+]?\d+)?/

%ignore /\s+/
"""

_PARSER = Lark(GRAMMAR, parser="lalr", propagate_positions=True)


def parse(text):
    """Разбирает текст; при ошибке бросает ConfigError."""
    try:
        return _PARSER.parse(text)
    except UnexpectedInput as error:
        raise ConfigError(
            "Синтаксическая ошибка", error.line, error.column
        ) from error
