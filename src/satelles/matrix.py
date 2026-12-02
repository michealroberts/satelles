# **************************************************************************************

# @package        satelles
# @license        MIT License Copyright (c) 2025 Michael J. Roberts

# **************************************************************************************

from math import cos, isclose, radians, sin
from sys import float_info
from typing import Generic, Iterable, Literal, Tuple, TypeVar, Union, overload

# **************************************************************************************

R = TypeVar("R", bound=int)

C = TypeVar("C", bound=int)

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


@overload
def multiply(i: Matrix2x2, j: Matrix2x2) -> Matrix2x2: ...


@overload
def multiply(i: Matrix3x3, j: Matrix3x3) -> Matrix3x3: ...


def multiply(
    i: Union[Matrix2x2, Matrix3x3],
    j: Union[Matrix2x2, Matrix3x3],
) -> Union[Matrix2x2, Matrix3x3]:
    """
    Multiply two 2x2 or two 3x3 matrices.

    Args:
        i (Matrix2x2 | Matrix3x3): The left-hand matrix.
        j (Matrix2x2 | Matrix3x3): The right-hand matrix, (same size as i).

    Returns:
        Matrix2x2 | Matrix3x3: The product of the two matrices, (same size as i).

    Raises:
        ValueError: If the two matrices are not the same size.
    """
    if len(i) == 2 and len(j) == 2:
        return Matrix2x2(
            (
                (
                    i[0][0] * j[0][0] + i[0][1] * j[1][0],
                    i[0][0] * j[0][1] + i[0][1] * j[1][1],
                ),
                (
                    i[1][0] * j[0][0] + i[1][1] * j[1][0],
                    i[1][0] * j[0][1] + i[1][1] * j[1][1],
                ),
            )
        )

    if len(i) != 3 or len(j) != 3:
        raise ValueError(
            f"Cannot multiply a {len(i)}x{len(i)} matrix by a {len(j)}x{len(j)} matrix."
        )

    return Matrix3x3(
        (
            (
                i[0][0] * j[0][0] + i[0][1] * j[1][0] + i[0][2] * j[2][0],
                i[0][0] * j[0][1] + i[0][1] * j[1][1] + i[0][2] * j[2][1],
                i[0][0] * j[0][2] + i[0][1] * j[1][2] + i[0][2] * j[2][2],
            ),
            (
                i[1][0] * j[0][0] + i[1][1] * j[1][0] + i[1][2] * j[2][0],
                i[1][0] * j[0][1] + i[1][1] * j[1][1] + i[1][2] * j[2][1],
                i[1][0] * j[0][2] + i[1][1] * j[1][2] + i[1][2] * j[2][2],
            ),
            (
                i[2][0] * j[0][0] + i[2][1] * j[1][0] + i[2][2] * j[2][0],
                i[2][0] * j[0][1] + i[2][1] * j[1][1] + i[2][2] * j[2][1],
                i[2][0] * j[0][2] + i[2][1] * j[1][2] + i[2][2] * j[2][2],
            ),
        )
    )


# **************************************************************************************


@overload
def get_identity_matrix(size: Literal[2]) -> Matrix2x2: ...


@overload
def get_identity_matrix(size: Literal[3]) -> Matrix3x3: ...


def get_identity_matrix(size: Literal[2, 3]) -> Union[Matrix2x2, Matrix3x3]:
    """
    Create a 2x2 or 3x3 identity matrix.

    Args:
        size (Literal[2, 3]): The number of rows (and columns) of the matrix.

    Returns:
        Matrix2x2 | Matrix3x3: The identity matrix of the requested size.

    Raises:
        ValueError: If the size is not 2 or 3.
    """
    if size == 2:
        return Matrix2x2(
            (
                (1.0, 0.0),
                (0.0, 1.0),
            )
        )

    if size == 3:
        return Matrix3x3(
            (
                (1.0, 0.0, 0.0),
                (0.0, 1.0, 0.0),
                (0.0, 0.0, 1.0),
            )
        )

    raise ValueError(f"Cannot create a {size}x{size} identity matrix.")


# **************************************************************************************


@overload
def get_matrix_transpose(matrix: Matrix2x2) -> Matrix2x2: ...


@overload
def get_matrix_transpose(matrix: Matrix3x3) -> Matrix3x3: ...


def get_matrix_transpose(
    matrix: Union[Matrix2x2, Matrix3x3],
) -> Union[Matrix2x2, Matrix3x3]:
    """
    Transpose a 2x2 or 3x3 matrix, (swap its rows and columns).

    Args:
        matrix (Matrix2x2 | Matrix3x3): The matrix to transpose.

    Returns:
        Matrix2x2 | Matrix3x3: The transposed matrix, (same size as matrix).

    Raises:
        ValueError: If the matrix is not 2x2 or 3x3.
    """
    if len(matrix) == 2:
        return Matrix2x2(
            (
                (matrix[0][0], matrix[1][0]),
                (matrix[0][1], matrix[1][1]),
            )
        )

    if len(matrix) != 3:
        raise ValueError(
            f"Cannot transpose a {len(matrix)}x{len(matrix)} matrix.",
        )

    return Matrix3x3(
        (
            (matrix[0][0], matrix[1][0], matrix[2][0]),
            (matrix[0][1], matrix[1][1], matrix[2][1]),
            (matrix[0][2], matrix[1][2], matrix[2][2]),
        )
    )


# **************************************************************************************


@overload
def get_matrix_sum(i: Matrix2x2, j: Matrix2x2) -> Matrix2x2: ...


@overload
def get_matrix_sum(i: Matrix3x3, j: Matrix3x3) -> Matrix3x3: ...


def get_matrix_sum(
    i: Union[Matrix2x2, Matrix3x3],
    j: Union[Matrix2x2, Matrix3x3],
) -> Union[Matrix2x2, Matrix3x3]:
    """
    Add two 2x2 or two 3x3 matrices element-wise.

    Args:
        i (Matrix2x2 | Matrix3x3): The left-hand matrix.
        j (Matrix2x2 | Matrix3x3): The right-hand matrix, (same size as i).

    Returns:
        Matrix2x2 | Matrix3x3: The sum of the two matrices, (same size as i).

    Raises:
        ValueError: If the matrices are not the same size, or not 2x2 or 3x3.
    """
    if len(i) == 2 and len(j) == 2:
        return Matrix2x2(
            (
                (i[0][0] + j[0][0], i[0][1] + j[0][1]),
                (i[1][0] + j[1][0], i[1][1] + j[1][1]),
            )
        )

    if len(i) != 3 or len(j) != 3:
        raise ValueError(
            f"Cannot add a {len(i)}x{len(i)} matrix to a {len(j)}x{len(j)} matrix.",
        )

    return Matrix3x3(
        (
            (i[0][0] + j[0][0], i[0][1] + j[0][1], i[0][2] + j[0][2]),
            (i[1][0] + j[1][0], i[1][1] + j[1][1], i[1][2] + j[1][2]),
            (i[2][0] + j[2][0], i[2][1] + j[2][1], i[2][2] + j[2][2]),
        )
    )


# **************************************************************************************


@overload
def get_matrix_difference(i: Matrix2x2, j: Matrix2x2) -> Matrix2x2: ...


@overload
def get_matrix_difference(i: Matrix3x3, j: Matrix3x3) -> Matrix3x3: ...


def get_matrix_difference(
    i: Union[Matrix2x2, Matrix3x3],
    j: Union[Matrix2x2, Matrix3x3],
) -> Union[Matrix2x2, Matrix3x3]:
    """
    Subtract one 2x2 or 3x3 matrix from another element-wise, (i - j).

    Args:
        i (Matrix2x2 | Matrix3x3): The left-hand matrix, (the minuend).
        j (Matrix2x2 | Matrix3x3): The right-hand matrix, (the subtrahend, same size as i).

    Returns:
        Matrix2x2 | Matrix3x3: The difference of the two matrices, (same size as i).

    Raises:
        ValueError: If the matrices are not the same size, or not 2x2 or 3x3.
    """
    if len(i) == 2 and len(j) == 2:
        return Matrix2x2(
            (
                (i[0][0] - j[0][0], i[0][1] - j[0][1]),
                (i[1][0] - j[1][0], i[1][1] - j[1][1]),
            )
        )

    if len(i) != 3 or len(j) != 3:
        raise ValueError(
            f"Cannot subtract a {len(j)}x{len(j)} matrix from a {len(i)}x{len(i)} matrix.",
        )

    return Matrix3x3(
        (
            (i[0][0] - j[0][0], i[0][1] - j[0][1], i[0][2] - j[0][2]),
            (i[1][0] - j[1][0], i[1][1] - j[1][1], i[1][2] - j[1][2]),
            (i[2][0] - j[2][0], i[2][1] - j[2][1], i[2][2] - j[2][2]),
        )
    )


# **************************************************************************************


@overload
def get_scaled_matrix(matrix: Matrix2x2, scale: float) -> Matrix2x2: ...


@overload
def get_scaled_matrix(matrix: Matrix3x3, scale: float) -> Matrix3x3: ...


def get_scaled_matrix(
    matrix: Union[Matrix2x2, Matrix3x3],
    scale: float,
) -> Union[Matrix2x2, Matrix3x3]:
    """
    Multiply every element of a 2x2 or 3x3 matrix by a scalar.

    Args:
        matrix (Matrix2x2 | Matrix3x3): The matrix to scale.
        scale (float): The scalar to multiply each element by.

    Returns:
        Matrix2x2 | Matrix3x3: The scaled matrix, (same size as matrix).

    Raises:
        ValueError: If the matrix is not 2x2 or 3x3.
    """
    if len(matrix) == 2:
        return Matrix2x2(
            (
                (matrix[0][0] * scale, matrix[0][1] * scale),
                (matrix[1][0] * scale, matrix[1][1] * scale),
            )
        )

    if len(matrix) != 3:
        raise ValueError(
            f"Cannot scale a {len(matrix)}x{len(matrix)} matrix.",
        )

    return Matrix3x3(
        (
            (matrix[0][0] * scale, matrix[0][1] * scale, matrix[0][2] * scale),
            (matrix[1][0] * scale, matrix[1][1] * scale, matrix[1][2] * scale),
            (matrix[2][0] * scale, matrix[2][1] * scale, matrix[2][2] * scale),
        )
    )


# **************************************************************************************


def get_matrix_trace(matrix: Union[Matrix2x2, Matrix3x3]) -> float:
    """
    Get the trace of a 2x2 or 3x3 matrix, (the sum of its diagonal elements).

    Args:
        matrix (Matrix2x2 | Matrix3x3): The matrix to get the trace of.

    Returns:
        float: The sum of the elements on the leading diagonal.

    Raises:
        ValueError: If the matrix is not 2x2 or 3x3.
    """
    if len(matrix) == 2:
        return matrix[0][0] + matrix[1][1]

    if len(matrix) != 3:
        raise ValueError(
            f"Cannot get the trace of a {len(matrix)}x{len(matrix)} matrix.",
        )

    return matrix[0][0] + matrix[1][1] + matrix[2][2]


# **************************************************************************************


def get_matrix_determinant(matrix: Union[Matrix2x2, Matrix3x3]) -> float:
    """
    Get the determinant of a 2x2 or 3x3 matrix.

    Args:
        matrix (Matrix2x2 | Matrix3x3): The matrix to get the determinant of.

    Returns:
        float: The determinant of the matrix.

    Raises:
        ValueError: If the matrix is not 2x2 or 3x3.
    """
    if len(matrix) == 2:
        return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]

    if len(matrix) != 3:
        raise ValueError(
            f"Cannot get the determinant of a {len(matrix)}x{len(matrix)} matrix.",
        )

    (a, b, c), (d, e, f), (g, h, i) = matrix

    # Expand along the first row by cofactors, e.g., a(ei − fh) − b(di − fg) + c(dh − eg):
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


# **************************************************************************************


@overload
def get_matrix_inverse(matrix: Matrix2x2) -> Matrix2x2: ...


@overload
def get_matrix_inverse(matrix: Matrix3x3) -> Matrix3x3: ...


def get_matrix_inverse(
    matrix: Union[Matrix2x2, Matrix3x3],
) -> Union[Matrix2x2, Matrix3x3]:
    """
    Get the inverse of a 2x2 or 3x3 matrix, (the adjugate divided by the determinant).

    Args:
        matrix (Matrix2x2 | Matrix3x3): The matrix to invert.

    Returns:
        Matrix2x2 | Matrix3x3: The inverse of the matrix, (same size as matrix).

    Raises:
        ValueError: If the matrix is not 2x2 or 3x3, or if it is singular.
    """
    if len(matrix) != 2 and len(matrix) != 3:
        raise ValueError(
            f"Cannot get the inverse of a {len(matrix)}x{len(matrix)} matrix.",
        )

    determinant = get_matrix_determinant(matrix)

    if isclose(determinant, 0.0, abs_tol=float_info.epsilon):
        raise ValueError("Cannot get the inverse of a singular matrix.")

    if len(matrix) == 2:
        (a, b), (c, d) = matrix

        return Matrix2x2(
            (
                (d / determinant, -b / determinant),
                (-c / determinant, a / determinant),
            )
        )

    (a, b, c), (d, e, f), (g, h, i) = matrix

    # The inverse is the transpose of the cofactor matrix divided by the determinant:
    return Matrix3x3(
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


# **************************************************************************************
