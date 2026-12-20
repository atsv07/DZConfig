from typing import Any

from errors import ConfigError
from parser import Array, Def, Expr, Num, Op, Ref, Str


def _eval_value(node, env: dict[str, Any]):
    if isinstance(node, Num):
        return node.value
    if isinstance(node, Str):
        return node.value
    if isinstance(node, Array):
        return [_eval_value(item, env) for item in node.items]
    if isinstance(node, Expr):
        return _eval_expr(node, env)
    raise ConfigError(f"неизвестный узел AST: {type(node).__name__}",
                      node.line, node.col)


def _eval_expr(node: Expr, env: dict[str, Any]):
    stack: list = []
    for item in node.items:
        if isinstance(item, Num):
            stack.append(item.value)
        elif isinstance(item, Ref):
            if item.name not in env:
                raise ConfigError(f"константа '{item.name}' не определена "
                                  "(объявления читаются сверху вниз)",
                                  item.line, item.col)
            stack.append(env[item.name])
        elif isinstance(item, Op):
            if len(stack) < 2:
                raise ConfigError(f"для операции '{item.op}' не хватает "
                                  "операндов", item.line, item.col)
            right = stack.pop()
            left = stack.pop()
            if not (isinstance(left, int) and isinstance(right, int)):
                raise ConfigError(f"операция '{item.op}' определена только "
                                  "для чисел", item.line, item.col)
            if item.op == "+":
                stack.append(left + right)
            elif item.op == "-":
                stack.append(left - right)
            else:  # min()
                stack.append(min(left, right))
    if len(stack) != 1:
        raise ConfigError(f"выражение ^{{...}} должно давать одно значение, "
                          f"осталось {len(stack)}", node.line, node.col)
    return stack[0]


def evaluate(defs: list[Def]) -> dict[str, Any]:
    """Вычисляет все константы на этапе трансляции, сохраняя порядок."""
    env: dict[str, Any] = {}
    for definition in defs:
        env[definition.name] = _eval_value(definition.value, env)
    return env