import unittest


def calculate_factorial(n: int) -> int:
    """Calculates the factorial of a given non-negative integer.

    The factorial of a number is the product of all positive integers less than
    or equal to that number (denoted as n!).

    Function Description:
        This function computes n! using an efficient iterative approach, which
        avoids the recursion depth limits of recursive implementations while
        remaining fast and memory-efficient.

    Parameter Descriptions:
        n (int): The non-negative integer for which the factorial is to be
          calculated.

    Return Value Description:
        int: The factorial of the input number `n`. Returns 1 if `n` is 0.

    Edge Cases:
        - n == 0: Returns 1, as the factorial of 0 is mathematically defined as 1.
        - n == 1: Returns 1.
        - Negative numbers (n < 0): Raises a `ValueError` because factorials
          are not defined for negative integers in standard mathematics.
        - Large integers: Python handles arbitrarily large integers automatically
          (no overflow), though extremely large numbers may take longer to
          compute.

    Example Usage:
        >>> calculate_factorial(0)
        1
        >>> calculate_factorial(5)
        120
        >>> calculate_factorial(6)
        720
    """
    # Edge case: Factorial is not defined for negative numbers
    if n < 0:
        raise ValueError("Factorial is not defined for negative numbers.")

    # Edge cases: 0! and 1! are both 1
    if n == 0 or n == 1:
        return 1

    result = 1
    for i in range(2, n + 1):
        result *= i

    return result


class TestCalculateFactorial(unittest.TestCase):
    """Unit test suite for the calculate_factorial function."""

    def test_basic_functionality(self):
        """Test standard positive integer inputs."""
        self.assertEqual(calculate_factorial(2), 2)
        self.assertEqual(calculate_factorial(3), 6)
        self.assertEqual(calculate_factorial(4), 24)
        self.assertEqual(calculate_factorial(5), 120)
        self.assertEqual(calculate_factorial(6), 720)

    def test_edge_cases(self):
        """Test boundary conditions like 0 and 1."""
        self.assertEqual(calculate_factorial(0), 1)
        self.assertEqual(calculate_factorial(1), 1)

    def test_error_cases(self):
        """Test that invalid inputs (negative numbers) raise ValueError."""
        with self.assertRaises(ValueError):
            calculate_factorial(-1)
        with self.assertRaises(ValueError):
            calculate_factorial(-5)
        with self.assertRaises(ValueError):
            calculate_factorial(-100)

    def test_various_input_scenarios(self):
        """Test larger numbers and verify correctness against known values."""
        self.assertEqual(calculate_factorial(10), 3628800)
        self.assertEqual(calculate_factorial(12), 479001600)
        
        # Testing a slightly larger number to ensure arbitrary-precision handling works
        # 20! = 2,432,902,008,176,640,000
        self.assertEqual(calculate_factorial(20), 2432902008176640000)


if __name__ == "__main__":
    unittest.main()
