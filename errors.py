class ConfigError(Exception):
    """Синтаксическая ошибка с позицией (строка, столбец) в исходном тексте."""

    def __init__(self, message: str, line: int, col: int) -> None:
        super().__init__(f"{message} (строка {line}, столбец {col})")
        self.message = message
        self.line = line
        self.col = col