# **************************************************************************************

# @package        satelles
# @license        MIT License Copyright (c) 2025 Michael J. Roberts

# **************************************************************************************

from math import factorial
from typing import List

from .matrix import Matrix, get_matrix_inverse, get_matrix_vector_product
from .vector import Vector

# **************************************************************************************


def compute_finite_difference_weights(
    xs: List[float], x0: float, order: int
) -> List[float]:
    """
    Compute finite-difference weights for approximating the derivative at x0.

    Args:
        xs: List of x values for the stencil.
        x0: The point at which to compute the derivative.
        order: The order of the derivative to compute (0 for function value, 1 for
               first derivative, etc.).

    Raises:
        ValueError: If the order is negative or exceeds the number of stencil points.
        ZeroDivisionError: If the stencil is degenerate (e.g., all xs are the same).

    Returns:
        A list of weights corresponding to the stencil points for the specified derivative
        order. The length of the list will match the number of stencil points.
    """
    n = len(xs)

    # Validate that order is non-negative and less than the number of stencil points:
    if order < 0 or order >= n:
        raise ValueError(
            f"Invalid order {order}: must be non-negative and less than the number of stencil points ({n})."
        )

    # Scale the offsets by the widest one, so the Taylor matrix stays well conditioned
    # for very closely or very widely spaced stencils (a single point at x0 is left
    # unscaled):
    h = max(abs(x - x0) for x in xs) or 1.0

    # Build matrix of Taylor terms: row k has ((xs[j] - x0) / h)**k / k!:
    matrix = Matrix(
        [((xs[j] - x0) / h) ** k / factorial(k) for j in range(n)] for k in range(n)
    )

    # Build vector so only the desired derivative order is targeted:
    vector = Vector(1.0 if k == order else 0.0 for k in range(n))

    # Solve the system for the scaled weights, a singular matrix means a degenerate
    # stencil (e.g., repeated points):
    try:
        inverse = get_matrix_inverse(matrix)
    except ValueError as error:
        raise ZeroDivisionError(
            "Degenerate stencil: the Taylor matrix is singular"
        ) from error

    # Undo the scaling, as each derivative of order k picks up a factor of 1 / h**k:
    return [weight / h**order for weight in get_matrix_vector_product(inverse, vector)]


# **************************************************************************************
