import ast
import operator as op
from dataclasses import dataclass

_ALLOWED = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.Pow: op.pow,
    ast.USub: op.neg,
}


@dataclass
class CalculatorPlugin:
    name: str = "calculator"
    description: str = "Safe arithmetic"

    def can_handle(self, message: str) -> bool:
        return message.lower().startswith("calculate ")

    def _eval(self, node):
        if isinstance(node, ast.Num):
            return node.n
        if isinstance(node, ast.UnaryOp):
            return _ALLOWED[type(node.op)](self._eval(node.operand))
        if isinstance(node, ast.BinOp):
            return _ALLOWED[type(node.op)](self._eval(node.left), self._eval(node.right))
        raise TypeError("Unsupported expression")

    def handle(self, user_id: str, message: str, memory) -> str:
        expr = message[len("calculate "):].strip()
        try:
            tree = ast.parse(expr, mode="eval")
            return f"Result: {self._eval(tree.body)}"
        except Exception as exc:
            return f"Calculation error: {exc}"
