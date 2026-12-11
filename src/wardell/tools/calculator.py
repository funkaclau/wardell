
import ast
import operator
from decimal import Decimal, DecimalException, localcontext

from wardell.tools.interfaces import ToolResult


class CalculatorTool:
    name = "calculator"
    description = "Performs bounded arithmetic calculations with decimal precision."

    MAX_EXPRESSION_LENGTH = 200
    MAX_AST_NODES = 100
    MAX_AST_DEPTH = 20
    MAX_DIGITS = 100
    MAX_EXPONENT = 100
    MAX_ADJUSTED_EXPONENT = 100
    PRECISION = 50

    input_schema = {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "Mathematical expression to calculate."
            }
        },
        "required": ["expression"],
        "additionalProperties": False
    }

    _operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.UAdd: operator.pos,
        ast.USub: operator.neg,
    }

    def execute(self, arguments: dict[str, object]) -> ToolResult:
        expression = arguments.get("expression")

        if not isinstance(expression, str):
            return ToolResult(
                success=False,
                error="Expression must be a string."
            )

        if len(expression) > self.MAX_EXPRESSION_LENGTH:
            return ToolResult(
                success=False,
                error="Expression is too long."
            )

        try:
            tree = ast.parse(expression, mode="eval")

            self._validate_tree(tree)

            with localcontext() as context:
                context.prec = self.PRECISION
                context.Emax = self.MAX_ADJUSTED_EXPONENT
                context.Emin = -self.MAX_ADJUSTED_EXPONENT

                result = self._evaluate(tree.body, expression)

                self._validate_number(result)

                return ToolResult(
                    success=True,
                    data={
                        "expression": expression,
                        "result": str(result)
                    }
                )

        except (
            SyntaxError,
            ValueError,
            TypeError,
            ArithmeticError,
            DecimalException,
            RecursionError
        ):
            return ToolResult(
                success=False,
                error="Invalid or unsupported mathematical expression."
            )

    def _validate_tree(self, tree: ast.AST) -> None:
        pending = [(tree, 0)]
        node_count = 0

        while pending:
            node, depth = pending.pop()
            node_count += 1

            if node_count > self.MAX_AST_NODES:
                raise ValueError("Expression is too complex.")

            if depth > self.MAX_AST_DEPTH:
                raise ValueError("Expression is too deeply nested.")

            for child in ast.iter_child_nodes(node):
                pending.append((child, depth + 1))

    def _validate_number(self, number: Decimal) -> None:
        if not number.is_finite():
            raise ValueError("Non-finite numbers are not allowed.")

        if len(number.as_tuple().digits) > self.MAX_DIGITS:
            raise ValueError("Number has too many digits.")

        if number.adjusted() > self.MAX_ADJUSTED_EXPONENT:
            raise ValueError("Number is too large.")

        if number != 0 and number.adjusted() < -self.MAX_ADJUSTED_EXPONENT:
            raise ValueError("Number is too small.")

    def _evaluate(self, node: ast.AST, expression: str) -> Decimal:
        if isinstance(node, ast.Constant):
            if isinstance(node.value, bool) or not isinstance(
                node.value, (int, float)
            ):
                raise ValueError("Only numeric constants are allowed.")

            source = ast.get_source_segment(expression, node)

            if source is None:
                raise ValueError("Could not read numeric literal.")

            number = Decimal(source)
            self._validate_number(number)

            return number

        if isinstance(node, ast.BinOp):
            operation = self._operators.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported operator.")

            left = self._evaluate(node.left, expression)
            right = self._evaluate(node.right, expression)

            if isinstance(node.op, ast.Pow):
                if right != right.to_integral_value():
                    raise ValueError("Exponent must be an integer.")

                if abs(right) > self.MAX_EXPONENT:
                    raise ValueError("Exponent is too large.")

            result = operation(left, right)
            self._validate_number(result)

            return result

        if isinstance(node, ast.UnaryOp):
            operation = self._operators.get(type(node.op))

            if operation is None:
                raise ValueError("Unsupported unary operator.")

            result = operation(self._evaluate(node.operand, expression))
            self._validate_number(result)

            return result

        raise ValueError("Unsupported expression.")
