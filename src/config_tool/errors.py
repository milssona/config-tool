"""Исключения транслятора."""


class ConfigError(Exception):
    """Ошибка конфигурации с необязательной позицией в тексте."""

    def __init__(self, message, line=None, column=None):
        """Сохраняет сообщение и позицию."""
        self.message = message
        self.line = line
        self.column = column
        if line is None:
            text = message
        else:
            text = f"{message} (строка {line}, столбец {column})"
        super().__init__(text)
