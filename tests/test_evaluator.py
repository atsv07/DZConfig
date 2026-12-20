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


class TestEvaluator(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(run("(def A 5) (def B ^{A 3 +})"),
                         {"A": 5, "B": 8})

    def test_subtraction(self):
        self.assertEqual(run("(def A 5) (def B ^{A 3 -})"),
                         {"A": 5, "B": 2})

    def test_min(self):
        self.assertEqual(run("(def A 5) (def B 9) (def C ^{A B min()})"),
                         {"A": 5, "B": 9, "C": 5})

    def test_chained_operations(self):
        self.assertEqual(run("(def A 10) (def B 3) (def C ^{A B + 2 -})"),
                         {"A": 10, "B": 3, "C": 11})

    def test_ref_only_returns_value(self):
        self.assertEqual(run("(def A array(1, 2)) (def B ^{A})"),
                         {"A": [1, 2], "B": [1, 2]})

    def test_forward_reference_error(self):
        self.assertIn("не определена", run_error("(def A ^{B}) (def B 1)"))

    def test_non_numeric_operand_error(self):
        self.assertIn("только для чисел",
                      run_error("(def S 'x') (def B ^{S 1 +})"))

    def test_stack_underflow_error(self):
        self.assertIn("не хватает операндов", run_error("(def B ^{1 +})"))

    def test_extra_values_error(self):
        self.assertIn("одно значение", run_error("(def B ^{1 2})"))

    def test_order_preserved(self):
        result = run("(def Z 1) (def A 2)")
        self.assertEqual(list(result), ["Z", "A"])


if __name__ == "__main__":
    unittest.main()