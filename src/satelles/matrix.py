# **************************************************************************************

# @package        satelles
# @license        MIT License Copyright (c) 2025 Michael J. Roberts

# **************************************************************************************

from math import cos, isclose, radians, sin
from sys import float_info
from typing import Generic, Iterable, Literal, Tuple, TypeVar, Union, overload

from .common import CartesianCoordinate
from .vector import Vector

# **************************************************************************************

R = TypeVar("R", bound=int)

C = TypeVar("C", bound=int)

K = TypeVar("K", bound=int)

N = TypeVar("N", bound=int)

# **************************************************************************************


class Matrix(Tuple[Tuple[float, ...], ...], Generic[R, C]):
    """
    An immutable, rectangular matrix of R rows by C columns, stored as a tuple of rows.

    The row and column counts are carried as type parameters, e.g., Matrix[Literal[2],
    Literal[3]] for a 2x3 matrix, so that a type checker can match shapes. As Matrix
    subclasses tuple, it compares equal to a plain tuple of tuples with the same
    elements.

    Args:
        rows (Iterable[Iterable[float]]): The rows of the matrix, each of equal length.

    Raises:
        ValueError: If the matrix has no rows or columns, or if its rows differ in length.
    """

    __slots__ = ()

    def __new__(cls, rows: Iterable[Iterable[float]]) -> "Matrix[R, C]":
        elements = tuple(tuple(float(value) for value in row) for row in rows)

        if len(elements) == 0 or len(elements[0]) == 0:
            raise ValueError("Cannot create a matrix with no rows or columns.")

        if any(len(row) != len(elements[0]) for row in elements):
            raise ValueError("Cannot create a matrix from rows of unequal length.")

        return super().__new__(cls, elements)

    @property
    def rows(self) -> int:
        """
        The number of rows in the matrix.
        """
        return len(self)

    @property
    def columns(self) -> int:
        """
        The number of columns in the matrix.
        """
        return len(self[0])

    def __repr__(self) -> str:
        return f"Matrix({tuple.__repr__(self)})"

    def __matmul__(self, other: "Matrix[C, K]") -> "Matrix[R, K]":
        """
        Multiply this R x C matrix by a C x K matrix, e.g., i @ j.
        """
        return multiply(self, other)

    def __add__(  # ty: ignore[invalid-method-override]
        self, other: "Matrix[R, C]"
    ) -> "Matrix[R, C]":
        """
        Add a matrix of the same size element-wise, e.g., i + j, (replacing tuple
        concatenation).
        """
        return get_matrix_sum(self, other)

    def __sub__(self, other: "Matrix[R, C]") -> "Matrix[R, C]":
        """
        Subtract a matrix of the same size element-wise, e.g., i - j.
        """
        return get_matrix_difference(self, other)

    def __truediv__(self, other: "Matrix[C, C] | float") -> "Matrix[R, C]":
        """
        Divide by a square matrix, by multiplying by its inverse, e.g., i / j is
        i @ j⁻¹, or divide every element by a scalar, e.g., matrix / 2.0.
        """
        if isinstance(other, (int, float)):
            # Divide each element directly, rather than scaling by the reciprocal,
            # so that e.g. 1.0 / 3.0 is exact to floating point precision:
            return Matrix(tuple(value / other for value in row) for row in self)

        if not isinstance(other, tuple):
            return NotImplemented

        return multiply(self, get_matrix_inverse(other))

    def __mul__(  # ty: ignore[invalid-method-override]
        self, scale: float
    ) -> "Matrix[R, C]":
        """
        Multiply every element by a scalar, e.g., matrix * 2.0, (replacing tuple
        repetition).
        """
        if not isinstance(scale, (int, float)):
            return NotImplemented

        return get_scaled_matrix(self, scale)

    def __rmul__(  # ty: ignore[invalid-method-override]
        self, scale: float
    ) -> "Matrix[R, C]":
        """
        Multiply every element by a scalar, e.g., 2.0 * matrix.
        """
        if not isinstance(scale, (int, float)):
            return NotImplemented

        return get_scaled_matrix(self, scale)


# **************************************************************************************

Matrix2x2 = Matrix[Literal[2], Literal[2]]

# **************************************************************************************

Matrix3x3 = Matrix[Literal[3], Literal[3]]

# **************************************************************************************


def get_rotation_matrix_x(angle: float) -> Matrix3x3:
    """
    Create a right-handed active rotation matrix about the X-axis.

    Args:
        angle (float): The rotation angle, (in degrees).

    Returns:
        Matrix3x3: The rotation matrix about the X-axis.
    """
    θ = radians(angle)

    return Matrix3x3(
        (
            (1.0, 0.0, 0.0),
            (0.0, cos(θ), -sin(θ)),
            (0.0, sin(θ), cos(θ)),
        )
    )


# **************************************************************************************


def get_rotation_matrix_y(angle: float) -> Matrix3x3:
    """
    Create a right-handed active rotation matrix about the Y-axis.

    Args:
        angle (float): The rotation angle, (in degrees).

    Returns:
        Matrix3x3: The rotation matrix about the Y-axis.
    """
    θ = radians(angle)

    return Matrix3x3(
        (
            (cos(θ), 0.0, sin(θ)),
            (0.0, 1.0, 0.0),
            (-sin(θ), 0.0, cos(θ)),
        )
    )


# **************************************************************************************


def get_rotation_matrix_z(angle: float) -> Matrix3x3:
    """
    Create a right-handed active rotation matrix about the Z-axis.

    Args:
        angle (float): The rotation angle, (in degrees).

    Returns:
        Matrix3x3: The rotation matrix about the Z-axis.
    """
    θ = radians(angle)

    return Matrix3x3(
        (
            (cos(θ), -sin(θ), 0.0),
            (sin(θ), cos(θ), 0.0),
            (0.0, 0.0, 1.0),
        )
    )


# **************************************************************************************


def multiply(i: Matrix[R, K], j: Matrix[K, C]) -> Matrix[R, C]:
    """
    Multiply an R x K matrix by a K x C matrix, of any size.

    Args:
        i (Matrix[R, K]): The left-hand matrix, (R rows by K columns).
        j (Matrix[K, C]): The right-hand matrix, (K rows by C columns).

    Returns:
        Matrix[R, C]: The product of the two matrices, (R rows by C columns).

    Raises:
        ValueError: If either matrix is not rectangular, or if the number of columns
        of i does not equal the number of rows of j.
    """
    left, right = Matrix(i), Matrix(j)

    if left.columns != right.rows:
        raise ValueError(
            f"Cannot multiply a {left.rows}x{left.columns} matrix by a "
            f"{right.rows}x{right.columns} matrix."
        )

    # Each element is the dot product of a row of i with a column of j:
    return Matrix(
        tuple(sum(a * b for a, b in zip(row, column)) for column in zip(*right))
        for row in left
    )


# **************************************************************************************


@overload
def get_identity_matrix(size: Literal[2]) -> Matrix2x2: ...


@overload
def get_identity_matrix(size: Literal[3]) -> Matrix3x3: ...


@overload
def get_identity_matrix(size: N) -> Matrix[N, N]: ...


def get_identity_matrix(size: int) -> Matrix:
    """
    Create an identity matrix of any size, (ones on the leading diagonal, zeros
    elsewhere).

    Args:
        size (int): The number of rows (and columns) of the matrix, (at least 1).

    Returns:
        Matrix[N, N]: The identity matrix of the requested size.

    Raises:
        ValueError: If the size is less than 1.
    """
    if size < 1:
        raise ValueError(f"Cannot create a {size}x{size} identity matrix.")

    return Matrix(
        tuple(1.0 if row == column else 0.0 for column in range(size))
        for row in range(size)
    )


# **************************************************************************************


def get_matrix_transpose(matrix: Matrix[R, C]) -> Matrix[C, R]:
    """
    Transpose an R x C matrix of any size, (swap its rows and columns).

    Args:
        matrix (Matrix[R, C]): The matrix to transpose, (R rows by C columns).

    Returns:
        Matrix[C, R]: The transposed matrix, (C rows by R columns).

    Raises:
        ValueError: If the matrix is not rectangular.
    """
    # Each column of the matrix becomes a row of its transpose:
    return Matrix(zip(*Matrix(matrix)))


# **************************************************************************************


def get_matrix_sum(i: Matrix[R, C], j: Matrix[R, C]) -> Matrix[R, C]:
    """
    Add two R x C matrices of any size element-wise.

    Args:
        i (Matrix[R, C]): The left-hand matrix.
        j (Matrix[R, C]): The right-hand matrix, (same size as i).

    Returns:
        Matrix[R, C]: The sum of the two matrices, (same size as i).

    Raises:
        ValueError: If either matrix is not rectangular, or if the matrices are not
        the same size.
    """
    left, right = Matrix(i), Matrix(j)

    if (left.rows, left.columns) != (right.rows, right.columns):
        raise ValueError(
            f"Cannot add a {left.rows}x{left.columns} matrix to a "
            f"{right.rows}x{right.columns} matrix."
        )

    return Matrix(
        tuple(a + b for a, b in zip(row_i, row_j)) for row_i, row_j in zip(left, right)
    )


# **************************************************************************************


def get_matrix_difference(i: Matrix[R, C], j: Matrix[R, C]) -> Matrix[R, C]:
    """
    Subtract one R x C matrix of any size from another element-wise, (i - j).

    Args:
        i (Matrix[R, C]): The left-hand matrix, (the minuend).
        j (Matrix[R, C]): The right-hand matrix, (the subtrahend, same size as i).

    Returns:
        Matrix[R, C]: The difference of the two matrices, (same size as i).

    Raises:
        ValueError: If either matrix is not rectangular, or if the matrices are not
        the same size.
    """
    left, right = Matrix(i), Matrix(j)

    if (left.rows, left.columns) != (right.rows, right.columns):
        raise ValueError(
            f"Cannot subtract a {right.rows}x{right.columns} matrix from a "
            f"{left.rows}x{left.columns} matrix."
        )

    return Matrix(
        tuple(a - b for a, b in zip(row_i, row_j)) for row_i, row_j in zip(left, right)
    )


# **************************************************************************************


def get_scaled_matrix(matrix: Matrix[R, C], scale: float) -> Matrix[R, C]:
    """
    Multiply every element of an R x C matrix of any size by a scalar.

    Args:
        matrix (Matrix[R, C]): The matrix to scale.
        scale (float): The scalar to multiply each element by.

    Returns:
        Matrix[R, C]: The scaled matrix, (same size as matrix).

    Raises:
        ValueError: If the matrix is not rectangular.
    """
    return Matrix(tuple(value * scale for value in row) for row in Matrix(matrix))


# **************************************************************************************


def get_matrix_trace(matrix: Matrix[N, N]) -> float:
    """
    Get the trace of a square matrix of any size, (the sum of its diagonal elements).

    Args:
        matrix (Matrix[N, N]): The square matrix to get the trace of.

    Returns:
        float: The sum of the elements on the leading diagonal.

    Raises:
        ValueError: If the matrix is not rectangular, or if it is not square.
    """
    square = Matrix(matrix)

    if square.rows != square.columns:
        raise ValueError(
            f"Cannot get the trace of a {square.rows}x{square.columns} matrix.",
        )

    return sum(square[index][index] for index in range(square.rows))


# **************************************************************************************


def get_matrix_determinant(matrix: Matrix[N, N]) -> float:
    """
    Get the determinant of a square matrix of any size.

    2x2 and 3x3 matrices use the closed-form cofactor expansion. Larger matrices are
    reduced to upper-triangular form by Gaussian elimination with partial pivoting,
    (an LU decomposition), whose determinant is the product of its diagonal.

    Args:
        matrix (Matrix[N, N]): The square matrix to get the determinant of.

    Returns:
        float: The determinant of the matrix.

    Raises:
        ValueError: If the matrix is not rectangular, or if it is not square.
    """
    square = Matrix(matrix)

    if square.rows != square.columns:
        raise ValueError(
            f"Cannot get the determinant of a {square.rows}x{square.columns} matrix.",
        )

    if square.rows == 2:
        return square[0][0] * square[1][1] - square[0][1] * square[1][0]

    if square.rows == 3:
        (a, b, c), (d, e, f), (g, h, i) = square

        # Expand along the first row by cofactors, e.g., a(ei − fh) − b(di − fg) + c(dh − eg):
        return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)

    size = square.rows

    rows = [list(row) for row in square]

    determinant = 1.0

    for k in range(size):
        # Partial pivoting: swap up the row with the largest magnitude in column k:
        pivot = max(range(k, size), key=lambda row: abs(rows[row][k]))

        if rows[pivot][k] == 0.0:
            return 0.0

        if pivot != k:
            rows[k], rows[pivot] = rows[pivot], rows[k]
            # Each row swap flips the sign of the determinant:
            determinant = -determinant

        determinant *= rows[k][k]

        # Eliminate the entries below the pivot:
        for row in range(k + 1, size):
            factor = rows[row][k] / rows[k][k]

            for column in range(k + 1, size):
                rows[row][column] -= factor * rows[k][column]

    return determinant


# **************************************************************************************


def get_matrix_inverse(matrix: Matrix[N, N]) -> Matrix[N, N]:
    """
    Get the inverse of a square matrix of any size.

    2x2 and 3x3 matrices use the closed form, (the adjugate divided by the
    determinant). Other sizes use Gauss-Jordan elimination with partial pivoting on
    the matrix augmented with the identity.

    Args:
        matrix (Matrix[N, N]): The square matrix to invert.

    Returns:
        Matrix[N, N]: The inverse of the matrix, (same size as matrix).

    Raises:
        ValueError: If the matrix is not rectangular, if it is not square, or if it
        is singular.
    """
    square = Matrix(matrix)

    if square.rows != square.columns:
        raise ValueError(
            f"Cannot get the inverse of a {square.rows}x{square.columns} matrix.",
        )

    if square.rows in (2, 3):
        determinant = get_matrix_determinant(square)

        if isclose(determinant, 0.0, abs_tol=float_info.epsilon):
            raise ValueError("Cannot get the inverse of a singular matrix.")

    if square.rows == 2:
        (a, b), (c, d) = square

        return Matrix(
            (
                (d / determinant, -b / determinant),
                (-c / determinant, a / determinant),
            )
        )

    if square.rows == 3:
        (a, b, c), (d, e, f), (g, h, i) = square

        # The inverse is the transpose of the cofactor matrix divided by the determinant:
        return Matrix(
            (
                (
                    (e * i - f * h) / determinant,
                    (c * h - b * i) / determinant,
                    (b * f - c * e) / determinant,
                ),
                (
                    (f * g - d * i) / determinant,
                    (a * i - c * g) / determinant,
                    (c * d - a * f) / determinant,
                ),
                (
                    (d * h - e * g) / determinant,
                    (b * g - a * h) / determinant,
                    (a * e - b * d) / determinant,
                ),
            )
        )

    size = square.rows

    # A pivot this close to zero, relative to the size and scale of the matrix, means
    # the matrix is singular to within floating point precision:
    tolerance = (
        size * float_info.epsilon * max(abs(value) for row in square for value in row)
    )

    # Augment the matrix with the identity, e.g., [A | I], then reduce A to I so that
    # the right-hand half becomes the inverse, e.g., [I | A⁻¹]:
    rows = [
        list(row) + [1.0 if column == index else 0.0 for column in range(size)]
        for index, row in enumerate(square)
    ]

    for k in range(size):
        # Partial pivoting: swap up the row with the largest magnitude in column k:
        pivot = max(range(k, size), key=lambda row: abs(rows[row][k]))

        if abs(rows[pivot][k]) <= tolerance:
            raise ValueError("Cannot get the inverse of a singular matrix.")

        rows[k], rows[pivot] = rows[pivot], rows[k]

        # Normalise the pivot row so that its pivot element is one:
        scale = rows[k][k]

        rows[k] = [value / scale for value in rows[k]]

        # Eliminate column k from every other row, (above and below the pivot):
        for row in range(size):
            if row != k:
                factor = rows[row][k]

                rows[row] = [
                    value - factor * pivot_value
                    for value, pivot_value in zip(rows[row], rows[k])
                ]

    return Matrix(row[size:] for row in rows)


# **************************************************************************************


@overload
def get_matrix_vector_product(matrix: Matrix[R, C], vector: Vector[C]) -> Vector[R]: ...


@overload
def get_matrix_vector_product(
    matrix: Matrix3x3, vector: CartesianCoordinate
) -> CartesianCoordinate: ...


def get_matrix_vector_product(
    matrix: Matrix, vector: Union[Vector, CartesianCoordinate]
) -> Union[Vector, CartesianCoordinate]:
    """
    Multiply an R x C matrix by a vector of C components, (treated as a column).

    Args:
        matrix (Matrix[R, C]): The matrix, (R rows by C columns).
        vector (Vector[C] | CartesianCoordinate): The vector of C components, or a
        CartesianCoordinate when the matrix is 3x3.

    Returns:
        Vector[R] | CartesianCoordinate: The product, a Vector of R components, or a
        CartesianCoordinate when given a CartesianCoordinate.

    Raises:
        ValueError: If the matrix is not rectangular, if the number of columns does
        not equal the number of components, or if a CartesianCoordinate is given with
        a matrix that is not 3x3.
    """
    left = Matrix(matrix)

    if isinstance(vector, tuple):
        column = Vector(vector)

        if left.columns != column.size:
            raise ValueError(
                f"Cannot multiply a {left.rows}x{left.columns} matrix by a "
                f"{column.size}-dimensional vector."
            )

        # Each component is the dot product of a row of the matrix with the vector:
        return Vector(sum(a * b for a, b in zip(row, column)) for row in left)

    if left.rows != 3 or left.columns != 3:
        raise ValueError(
            f"Cannot multiply a {left.rows}x{left.columns} matrix by a "
            "CartesianCoordinate, (the matrix must be 3x3)."
        )

    product = get_matrix_vector_product(
        left, Vector(x=vector["x"], y=vector["y"], z=vector["z"])
    )

    return CartesianCoordinate(x=product.x, y=product.y, z=product.z)


# **************************************************************************************
