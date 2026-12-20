from dataclasses import dataclass
from typing import Any

from errors import ConfigError

NUMBER = "NUMBER"
STRING = "STRING"
NAME = "NAME"
ARRAY = "ARRAY"
DEF = "DEF"
LPAREN = "LPAREN"
RPAREN = "RPAREN"
LBRACE = "LBRACE"
RBRACE = "RBRACE"
COMMA = "COMMA"
PLUS = "PLUS"
MINUS = "MINUS"
MIN = "MIN"
EOF = "EOF"

@dataclass(frozen=True)
class Token:
    kind: str
    value: Any
    line: int
    col: int

class Lexer:
    """Разбивает текст на токены, пропуская пробелы и комментарии #[ ... ]#."""

    def __init__(self, text: str) -> None:
        self.text = text
        self.pos = 0
        self.line = 1
        self.col = 1

    def tokenize(self) -> list[Token]:
        tokens: list[Token] = []
        while True:
            self._skip_spaces_and_comments()
            token = self._next_token()
            tokens.append(token)
            if token.kind == EOF:
                return tokens

    def _peek(self, offset: int = 0) -> str:
        index = self.pos + offset
        return self.text[index] if index < len(self.text) else ""

    def _advance(self) -> str:
        char = self.text[self.pos]
        self.pos += 1
        if char == "\n":
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return char

    def _error(self, message: str, line: int | None = None,
               col: int | None = None) -> None:
        raise ConfigError(message, line or self.line, col or self.col)

    def _skip_spaces_and_comments(self) -> None:
        while True:
            char = self._peek()
            if char in (" ", "\t", "\r", "\n"):
                self._advance()
            elif char == "#":
                if self._peek(1) != "[":
                    self._error("ожидалось '#[' для открытия комментария")
                line, col = self.line, self.col
                self._advance()
                self._advance()
                while True:
                    if self._peek() == "":
                        self._error("незакрытый комментарий '#[ ... ]#'",
                                    line, col)
                    if self._peek() == "]" and self._peek(1) == "#":
                        self._advance()
                        self._advance()
                        break
                    self._advance()
            else:
                return

    def _next_token(self) -> Token:
        char = self._peek()
        if char == "":
            return Token(EOF, None, self.line, self.col)
        line, col = self.line, self.col

        if char in "+-" and self._peek(1).isdigit():
            return self._read_number(line, col)
        if char.isdigit():
            return self._read_number(line, col)
        if char == "'":
            return self._read_string(line, col)
        if "A" <= char <= "Z":
            name = ""
            while "A" <= self._peek() <= "Z":
                name += self._advance()
            return Token(NAME, name, line, col)
        if "a" <= char <= "z":
            word = ""
            while "a" <= self._peek() <= "z":
                word += self._advance()
            if word == "array":
                return Token(ARRAY, word, line, col)
            if word == "def":
                return Token(DEF, word, line, col)
            if word == "min":
                if self._peek() != "(" or self._peek(1) != ")":
                    self._error("функция задаётся как 'min()'", line, col)
                self._advance()  # '('
                self._advance()  # ')'
                return Token(MIN, "min()", line, col)
            self._error(f"неизвестное служебное слово '{word}' (служебные "
                        "слова: array, def, min(); имена констант — только "
                        "заглавные латинские буквы)", line, col)

        self._advance()
        if char == "(":
            return Token(LPAREN, char, line, col)
        if char == ")":
            return Token(RPAREN, char, line, col)
        if char == "^":
            if self._peek() != "{":
                self._error("после '^' ожидался символ '{'", line, col)
            self._advance()
            return Token(LBRACE, "^{", line, col)
        if char == "}":
            return Token(RBRACE, char, line, col)
        if char == ",":
            return Token(COMMA, char, line, col)
        if char == "+":
            return Token(PLUS, char, line, col)
        if char == "-":
            return Token(MINUS, char, line, col)
        self._error(f"недопустимый символ '{char}'", line, col)

    def _read_number(self, line: int, col: int) -> Token:
        sign = ""
        if self._peek() in "+-":
            sign = self._advance()
        if self._peek() == "0":
            self._advance()
            if self._peek().isdigit():
                self._error("число не может иметь ведущий ноль", line, col)
            return Token(NUMBER, int(sign + "0"), line, col)
        digits = ""
        while self._peek().isdigit():
            digits += self._advance()
        return Token(NUMBER, int(sign + digits), line, col)

    def _read_string(self, line: int, col: int) -> Token:
        self._advance()
        parts: list[str] = []
        while True:
            char = self._peek()
            if char == "" or char == "\n":
                self._error("незакрытая строка", line, col)
            if char == "'":
                if self._peek(1) == "'":
                    parts.append("'")
                    self._advance()
                    self._advance()
                    continue
                self._advance()
                return Token(STRING, "".join(parts), line, col)
            parts.append(self._advance())