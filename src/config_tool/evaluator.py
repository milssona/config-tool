"""Вычисление констант на этапе трансляции."""

from dataclasses import dataclass

from config_tool.errors import ConfigError


@dataclass(frozen=True)
class Number:
    """Число в исходной записи (чтобы 2.5e3 не менялось на 2500.0)."""

    text: str


def _eval_number(node, constants):
    """Вычисляет узел number."""
    return Number(str(node.children[0]))


def _eval_dict(node, constants):
    """Вычисляет словарь; ключи должны быть уникальны."""
    result = {}
    for entry in node.children:
        name_token, value_node = entry.children
        name = str(name_token)
        if name in result:
            raise ConfigError(
                f"Повторный ключ словаря: {name}",
                name_token.line,
                name_token.column,
            )
        result[name] = eval_value(value_node, constants)
    return result


def _eval_reference(node, constants):
    """Подставляет значение константы."""
    name_token = node.children[0]
    name = str(name_token)
    if name not in constants:
        raise ConfigError(
            f"Константа не объявлена: {name}",
            name_token.line,
            name_token.column,
        )
    return constants[name]


_HANDLERS = {
    "number": _eval_number,
    "dict": _eval_dict,
    "reference": _eval_reference,
}


def eval_value(node, constants):
    """Вычисляет узел value через обработчик по типу вложенного узла."""
    inner = node.children[0]
    return _HANDLERS[inner.data](inner, constants)


def _declare(declaration, constants):
    """Обрабатывает одно объявление: var ИМЯ := значение;"""
    name_token, value_node = declaration.children
    name = str(name_token)
    if name in constants:
        raise ConfigError(
            f"Константа уже объявлена: {name}",
            name_token.line,
            name_token.column,
        )
    constants[name] = eval_value(value_node, constants)


def evaluate(tree):
    """Вычисляет весь документ и возвращает итоговое значение."""
    constants = {}
    *declarations, root = tree.children
    for declaration in declarations:
        _declare(declaration, constants)
    return eval_value(root, constants)
