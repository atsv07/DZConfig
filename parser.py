from dataclasses import dataclass
from typing import Any

from errors import ConfigError
from lexer import (ARRAY, COMMA, DEF, EOF, LBRACE, LPAREN, MIN, MINUS, NAME,
                   NUMBER, PLUS, RBRACE, RPAREN, STRING, Token)


@dataclass(frozen=True)
class Num:
    value: int
    line: int
    col: int


@dataclass(frozen=True)
class Str:
    value: str
    line: int
    col: int


@dataclass(frozen=True)
class Array:
    items: list
    line: int
    col: int


@dataclass(frozen=True)
class Ref:
    name: str
    line: int
    col: int


@dataclass(frozen=True)
class Op:
    op: str
    line: int
    col: int


@dataclass(frozen=True)
class Expr:
    items: list
    line: int
    col: int


@dataclass(frozen=True)
class Def:
    name: str
    value: Any


class Parser:
    """Разбирает поток токенов в список объявлений (Def)."""

    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.index = 0

    def _peek(self) -> Token:
        return self.tokens[self.index]

    def _next(self) -> Token:
        token = self.tokens[self.index]
        self.index += 1
        return token

    def _error(self, message: str, token: Token | None = None) -> None:
        token = token or self._peek()
        raise ConfigError(message, token.line, token.col)

    def parse_program(self) -> list[Def]:
        defs: list[Def] = []
        seen: set[str] = set()
        while self._peek().kind != EOF:
            open_token = self._next()
            if open_token.kind != LPAREN:
                self._error("ожидалось объявление '(def ИМЯ значение)'",
                            open_token)
            token = self._next()
            if token.kind != DEF:
                self._error("ожидалось 'def' после '('", token)
            name_token = self._next()
            if name_token.kind != NAME:
                self._error(
                    "ожидалось имя константы (только заглавные латинские "
                    f"буквы), найдено '{name_token.value}'", name_token)
            if name_token.value in seen:
                self._error(f"константа '{name_token.value}' определена "
                            "дважды", name_token)
            seen.add(name_token.value)
            value = self.parse_value()
            close = self._next()
            if close.kind != RPAREN:
                self._error("ожидалась ')' в конце объявления", close)
            defs.append(Def(name_token.value, value))
        return defs

    def parse_value(self):
        token = self._peek()
        if token.kind == NUMBER:
            self._next()
            return Num(token.value, token.line, token.col)
        if token.kind == STRING:
            self._next()
            return Str(token.value, token.line, token.col)
        if token.kind == ARRAY:
            return self.parse_array()
        if token.kind == LBRACE:
            return self.parse_expr()
        self._error("ожидалось значение: число, строка, array(...) или ^{...}",
                    token)

    def parse_array(self) -> Array:
        array_token = self._next()  # ARRAY
        open_token = self._next()
        if open_token.kind != LPAREN:
            self._error("после 'array' ожидалась '('", open_token)
        items = [self.parse_value()]
        while self._peek().kind == COMMA:
            self._next()
            items.append(self.parse_value())
        close = self._next()
        if close.kind != RPAREN:
            self._error("ожидалась ')' в конце массива", close)
        return Array(items, array_token.line, array_token.col)

    def parse_expr(self) -> Expr:
        lbrace = self._next()  # ^{
        items: list = []
        while True:
            token = self._peek()
            if token.kind == RBRACE:
                self._next()
                break
            if token.kind == NAME:
                self._next()
                items.append(Ref(token.value, token.line, token.col))
            elif token.kind == NUMBER:
                self._next()
                items.append(Num(token.value, token.line, token.col))
            elif token.kind == PLUS:
                self._next()
                items.append(Op("+", token.line, token.col))
            elif token.kind == MINUS:
                self._next()
                items.append(Op("-", token.line, token.col))
            elif token.kind == MIN:
                self._next()
                items.append(Op("min()", token.line, token.col))
            elif token.kind == EOF:
                self._error("незакрытое выражение: ожидалась '}'", token)
            else:
                self._error(f"недопустимый токен внутри ^{{...}}: "
                            f"'{token.value}'", token)
        if not items:
            self._error("пустое константное выражение ^{}", lbrace)
        return Expr(items, lbrace.line, lbrace.col)