# **************************************************************************************

# @package        satelles
# @license        MIT License Copyright (c) 2025 Michael J. Roberts

# **************************************************************************************

import unittest
from typing import List

from satelles.differentiation import compute_finite_difference_weights

# **************************************************************************************


class TestComputeFiniteDifferenceWeights(unittest.TestCase):
    def assertWeightsAlmostEqual(
        self, weights: List[float], expected: List[float], places: int = 9
    ) -> None:
        self.assertEqual(len(weights), len(expected))

        for index, (weight, value) in enumerate(zip(weights, expected)):
            self.assertAlmostEqual(weight, value, places=places, msg=f"w[{index}]")

    def test_central_three_point_first_derivative(self) -> None:
        """
        The central three-point first derivative weights are (-1/2, 0, 1/2).
        """
        weights = compute_finite_difference_weights([-1.0, 0.0, 1.0], 0.0, 1)
        self.assertWeightsAlmostEqual(weights, [-0.5, 0.0, 0.5])

    def test_central_three_point_second_derivative(self) -> None:
        """
        The central three-point second derivative weights are (1, -2, 1).
        """
        weights = compute_finite_difference_weights([-1.0, 0.0, 1.0], 0.0, 2)
        self.assertWeightsAlmostEqual(weights, [1.0, -2.0, 1.0])

    def test_central_five_point_first_derivative(self) -> None:
        """
        The central five-point first derivative weights are
        (1/12, -2/3, 0, 2/3, -1/12).
        """
        weights = compute_finite_difference_weights([-2.0, -1.0, 0.0, 1.0, 2.0], 0.0, 1)
        self.assertWeightsAlmostEqual(
            weights, [1 / 12, -2 / 3, 0.0, 2 / 3, -1 / 12], places=12
        )

    def test_forward_two_point_first_derivative(self) -> None:
        """
        The forward two-point first derivative weights with spacing h are (-1/h, 1/h).
        """
        weights = compute_finite_difference_weights([2.0, 2.5], 2.0, 1)
        self.assertWeightsAlmostEqual(weights, [-2.0, 2.0])

    def test_order_zero_at_node_is_kronecker_delta(self) -> None:
        """
        Order zero at a stencil node should pick out that node's value.
        """
        weights = compute_finite_difference_weights([-1.0, 0.0, 1.0], 0.0, 0)
        self.assertWeightsAlmostEqual(weights, [0.0, 1.0, 0.0])

    def test_single_point_order_zero(self) -> None:
        """
        A single point stencil at order zero has the single weight 1.
        """
        weights = compute_finite_difference_weights([5.0], 5.0, 0)
        self.assertWeightsAlmostEqual(weights, [1.0])

    def test_non_uniform_stencil_is_exact_for_cubic(self) -> None:
        """
        Four points should differentiate a cubic exactly, for every order, on a
        non-uniform stencil with x0 between nodes.
        """
        xs = [-0.4, 0.1, 0.7, 1.3]
        x0 = 0.3

        def f(x: float) -> float:
            return 1.0 + 2.0 * x - 3.0 * x**2 + 0.5 * x**3

        derivatives = [
            f(x0),
            2.0 - 6.0 * x0 + 1.5 * x0**2,
            -6.0 + 3.0 * x0,
            3.0,
        ]

        for order, expected in enumerate(derivatives):
            with self.subTest(order=order):
                weights = compute_finite_difference_weights(xs, x0, order)
                self.assertAlmostEqual(
                    sum(w * f(x) for w, x in zip(weights, xs)), expected, places=9
                )

    def test_weights_sum_to_zero_for_derivatives(self) -> None:
        """
        A derivative of a constant is zero, so derivative weights should sum to zero.
        """
        xs = [-0.4, 0.1, 0.7, 1.3]

        for order in (1, 2, 3):
            with self.subTest(order=order):
                weights = compute_finite_difference_weights(xs, 0.3, order)
                self.assertAlmostEqual(sum(weights), 0.0, places=9)

    def test_weights_sum_to_one_for_order_zero(self) -> None:
        """
        Interpolating a constant should return it, so order zero weights sum to one.
        """
        weights = compute_finite_difference_weights([-0.4, 0.1, 0.7, 1.3], 0.3, 0)
        self.assertAlmostEqual(sum(weights), 1.0, places=9)

    def test_tiny_spacing_central_first_derivative(self) -> None:
        """
        A closely spaced stencil should still give the central difference weights.
        """
        h = 1e-6

        weights = compute_finite_difference_weights([-h, 0.0, h], 0.0, 1)

        for weight, expected in zip(weights, [-1 / (2 * h), 0.0, 1 / (2 * h)]):
            self.assertAlmostEqual(weight, expected, delta=1e-6 * (1 / h))

    def test_large_offset_timestamps(self) -> None:
        """
        A stencil of epoch timestamps spaced by 60 s should give the five-point
        central weights divided by the spacing.
        """
        t0 = 1_700_000_000.0
        h = 60.0

        xs = [t0 + k * h for k in range(5)]

        weights = compute_finite_difference_weights(xs, t0 + 2 * h, 1)

        self.assertWeightsAlmostEqual(
            weights,
            [w / h for w in (1 / 12, -2 / 3, 0.0, 2 / 3, -1 / 12)],
            places=12,
        )

    def test_returns_list_of_floats(self) -> None:
        """
        The weights should be a list of floats, one per stencil point.
        """
        weights = compute_finite_difference_weights([-1.0, 0.0, 1.0], 0.0, 1)
        self.assertIsInstance(weights, list)
        self.assertEqual(len(weights), 3)
        for weight in weights:
            self.assertIsInstance(weight, float)

    def test_negative_order_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compute_finite_difference_weights([-1.0, 0.0, 1.0], 0.0, -1)

    def test_order_not_less_than_points_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            compute_finite_difference_weights([-1.0, 0.0, 1.0], 0.0, 3)

    def test_duplicate_points_raise_zero_division_error(self) -> None:
        """
        A stencil with repeated points is degenerate.
        """
        with self.assertRaises(ZeroDivisionError):
            compute_finite_difference_weights([0.0, 1.0, 1.0], 0.5, 1)

    def test_all_points_at_x0_raise_zero_division_error(self) -> None:
        """
        A stencil with every point at x0 is degenerate.
        """
        with self.assertRaises(ZeroDivisionError):
            compute_finite_difference_weights([2.0, 2.0, 2.0], 2.0, 1)

    def test_all_points_equal_away_from_x0_raise_zero_division_error(self) -> None:
        """
        A stencil with every point equal, but away from x0, is degenerate.
        """
        with self.assertRaises(ZeroDivisionError):
            compute_finite_difference_weights([3.0, 3.0, 3.0], 2.0, 1)


# **************************************************************************************

if __name__ == "__main__":
    unittest.main()

# **************************************************************************************
