
from wardell.tools.calculator import CalculatorTool
from wardell.tools.interfaces import ToolResult
import pytest


def test_calculator_satisfies_tool_interface():
    calculator = CalculatorTool()

    assert calculator.name == "calculator"
    assert calculator.description
    assert isinstance(calculator.input_schema, dict)
    assert callable(calculator.execute)


def test_calculator_adds_numbers():
    calculator = CalculatorTool()

    result = calculator.execute({"expression": "10 + 5"})

    assert isinstance(result, ToolResult)
    assert result.success is True
    assert result.data == {
        "expression": "10 + 5",
        "result": "15"
    }


def test_calculator_preserves_decimal_precision():
    calculator = CalculatorTool()

    result = calculator.execute({"expression": "0.1 + 0.2"})

    assert result.success is True
    assert result.data["result"] == "0.3"


@pytest.mark.parametrize(
    "expression",
    [
        "1 / 0",
        "2 ** 1000",
        "1e1000",
        "True + 1",
        "unknown + 1",
        "abs(-5)",
        "__import__('os')",
        "1 +",
    ],
)
def test_calculator_rejects_unsafe_or_invalid_expressions(expression):
    calculator = CalculatorTool()

    result = calculator.execute({"expression": expression})

    assert result.success is False
    assert result.error is not None


def test_calculator_rejects_expressions_that_are_too_long():
    calculator = CalculatorTool()

    result = calculator.execute({"expression": "1" * 201})

    assert result.success is False


def test_calculator_rejects_excessive_expression_complexity():
    calculator = CalculatorTool()

    expression = " + ".join(["1"] * 60)

    result = calculator.execute({"expression": expression})

    assert result.success is False


def test_calculator_rejects_excessive_nesting():
    calculator = CalculatorTool()

    expression = "-" * 25 + "1"
    result = calculator.execute({"expression": expression})

    assert result.success is False

def test_calculator_rejects_oversized_results():
    calculator = CalculatorTool()

    result = calculator.execute({"expression": "10 ** 101"})

    assert result.success is False


def test_calculator_rejects_extremely_small_numbers():
    calculator = CalculatorTool()

    result = calculator.execute({"expression": "1e-1000"})

    assert result.success is False


def test_calculator_handles_independent_concurrent_requests():
    from concurrent.futures import ThreadPoolExecutor

    calculator = CalculatorTool()

    expressions = ["10 + 5", "20 * 3", "100 / 4"]

    with ThreadPoolExecutor(max_workers=3) as executor:
        results = list(
            executor.map(
                lambda expression: calculator.execute(
                    {"expression": expression}
                ),
                expressions
            )
        )

    assert [result.data["result"] for result in results] == [
        "15", "60", "25"
    ]
