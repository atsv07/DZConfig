import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import lexer
from errors import ConfigError
from lexer import Lexer


def lex_error(text):
    """Возвращает сообщение ошибки лексера; падает, если ошибки не возникло."""
    try:
        Lexer(text).tokenize()
    except ConfigError as error:
        return str(error)
    raise AssertionError("ожидалась ошибка лексера")


class TestLexer(unittest.TestCase):
    def kinds(self, text):
        return [token.kind for token in Lexer(text).tokenize()]

    def test_numbers(self):
        tokens = Lexer("0 +7 -42 123").tokenize()
        self.assertEqual([t.value for t in tokens[:4]], [0, 7, -42, 123])

    def test_names_and_keywords(self):
        self.assertEqual(self.kinds("(def A array(1))"),
                         [lexer.LPAREN, lexer.DEF, lexer.NAME,
                          lexer.ARRAY, lexer.LPAREN, lexer.NUMBER,
                          lexer.RPAREN, lexer.RPAREN, lexer.EOF])

    def test_comment_skipped_multiline(self):
        tokens = Lexer("#[\nмногострочный\nкомментарий\n]# 42").tokenize()
        self.assertEqual([t.kind for t in tokens], [lexer.NUMBER, lexer.EOF])

    def test_comment_inline(self):
        self.assertEqual(self.kinds("1 #[ коммент ]# 2"),
                         [lexer.NUMBER, lexer.NUMBER, lexer.EOF])

    def test_string_with_doubled_quote(self):
        tokens = Lexer("'it''s'").tokenize()
        self.assertEqual(tokens[0].value, "it's")

    def test_brace_and_min(self):
        self.assertEqual(self.kinds("^{A 1 + min()}"),
                         [lexer.LBRACE, lexer.NAME, lexer.NUMBER,
                          lexer.PLUS, lexer.MIN, lexer.RBRACE, lexer.EOF])

    def test_position_tracking(self):
        tokens = Lexer("#[\nx]#\n  (def").tokenize()
        token = tokens[0]
        self.assertEqual((token.line, token.col), (3, 3))

    def test_leading_zero_error(self):
        self.assertIn("ведущий ноль", lex_error("(def A 007)"))

    def test_unterminated_string_error(self):
        self.assertIn("незакрытая строка", lex_error("(def A 'текст)"))

    def test_unterminated_comment_error(self):
        self.assertIn("незакрытый комментарий", lex_error("#[ без конца"))

    def test_unknown_lowercase_word_error(self):
        self.assertIn("неизвестное служебное слово", lex_error("abc"))

    def test_invalid_symbol_error(self):
        self.assertIn("недопустимый символ", lex_error("@"))

    def test_caret_without_brace_error(self):
        self.assertIn("ожидался символ '{'", lex_error("^"))


if __name__ == "__main__":
    unittest.main()