import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from errors import ConfigError
from evaluator import evaluate
from lexer import Lexer
from parser import Parser


def run(text):
    """Полный конвейер: текст -> словарь результатов."""
    tokens = Lexer(text).tokenize()
    program = Parser(tokens).parse_program()
    return evaluate(program)


def run_error(text):
    """Возвращает сообщение ошибки; падает, если ошибки не возникло."""
    try:
        run(text)
    except ConfigError as error:
        return str(error)
    raise AssertionError("ожидалась ошибка")


class TestParser(unittest.TestCase):
    def test_nested_arrays(self):
        result = run("(def A array(1, array(2, 3), 'x'))")
        self.assertEqual(result, {"A": [1, [2, 3], "x"]})

    def test_expr_inside_array(self):
        result = run("(def A 5) (def B array(^{A 1 +}, ^{A}))")
        self.assertEqual(result, {"A": 5, "B": [6, 5]})

    def test_missing_rparen(self):
        self.assertIn("ожидалась ')' в конце объявления",
                      run_error("(def A 1"))

    def test_unclosed_expr(self):
        self.assertIn("незакрытое выражение", run_error("(def A ^{1 +"))

    def test_empty_expr(self):
        self.assertIn("пустое константное выражение", run_error("(def A ^{})"))

    def test_empty_array(self):
        self.assertIn("ожидалось значение", run_error("(def A array())"))

    def test_trailing_comma(self):
        self.assertIn("ожидалось значение", run_error("(def A array(1,))"))

    def test_bare_expr_at_top_level(self):
        self.assertIn("ожидалось объявление", run_error("^{A 1 +}"))

    def test_duplicate_def(self):
        self.assertIn("определена дважды",
                      run_error("(def A 1) (def A 2)"))

    def test_lowercase_name(self):
        self.assertIn("неизвестное служебное слово", run_error("(def a 1)"))

    def test_missing_value(self):
        self.assertIn("ожидалось значение", run_error("(def A)"))


if __name__ == "__main__":
    unittest.main()