import pytest
from services.math_engine import solve_problem, MathInputError

def test_linear_equation():
    result = solve_problem("2*x + 5 = 15")
    assert "x = 5" in result["answer"]

def test_factor():
    result = solve_problem("x^2 - 5*x + 6", "factor")
    assert result["answer"] == "(x - 3)*(x - 2)"

def test_derivative():
    result = solve_problem("x^3", "differentiate")
    assert result["answer"] == "3*x**2"

def test_reject_unsupported_input():
    with pytest.raises(MathInputError):
        solve_problem("__import__('os').system('whoami')")
