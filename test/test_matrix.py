# **************************************************************************************

# @package        satelles
# @license        MIT License Copyright (c) 2025 Michael J. Roberts

# **************************************************************************************

import unittest
from math import cos, radians
from typing import Literal

import satelles
from satelles.common import CartesianCoordinate
from satelles.matrix import (
    Matrix,
    Matrix2x2,
    Matrix3x3,
    get_identity_matrix,
    get_matrix_determinant,
    get_matrix_difference,
    get_matrix_inverse,
    get_matrix_sum,
    get_matrix_trace,
    get_matrix_transpose,
    get_matrix_vector_product,
    get_rotation_matrix_x,
    get_rotation_matrix_y,
    get_rotation_matrix_z,
    get_scaled_matrix,
    multiply,
)
from satelles.vector import Vector

# **************************************************************************************


class TestGetRotationMatrixX(unittest.TestCase):
    def test_get_rotation_matrix_x_0(self) -> None:
        matrix = get_rotation_matrix_x(0.0)

        expected = (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        )

        for row, expected_row in zip(matrix, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_rotation_matrix_x_90(self) -> None:
        matrix = get_rotation_matrix_x(90.0)

        expected = (
            (1.0, 0.0, 0.0),
            (0.0, 0.0, -1.0),
            (0.0, 1.0, 0.0),
        )

        for row, expected_row in zip(matrix, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_rotation_matrix_x_180(self) -> None:
        matrix = get_rotation_matrix_x(180.0)

        expected = (
            (1.0, 0.0, 0.0),
            (0.0, -1.0, 0.0),
            (0.0, 0.0, -1.0),
        )

        for row, expected_row in zip(matrix, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_rotation_matrix_x_returns_matrix_3x3(self) -> None:
        matrix = get_rotation_matrix_x(30.0)

        self.assertIsInstance(matrix, Matrix)
        self.assertEqual((matrix.rows, matrix.columns), (3, 3))


# **************************************************************************************


class TestGetRotationMatrixY(unittest.TestCase):
    def test_get_rotation_matrix_y_0(self) -> None:
        matrix = get_rotation_matrix_y(0.0)

        expected = (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        )

        for row, expected_row in zip(matrix, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_rotation_matrix_y_90(self) -> None:
        matrix = get_rotation_matrix_y(90.0)

        expected = (
            (0.0, 0.0, 1.0),
            (0.0, 1.0, 0.0),
            (-1.0, 0.0, 0.0),
        )

        for row, expected_row in zip(matrix, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_rotation_matrix_y_minus_90(self) -> None:
        matrix = get_rotation_matrix_y(-90.0)

        expected = (
            (0.0, 0.0, -1.0),
            (0.0, 1.0, 0.0),
            (1.0, 0.0, 0.0),
        )

        for row, expected_row in zip(matrix, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_rotation_matrix_y_returns_matrix_3x3(self) -> None:
        matrix = get_rotation_matrix_y(30.0)

        self.assertIsInstance(matrix, Matrix)
        self.assertEqual((matrix.rows, matrix.columns), (3, 3))


# **************************************************************************************


class TestGetRotationMatrixZ(unittest.TestCase):
    def test_get_rotation_matrix_z_0(self) -> None:
        matrix = get_rotation_matrix_z(0.0)

        expected = (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        )

        for row, expected_row in zip(matrix, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_rotation_matrix_z_90(self) -> None:
        matrix = get_rotation_matrix_z(90.0)

        expected = (
            (0.0, -1.0, 0.0),
            (1.0, 0.0, 0.0),
            (0.0, 0.0, 1.0),
        )

        for row, expected_row in zip(matrix, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_rotation_matrix_z_180(self) -> None:
        matrix = get_rotation_matrix_z(180.0)

        expected = (
            (-1.0, 0.0, 0.0),
            (0.0, -1.0, 0.0),
            (0.0, 0.0, 1.0),
        )

        for row, expected_row in zip(matrix, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_rotation_matrix_z_returns_matrix_3x3(self) -> None:
        matrix = get_rotation_matrix_z(30.0)

        self.assertIsInstance(matrix, Matrix)
        self.assertEqual((matrix.rows, matrix.columns), (3, 3))


# **************************************************************************************


class TestMultiply(unittest.TestCase):
    def test_multiply_by_identity_returns_original(self) -> None:
        identity = (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        )

        matrix = get_rotation_matrix_z(90.0)

        self.assertEqual(multiply(identity, matrix), matrix)
        self.assertEqual(multiply(matrix, identity), matrix)

    def test_multiply_identity_by_identity_returns_identity(self) -> None:
        identity = (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        )

        result = multiply(identity, identity)

        for row, expected_row in zip(result, identity):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_multiply_composes_z_90_and_y_90(self) -> None:
        result = multiply(
            get_rotation_matrix_z(90.0),
            get_rotation_matrix_y(90.0),
        )

        expected = (
            (0.0, -1.0, 0.0),
            (0.0, 0.0, 1.0),
            (-1.0, 0.0, 0.0),
        )

        for row, expected_row in zip(result, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_multiply_3x3_returns_matrix(self) -> None:
        result = multiply(get_rotation_matrix_z(90.0), get_rotation_matrix_y(90.0))

        self.assertIsInstance(result, Matrix)
        self.assertEqual((result.rows, result.columns), (3, 3))

    def test_multiply_plain_tuples_returns_matrix(self) -> None:
        identity = (
            (1.0, 0.0, 0.0),
            (0.0, 1.0, 0.0),
            (0.0, 0.0, 1.0),
        )

        self.assertIsInstance(multiply(identity, identity), Matrix)

    def test_multiply_2x3_by_3x2_returns_2x2_product(self) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        j = (
            (7.0, 8.0),
            (9.0, 10.0),
            (11.0, 12.0),
        )

        expected = (
            (58.0, 64.0),
            (139.0, 154.0),
        )

        self.assertEqual(multiply(i, j), expected)

    def test_multiply_3x2_by_2x3_returns_3x3_product(self) -> None:
        i = (
            (7.0, 8.0),
            (9.0, 10.0),
            (11.0, 12.0),
        )

        j = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        expected = (
            (39.0, 54.0, 69.0),
            (49.0, 68.0, 87.0),
            (59.0, 82.0, 105.0),
        )

        self.assertEqual(multiply(i, j), expected)

    def test_multiply_non_square_returns_matrix_of_outer_sizes(self) -> None:
        i = Matrix(
            (
                (1.0, 2.0, 3.0),
                (4.0, 5.0, 6.0),
            )
        )

        j = Matrix(
            (
                (1.0, 0.0, 0.0, 0.0),
                (0.0, 1.0, 0.0, 0.0),
                (0.0, 0.0, 1.0, 0.0),
            )
        )

        result = multiply(i, j)

        self.assertIsInstance(result, Matrix)
        self.assertEqual((result.rows, result.columns), (2, 4))

    def test_multiply_4x4_by_reversal_reverses_columns(self) -> None:
        i = (
            (1.0, 2.0, 3.0, 4.0),
            (5.0, 6.0, 7.0, 8.0),
            (9.0, 10.0, 11.0, 12.0),
            (13.0, 14.0, 15.0, 16.0),
        )

        reversal = (
            (0.0, 0.0, 0.0, 1.0),
            (0.0, 0.0, 1.0, 0.0),
            (0.0, 1.0, 0.0, 0.0),
            (1.0, 0.0, 0.0, 0.0),
        )

        expected = (
            (4.0, 3.0, 2.0, 1.0),
            (8.0, 7.0, 6.0, 5.0),
            (12.0, 11.0, 10.0, 9.0),
            (16.0, 15.0, 14.0, 13.0),
        )

        self.assertEqual(multiply(i, reversal), expected)

    def test_multiply_6x6_by_identity_returns_original(self) -> None:
        identity = tuple(
            tuple(1.0 if row == column else 0.0 for column in range(6))
            for row in range(6)
        )

        matrix = tuple(
            tuple(float(6 * row + column) for column in range(6)) for row in range(6)
        )

        self.assertEqual(multiply(identity, matrix), matrix)
        self.assertEqual(multiply(matrix, identity), matrix)

    def test_multiply_row_by_column_returns_1x1_dot_product(self) -> None:
        row = ((1.0, 2.0, 3.0),)

        column = (
            (4.0,),
            (5.0,),
            (6.0,),
        )

        self.assertEqual(multiply(row, column), ((32.0,),))

    def test_multiply_column_by_row_returns_outer_product(self) -> None:
        column = (
            (1.0,),
            (2.0,),
        )

        row = ((3.0, 4.0, 5.0),)

        expected = (
            (3.0, 4.0, 5.0),
            (6.0, 8.0, 10.0),
        )

        self.assertEqual(multiply(column, row), expected)

    def test_multiply_inner_size_mismatch_raises_value_error(self) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            multiply(i, i)

    def test_multiply_ragged_matrix_raises_value_error(self) -> None:
        i = (
            (1.0, 2.0),
            (3.0,),
        )

        j = (
            (1.0, 0.0),
            (0.0, 1.0),
        )

        with self.assertRaises(ValueError):
            multiply(i, j)

        with self.assertRaises(ValueError):
            multiply(j, i)


# **************************************************************************************


class TestMatrix2x2(unittest.TestCase):
    def test_matrix_2x2_is_tuple_of_two_float_pairs(self) -> None:
        self.assertEqual(
            Matrix2x2,
            Matrix[Literal[2], Literal[2]],
        )

    def test_matrix_2x2_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.Matrix2x2, Matrix2x2)
        self.assertIn("Matrix2x2", satelles.__all__)

    def test_matrix_2x2_annotates_2x2_tuple(self) -> None:
        matrix: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        self.assertEqual(len(matrix), 2)

        for row in matrix:
            self.assertEqual(len(row), 2)


# **************************************************************************************


class TestMatrix3x3(unittest.TestCase):
    def test_matrix_3x3_is_matrix_of_three_rows_and_three_columns(self) -> None:
        self.assertEqual(
            Matrix3x3,
            Matrix[Literal[3], Literal[3]],
        )

    def test_matrix_3x3_constructs_matrix(self) -> None:
        matrix = Matrix3x3(
            (
                (1.0, 0.0, 0.0),
                (0.0, 1.0, 0.0),
                (0.0, 0.0, 1.0),
            )
        )

        self.assertIsInstance(matrix, Matrix)
        self.assertEqual((matrix.rows, matrix.columns), (3, 3))

    def test_matrix_3x3_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.Matrix3x3, Matrix3x3)
        self.assertIn("Matrix3x3", satelles.__all__)


# **************************************************************************************


class TestMultiply2x2(unittest.TestCase):
    def test_multiply_2x2_by_identity_returns_original(self) -> None:
        identity: Matrix2x2 = (
            (1.0, 0.0),
            (0.0, 1.0),
        )

        matrix: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        self.assertEqual(multiply(identity, matrix), matrix)
        self.assertEqual(multiply(matrix, identity), matrix)

    def test_multiply_2x2_identity_by_identity_returns_identity(self) -> None:
        identity: Matrix2x2 = (
            (1.0, 0.0),
            (0.0, 1.0),
        )

        self.assertEqual(multiply(identity, identity), identity)

    def test_multiply_2x2_returns_product(self) -> None:
        i: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        j: Matrix2x2 = (
            (5.0, 6.0),
            (7.0, 8.0),
        )

        self.assertEqual(
            multiply(i, j),
            (
                (19.0, 22.0),
                (43.0, 50.0),
            ),
        )

    def test_multiply_2x2_is_not_commutative(self) -> None:
        i: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        j: Matrix2x2 = (
            (5.0, 6.0),
            (7.0, 8.0),
        )

        self.assertEqual(
            multiply(j, i),
            (
                (23.0, 34.0),
                (31.0, 46.0),
            ),
        )

    def test_multiply_mismatched_sizes_raises_value_error(self) -> None:
        i: Matrix2x2 = (
            (1.0, 0.0),
            (0.0, 1.0),
        )

        j = get_rotation_matrix_z(90.0)

        with self.assertRaises(ValueError):
            multiply(i, j)  # type: ignore

        with self.assertRaises(ValueError):
            multiply(j, i)  # type: ignore

    def test_multiply_2x2_returns_matrix(self) -> None:
        i = ((1.0, 2.0), (3.0, 4.0))

        result = multiply(i, i)

        self.assertIsInstance(result, Matrix)
        self.assertEqual((result.rows, result.columns), (2, 2))


# **************************************************************************************


class TestGetIdentityMatrix(unittest.TestCase):
    def test_get_identity_matrix_2x2(self) -> None:
        self.assertEqual(
            get_identity_matrix(2),
            (
                (1.0, 0.0),
                (0.0, 1.0),
            ),
        )

    def test_get_identity_matrix_3x3(self) -> None:
        self.assertEqual(
            get_identity_matrix(3),
            (
                (1.0, 0.0, 0.0),
                (0.0, 1.0, 0.0),
                (0.0, 0.0, 1.0),
            ),
        )

    def test_get_identity_matrix_2x2_is_multiplicative_identity(self) -> None:
        matrix: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        self.assertEqual(multiply(get_identity_matrix(2), matrix), matrix)
        self.assertEqual(multiply(matrix, get_identity_matrix(2)), matrix)

    def test_get_identity_matrix_3x3_is_multiplicative_identity(self) -> None:
        matrix = get_rotation_matrix_z(90.0)

        self.assertEqual(multiply(get_identity_matrix(3), matrix), matrix)
        self.assertEqual(multiply(matrix, get_identity_matrix(3)), matrix)

    def test_get_identity_matrix_invalid_size_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            get_identity_matrix(0)  # type: ignore

        with self.assertRaises(ValueError):
            get_identity_matrix(-1)  # type: ignore

    def test_get_identity_matrix_returns_matrix(self) -> None:
        self.assertIsInstance(get_identity_matrix(2), Matrix)
        self.assertIsInstance(get_identity_matrix(3), Matrix)

    def test_get_identity_matrix_1x1(self) -> None:
        self.assertEqual(get_identity_matrix(1), ((1.0,),))

    def test_get_identity_matrix_4x4(self) -> None:
        self.assertEqual(
            get_identity_matrix(4),
            (
                (1.0, 0.0, 0.0, 0.0),
                (0.0, 1.0, 0.0, 0.0),
                (0.0, 0.0, 1.0, 0.0),
                (0.0, 0.0, 0.0, 1.0),
            ),
        )

    def test_get_identity_matrix_6x6_is_multiplicative_identity(self) -> None:
        matrix = tuple(
            tuple(float(6 * row + column) for column in range(6)) for row in range(6)
        )

        self.assertEqual(multiply(get_identity_matrix(6), matrix), matrix)
        self.assertEqual(multiply(matrix, get_identity_matrix(6)), matrix)

    def test_get_identity_matrix_any_size_returns_square_matrix(self) -> None:
        for size in (1, 4, 6, 9):
            matrix = get_identity_matrix(size)

            self.assertIsInstance(matrix, Matrix)
            self.assertEqual((matrix.rows, matrix.columns), (size, size))

    def test_get_identity_matrix_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.get_identity_matrix, get_identity_matrix)
        self.assertIn("get_identity_matrix", satelles.__all__)


# **************************************************************************************


class TestGetMatrixTranspose(unittest.TestCase):
    def test_get_matrix_transpose_2x2(self) -> None:
        matrix: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        self.assertEqual(
            get_matrix_transpose(matrix),
            (
                (1.0, 3.0),
                (2.0, 4.0),
            ),
        )

    def test_get_matrix_transpose_3x3(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        self.assertEqual(
            get_matrix_transpose(matrix),
            (
                (1.0, 4.0, 7.0),
                (2.0, 5.0, 8.0),
                (3.0, 6.0, 9.0),
            ),
        )

    def test_get_matrix_transpose_of_transpose_returns_original(self) -> None:
        matrix_2x2: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        matrix_3x3 = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        self.assertEqual(
            get_matrix_transpose(get_matrix_transpose(matrix_2x2)),
            matrix_2x2,
        )

        self.assertEqual(
            get_matrix_transpose(get_matrix_transpose(matrix_3x3)),
            matrix_3x3,
        )

    def test_get_matrix_transpose_of_identity_returns_identity(self) -> None:
        self.assertEqual(
            get_matrix_transpose(get_identity_matrix(2)),
            get_identity_matrix(2),
        )

        self.assertEqual(
            get_matrix_transpose(get_identity_matrix(3)),
            get_identity_matrix(3),
        )

    def test_get_matrix_transpose_of_rotation_is_inverse_rotation(self) -> None:
        result = get_matrix_transpose(get_rotation_matrix_z(30.0))

        expected = get_rotation_matrix_z(-30.0)

        for row, expected_row in zip(result, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_matrix_transpose_of_rotation_times_rotation_is_identity(
        self,
    ) -> None:
        rotation = get_rotation_matrix_x(42.0)

        result = multiply(rotation, get_matrix_transpose(rotation))

        for row, expected_row in zip(result, get_identity_matrix(3)):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_matrix_transpose_invalid_size_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0,),
        )

        with self.assertRaises(ValueError):
            get_matrix_transpose(matrix)  # type: ignore

    def test_get_matrix_transpose_returns_matrix(self) -> None:
        i = ((1.0, 2.0), (3.0, 4.0))

        j = get_rotation_matrix_z(30.0)

        self.assertIsInstance(get_matrix_transpose(i), Matrix)
        self.assertIsInstance(get_matrix_transpose(j), Matrix)

    def test_get_matrix_transpose_2x3_returns_3x2(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        self.assertEqual(
            get_matrix_transpose(matrix),
            (
                (1.0, 4.0),
                (2.0, 5.0),
                (3.0, 6.0),
            ),
        )

    def test_get_matrix_transpose_column_returns_row(self) -> None:
        column = (
            (1.0,),
            (2.0,),
            (3.0,),
        )

        self.assertEqual(get_matrix_transpose(column), ((1.0, 2.0, 3.0),))

    def test_get_matrix_transpose_1x1_returns_original(self) -> None:
        self.assertEqual(get_matrix_transpose(((7.0,),)), ((7.0,),))

    def test_get_matrix_transpose_4x4(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0, 4.0),
            (5.0, 6.0, 7.0, 8.0),
            (9.0, 10.0, 11.0, 12.0),
            (13.0, 14.0, 15.0, 16.0),
        )

        self.assertEqual(
            get_matrix_transpose(matrix),
            (
                (1.0, 5.0, 9.0, 13.0),
                (2.0, 6.0, 10.0, 14.0),
                (3.0, 7.0, 11.0, 15.0),
                (4.0, 8.0, 12.0, 16.0),
            ),
        )

    def test_get_matrix_transpose_of_transpose_of_non_square_returns_original(
        self,
    ) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0, 4.0),
            (5.0, 6.0),
            (7.0, 8.0),
        )

        self.assertEqual(get_matrix_transpose(get_matrix_transpose(matrix)), matrix)

    def test_get_matrix_transpose_swaps_rows_and_columns(self) -> None:
        matrix = Matrix(tuple(tuple(float(c) for c in range(5)) for _ in range(2)))

        result = get_matrix_transpose(matrix)

        self.assertIsInstance(result, Matrix)
        self.assertEqual((result.rows, result.columns), (5, 2))

    def test_get_matrix_transpose_of_product_is_reversed_product_of_transposes(
        self,
    ) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        j = (
            (1.0, 0.0, 2.0, 1.0),
            (0.0, 1.0, 1.0, 3.0),
            (2.0, 1.0, 0.0, 1.0),
        )

        self.assertEqual(
            get_matrix_transpose(multiply(i, j)),
            multiply(get_matrix_transpose(j), get_matrix_transpose(i)),
        )

    def test_get_matrix_transpose_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.get_matrix_transpose, get_matrix_transpose)
        self.assertIn("get_matrix_transpose", satelles.__all__)


# **************************************************************************************


class TestGetMatrixSum(unittest.TestCase):
    def test_get_matrix_sum_2x2(self) -> None:
        i: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        j: Matrix2x2 = (
            (5.0, 6.0),
            (7.0, 8.0),
        )

        self.assertEqual(
            get_matrix_sum(i, j),
            (
                (6.0, 8.0),
                (10.0, 12.0),
            ),
        )

    def test_get_matrix_sum_3x3(self) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        j = (
            (9.0, 8.0, 7.0),
            (6.0, 5.0, 4.0),
            (3.0, 2.0, 1.0),
        )

        self.assertEqual(
            get_matrix_sum(i, j),
            (
                (10.0, 10.0, 10.0),
                (10.0, 10.0, 10.0),
                (10.0, 10.0, 10.0),
            ),
        )

    def test_get_matrix_sum_is_commutative(self) -> None:
        i = (
            (1.0, -2.0, 3.5),
            (0.25, 5.0, -6.0),
            (7.0, 8.0, 0.0),
        )

        j = get_rotation_matrix_y(60.0)

        self.assertEqual(get_matrix_sum(i, j), get_matrix_sum(j, i))

    def test_get_matrix_sum_with_zero_returns_original(self) -> None:
        zero_2x2: Matrix2x2 = (
            (0.0, 0.0),
            (0.0, 0.0),
        )

        matrix_2x2: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        zero_3x3 = (
            (0.0, 0.0, 0.0),
            (0.0, 0.0, 0.0),
            (0.0, 0.0, 0.0),
        )

        matrix_3x3 = get_rotation_matrix_z(90.0)

        self.assertEqual(get_matrix_sum(matrix_2x2, zero_2x2), matrix_2x2)
        self.assertEqual(get_matrix_sum(matrix_3x3, zero_3x3), matrix_3x3)

    def test_get_matrix_sum_transpose_is_sum_of_transposes(self) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        j = get_rotation_matrix_x(45.0)

        self.assertEqual(
            get_matrix_transpose(get_matrix_sum(i, j)),
            get_matrix_sum(get_matrix_transpose(i), get_matrix_transpose(j)),
        )

    def test_get_matrix_sum_mismatched_sizes_raises_value_error(self) -> None:
        i = get_identity_matrix(2)

        j = get_identity_matrix(3)

        with self.assertRaises(ValueError):
            get_matrix_sum(i, j)  # type: ignore

        with self.assertRaises(ValueError):
            get_matrix_sum(j, i)  # type: ignore

    def test_get_matrix_sum_invalid_size_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0,),
        )

        with self.assertRaises(ValueError):
            get_matrix_sum(matrix, matrix)  # type: ignore

    def test_get_matrix_sum_returns_matrix(self) -> None:
        i = ((1.0, 2.0), (3.0, 4.0))

        j = get_rotation_matrix_z(30.0)

        self.assertIsInstance(get_matrix_sum(i, i), Matrix)
        self.assertIsInstance(get_matrix_sum(j, j), Matrix)

    def test_get_matrix_sum_2x3(self) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        j = (
            (10.0, 20.0, 30.0),
            (40.0, 50.0, 60.0),
        )

        self.assertEqual(
            get_matrix_sum(i, j),
            (
                (11.0, 22.0, 33.0),
                (44.0, 55.0, 66.0),
            ),
        )

    def test_get_matrix_sum_4x4(self) -> None:
        i = (
            (1.0, 2.0, 3.0, 4.0),
            (5.0, 6.0, 7.0, 8.0),
            (9.0, 10.0, 11.0, 12.0),
            (13.0, 14.0, 15.0, 16.0),
        )

        j = (
            (16.0, 15.0, 14.0, 13.0),
            (12.0, 11.0, 10.0, 9.0),
            (8.0, 7.0, 6.0, 5.0),
            (4.0, 3.0, 2.0, 1.0),
        )

        self.assertEqual(
            get_matrix_sum(i, j),
            (
                (17.0, 17.0, 17.0, 17.0),
                (17.0, 17.0, 17.0, 17.0),
                (17.0, 17.0, 17.0, 17.0),
                (17.0, 17.0, 17.0, 17.0),
            ),
        )

    def test_get_matrix_sum_1x1(self) -> None:
        self.assertEqual(get_matrix_sum(((2.5,),), ((-1.0,),)), ((1.5,),))

    def test_get_matrix_sum_any_size_returns_matrix_of_same_size(self) -> None:
        matrix = Matrix(tuple(tuple(1.0 for _ in range(6)) for _ in range(5)))

        result = get_matrix_sum(matrix, matrix)

        self.assertIsInstance(result, Matrix)
        self.assertEqual((result.rows, result.columns), (5, 6))

    def test_get_matrix_sum_mismatched_columns_raises_value_error(self) -> None:
        i = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        j = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_sum(i, j)

        with self.assertRaises(ValueError):
            get_matrix_sum(j, i)

    def test_get_matrix_sum_mismatched_rows_raises_value_error(self) -> None:
        i = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        j = (
            (1.0, 2.0),
            (3.0, 4.0),
            (5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_sum(i, j)

        with self.assertRaises(ValueError):
            get_matrix_sum(j, i)

    def test_get_matrix_sum_ragged_matrix_raises_value_error(self) -> None:
        i = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        j = (
            (1.0, 2.0),
            (3.0,),
        )

        with self.assertRaises(ValueError):
            get_matrix_sum(i, j)

    def test_get_matrix_sum_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.get_matrix_sum, get_matrix_sum)
        self.assertIn("get_matrix_sum", satelles.__all__)


# **************************************************************************************


class TestGetMatrixDifference(unittest.TestCase):
    def test_get_matrix_difference_2x2(self) -> None:
        i: Matrix2x2 = (
            (5.0, 6.0),
            (7.0, 8.0),
        )

        j: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        self.assertEqual(
            get_matrix_difference(i, j),
            (
                (4.0, 4.0),
                (4.0, 4.0),
            ),
        )

    def test_get_matrix_difference_3x3(self) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        j = (
            (9.0, 8.0, 7.0),
            (6.0, 5.0, 4.0),
            (3.0, 2.0, 1.0),
        )

        self.assertEqual(
            get_matrix_difference(i, j),
            (
                (-8.0, -6.0, -4.0),
                (-2.0, 0.0, 2.0),
                (4.0, 6.0, 8.0),
            ),
        )

    def test_get_matrix_difference_with_itself_returns_zero(self) -> None:
        matrix_2x2: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        matrix_3x3 = get_rotation_matrix_z(30.0)

        self.assertEqual(
            get_matrix_difference(matrix_2x2, matrix_2x2),
            (
                (0.0, 0.0),
                (0.0, 0.0),
            ),
        )

        self.assertEqual(
            get_matrix_difference(matrix_3x3, matrix_3x3),
            (
                (0.0, 0.0, 0.0),
                (0.0, 0.0, 0.0),
                (0.0, 0.0, 0.0),
            ),
        )

    def test_get_matrix_difference_with_zero_returns_original(self) -> None:
        zero_2x2: Matrix2x2 = (
            (0.0, 0.0),
            (0.0, 0.0),
        )

        matrix_2x2: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        zero_3x3 = (
            (0.0, 0.0, 0.0),
            (0.0, 0.0, 0.0),
            (0.0, 0.0, 0.0),
        )

        matrix_3x3 = get_rotation_matrix_x(90.0)

        self.assertEqual(get_matrix_difference(matrix_2x2, zero_2x2), matrix_2x2)
        self.assertEqual(get_matrix_difference(matrix_3x3, zero_3x3), matrix_3x3)

    def test_get_matrix_difference_is_anti_commutative(self) -> None:
        i = (
            (1.0, -2.0, 3.5),
            (0.25, 5.0, -6.0),
            (7.0, 8.0, 0.0),
        )

        j = (
            (2.0, 4.0, -1.0),
            (0.5, -3.0, 6.0),
            (1.0, 0.0, 9.0),
        )

        forward = get_matrix_difference(i, j)

        backward = get_matrix_difference(j, i)

        for row, backward_row in zip(forward, backward):
            for value, backward_value in zip(row, backward_row):
                self.assertEqual(value, -backward_value)

    def test_get_matrix_difference_undoes_get_matrix_sum(self) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        j = (
            (0.5, -1.0, 2.0),
            (3.0, 0.0, -4.0),
            (1.5, 2.5, -0.5),
        )

        self.assertEqual(get_matrix_difference(get_matrix_sum(i, j), j), i)

    def test_get_matrix_difference_mismatched_sizes_raises_value_error(self) -> None:
        i = get_identity_matrix(2)

        j = get_identity_matrix(3)

        with self.assertRaises(ValueError):
            get_matrix_difference(i, j)  # type: ignore

        with self.assertRaises(ValueError):
            get_matrix_difference(j, i)  # type: ignore

    def test_get_matrix_difference_invalid_size_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0,),
        )

        with self.assertRaises(ValueError):
            get_matrix_difference(matrix, matrix)  # type: ignore

    def test_get_matrix_difference_returns_matrix(self) -> None:
        i = ((1.0, 2.0), (3.0, 4.0))

        j = get_rotation_matrix_z(30.0)

        self.assertIsInstance(get_matrix_difference(i, i), Matrix)
        self.assertIsInstance(get_matrix_difference(j, j), Matrix)

    def test_get_matrix_difference_2x3(self) -> None:
        i = (
            (10.0, 20.0, 30.0),
            (40.0, 50.0, 60.0),
        )

        j = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        self.assertEqual(
            get_matrix_difference(i, j),
            (
                (9.0, 18.0, 27.0),
                (36.0, 45.0, 54.0),
            ),
        )

    def test_get_matrix_difference_4x4(self) -> None:
        i = (
            (17.0, 17.0, 17.0, 17.0),
            (17.0, 17.0, 17.0, 17.0),
            (17.0, 17.0, 17.0, 17.0),
            (17.0, 17.0, 17.0, 17.0),
        )

        j = (
            (1.0, 2.0, 3.0, 4.0),
            (5.0, 6.0, 7.0, 8.0),
            (9.0, 10.0, 11.0, 12.0),
            (13.0, 14.0, 15.0, 16.0),
        )

        self.assertEqual(
            get_matrix_difference(i, j),
            (
                (16.0, 15.0, 14.0, 13.0),
                (12.0, 11.0, 10.0, 9.0),
                (8.0, 7.0, 6.0, 5.0),
                (4.0, 3.0, 2.0, 1.0),
            ),
        )

    def test_get_matrix_difference_1x1(self) -> None:
        self.assertEqual(get_matrix_difference(((2.5,),), ((1.0,),)), ((1.5,),))

    def test_get_matrix_difference_of_itself_is_zero_for_non_square(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0, 4.0),
            (5.0, 6.0),
        )

        self.assertEqual(
            get_matrix_difference(matrix, matrix),
            (
                (0.0, 0.0),
                (0.0, 0.0),
                (0.0, 0.0),
            ),
        )

    def test_get_matrix_difference_any_size_returns_matrix_of_same_size(self) -> None:
        matrix = Matrix(tuple(tuple(1.0 for _ in range(6)) for _ in range(5)))

        result = get_matrix_difference(matrix, matrix)

        self.assertIsInstance(result, Matrix)
        self.assertEqual((result.rows, result.columns), (5, 6))

    def test_get_matrix_difference_mismatched_columns_raises_value_error(
        self,
    ) -> None:
        i = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        j = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_difference(i, j)

        with self.assertRaises(ValueError):
            get_matrix_difference(j, i)

    def test_get_matrix_difference_mismatched_rows_raises_value_error(self) -> None:
        i = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        j = (
            (1.0, 2.0),
            (3.0, 4.0),
            (5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_difference(i, j)

        with self.assertRaises(ValueError):
            get_matrix_difference(j, i)

    def test_get_matrix_difference_ragged_matrix_raises_value_error(self) -> None:
        i = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        j = (
            (1.0, 2.0),
            (3.0,),
        )

        with self.assertRaises(ValueError):
            get_matrix_difference(i, j)

    def test_get_matrix_difference_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.get_matrix_difference, get_matrix_difference)
        self.assertIn("get_matrix_difference", satelles.__all__)


# **************************************************************************************


class TestGetScaledMatrix(unittest.TestCase):
    def test_get_scaled_matrix_2x2(self) -> None:
        matrix: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        self.assertEqual(
            get_scaled_matrix(matrix, 2.0),
            (
                (2.0, 4.0),
                (6.0, 8.0),
            ),
        )

    def test_get_scaled_matrix_3x3(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        self.assertEqual(
            get_scaled_matrix(matrix, -0.5),
            (
                (-0.5, -1.0, -1.5),
                (-2.0, -2.5, -3.0),
                (-3.5, -4.0, -4.5),
            ),
        )

    def test_get_scaled_matrix_by_one_returns_original(self) -> None:
        matrix_2x2: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        matrix_3x3 = get_rotation_matrix_y(30.0)

        self.assertEqual(get_scaled_matrix(matrix_2x2, 1.0), matrix_2x2)
        self.assertEqual(get_scaled_matrix(matrix_3x3, 1.0), matrix_3x3)

    def test_get_scaled_matrix_by_zero_returns_zero(self) -> None:
        matrix_2x2: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        matrix_3x3 = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        self.assertEqual(
            get_scaled_matrix(matrix_2x2, 0.0),
            (
                (0.0, 0.0),
                (0.0, 0.0),
            ),
        )

        self.assertEqual(
            get_scaled_matrix(matrix_3x3, 0.0),
            (
                (0.0, 0.0, 0.0),
                (0.0, 0.0, 0.0),
                (0.0, 0.0, 0.0),
            ),
        )

    def test_get_scaled_matrix_of_identity_has_scale_on_diagonal(self) -> None:
        self.assertEqual(
            get_scaled_matrix(get_identity_matrix(3), 3.0),
            (
                (3.0, 0.0, 0.0),
                (0.0, 3.0, 0.0),
                (0.0, 0.0, 3.0),
            ),
        )

    def test_get_scaled_matrix_distributes_over_get_matrix_sum(self) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        j = (
            (0.5, -1.0, 2.0),
            (3.0, 0.0, -4.0),
            (1.5, 2.5, -0.5),
        )

        self.assertEqual(
            get_scaled_matrix(get_matrix_sum(i, j), 2.0),
            get_matrix_sum(get_scaled_matrix(i, 2.0), get_scaled_matrix(j, 2.0)),
        )

    def test_get_scaled_matrix_invalid_size_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0,),
        )

        with self.assertRaises(ValueError):
            get_scaled_matrix(matrix, 2.0)  # type: ignore

    def test_get_scaled_matrix_returns_matrix(self) -> None:
        i = ((1.0, 2.0), (3.0, 4.0))

        j = get_rotation_matrix_z(30.0)

        self.assertIsInstance(get_scaled_matrix(i, 2.0), Matrix)
        self.assertIsInstance(get_scaled_matrix(j, 2.0), Matrix)

    def test_get_scaled_matrix_2x3(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        self.assertEqual(
            get_scaled_matrix(matrix, 3.0),
            (
                (3.0, 6.0, 9.0),
                (12.0, 15.0, 18.0),
            ),
        )

    def test_get_scaled_matrix_4x4(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0, 4.0),
            (5.0, 6.0, 7.0, 8.0),
            (9.0, 10.0, 11.0, 12.0),
            (13.0, 14.0, 15.0, 16.0),
        )

        self.assertEqual(
            get_scaled_matrix(matrix, -0.5),
            (
                (-0.5, -1.0, -1.5, -2.0),
                (-2.5, -3.0, -3.5, -4.0),
                (-4.5, -5.0, -5.5, -6.0),
                (-6.5, -7.0, -7.5, -8.0),
            ),
        )

    def test_get_scaled_matrix_1x1(self) -> None:
        self.assertEqual(get_scaled_matrix(((4.0,),), 0.25), ((1.0,),))

    def test_get_scaled_matrix_column(self) -> None:
        column = (
            (1.0,),
            (-2.0,),
            (3.0,),
        )

        self.assertEqual(
            get_scaled_matrix(column, 2.0),
            (
                (2.0,),
                (-4.0,),
                (6.0,),
            ),
        )

    def test_get_scaled_matrix_any_size_returns_matrix_of_same_size(self) -> None:
        matrix = Matrix(tuple(tuple(1.0 for _ in range(6)) for _ in range(5)))

        result = get_scaled_matrix(matrix, 2.0)

        self.assertIsInstance(result, Matrix)
        self.assertEqual((result.rows, result.columns), (5, 6))

    def test_get_scaled_matrix_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.get_scaled_matrix, get_scaled_matrix)
        self.assertIn("get_scaled_matrix", satelles.__all__)


# **************************************************************************************


class TestGetMatrixTrace(unittest.TestCase):
    def test_get_matrix_trace_2x2(self) -> None:
        matrix: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        self.assertEqual(get_matrix_trace(matrix), 5.0)

    def test_get_matrix_trace_3x3(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        self.assertEqual(get_matrix_trace(matrix), 15.0)

    def test_get_matrix_trace_of_identity_is_size(self) -> None:
        self.assertEqual(get_matrix_trace(get_identity_matrix(2)), 2.0)
        self.assertEqual(get_matrix_trace(get_identity_matrix(3)), 3.0)

    def test_get_matrix_trace_of_rotation_is_one_plus_two_cos_angle(self) -> None:
        for angle in (0.0, 30.0, 90.0, 135.0, 180.0, -60.0):
            expected = 1.0 + 2.0 * cos(radians(angle))

            self.assertAlmostEqual(
                get_matrix_trace(get_rotation_matrix_x(angle)), expected, places=12
            )
            self.assertAlmostEqual(
                get_matrix_trace(get_rotation_matrix_y(angle)), expected, places=12
            )
            self.assertAlmostEqual(
                get_matrix_trace(get_rotation_matrix_z(angle)), expected, places=12
            )

    def test_get_matrix_trace_of_transpose_is_unchanged(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        self.assertEqual(
            get_matrix_trace(get_matrix_transpose(matrix)),
            get_matrix_trace(matrix),
        )

    def test_get_matrix_trace_of_sum_is_sum_of_traces(self) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        j = (
            (0.5, -1.0, 2.0),
            (3.0, 0.0, -4.0),
            (1.5, 2.5, -0.5),
        )

        self.assertEqual(
            get_matrix_trace(get_matrix_sum(i, j)),
            get_matrix_trace(i) + get_matrix_trace(j),
        )

    def test_get_matrix_trace_of_product_is_order_independent(self) -> None:
        i = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        j = (
            (2.0, 0.0, -1.0),
            (1.0, 3.0, 0.0),
            (0.0, -2.0, 4.0),
        )

        self.assertEqual(
            get_matrix_trace(multiply(i, j)),
            get_matrix_trace(multiply(j, i)),
        )

    def test_get_matrix_trace_invalid_size_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_trace(matrix)  # type: ignore

    def test_get_matrix_trace_4x4(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0, 4.0),
            (5.0, 6.0, 7.0, 8.0),
            (9.0, 10.0, 11.0, 12.0),
            (13.0, 14.0, 15.0, 16.0),
        )

        self.assertEqual(get_matrix_trace(matrix), 34.0)

    def test_get_matrix_trace_1x1(self) -> None:
        self.assertEqual(get_matrix_trace(((-2.5,),)), -2.5)

    def test_get_matrix_trace_of_large_identity_is_size(self) -> None:
        for size in (4, 6, 9):
            self.assertEqual(get_matrix_trace(get_identity_matrix(size)), size)

    def test_get_matrix_trace_non_square_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0, 4.0),
            (5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_trace(matrix)

    def test_get_matrix_trace_ragged_matrix_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0,),
        )

        with self.assertRaises(ValueError):
            get_matrix_trace(matrix)

    def test_get_matrix_trace_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.get_matrix_trace, get_matrix_trace)
        self.assertIn("get_matrix_trace", satelles.__all__)


# **************************************************************************************


class TestGetMatrixDeterminant(unittest.TestCase):
    def test_get_matrix_determinant_2x2(self) -> None:
        matrix: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        self.assertEqual(get_matrix_determinant(matrix), -2.0)

    def test_get_matrix_determinant_3x3(self) -> None:
        matrix = (
            (6.0, 1.0, 1.0),
            (4.0, -2.0, 5.0),
            (2.0, 8.0, 7.0),
        )

        self.assertEqual(get_matrix_determinant(matrix), -306.0)

    def test_get_matrix_determinant_of_singular_matrix_is_zero(self) -> None:
        matrix_2x2: Matrix2x2 = (
            (2.0, 4.0),
            (1.0, 2.0),
        )

        matrix_3x3 = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        self.assertEqual(get_matrix_determinant(matrix_2x2), 0.0)
        self.assertEqual(get_matrix_determinant(matrix_3x3), 0.0)

    def test_get_matrix_determinant_of_identity_is_one(self) -> None:
        self.assertEqual(get_matrix_determinant(get_identity_matrix(2)), 1.0)
        self.assertEqual(get_matrix_determinant(get_identity_matrix(3)), 1.0)

    def test_get_matrix_determinant_of_rotation_is_one(self) -> None:
        for angle in (0.0, 30.0, 90.0, 135.0, 180.0, -60.0):
            self.assertAlmostEqual(
                get_matrix_determinant(get_rotation_matrix_x(angle)), 1.0, places=12
            )
            self.assertAlmostEqual(
                get_matrix_determinant(get_rotation_matrix_y(angle)), 1.0, places=12
            )
            self.assertAlmostEqual(
                get_matrix_determinant(get_rotation_matrix_z(angle)), 1.0, places=12
            )

    def test_get_matrix_determinant_of_transpose_is_unchanged(self) -> None:
        matrix = (
            (6.0, 1.0, 1.0),
            (4.0, -2.0, 5.0),
            (2.0, 8.0, 7.0),
        )

        self.assertEqual(
            get_matrix_determinant(get_matrix_transpose(matrix)),
            get_matrix_determinant(matrix),
        )

    def test_get_matrix_determinant_of_product_is_product_of_determinants(
        self,
    ) -> None:
        i = (
            (6.0, 1.0, 1.0),
            (4.0, -2.0, 5.0),
            (2.0, 8.0, 7.0),
        )

        j = (
            (2.0, 0.0, -1.0),
            (1.0, 3.0, 0.0),
            (0.0, -2.0, 4.0),
        )

        self.assertEqual(
            get_matrix_determinant(multiply(i, j)),
            get_matrix_determinant(i) * get_matrix_determinant(j),
        )

    def test_get_matrix_determinant_of_scaled_matrix_scales_by_power_of_size(
        self,
    ) -> None:
        matrix_2x2: Matrix2x2 = (
            (1.0, 2.0),
            (3.0, 4.0),
        )

        matrix_3x3 = (
            (6.0, 1.0, 1.0),
            (4.0, -2.0, 5.0),
            (2.0, 8.0, 7.0),
        )

        self.assertEqual(
            get_matrix_determinant(get_scaled_matrix(matrix_2x2, 3.0)),
            -18.0,
        )

        self.assertEqual(
            get_matrix_determinant(get_scaled_matrix(matrix_3x3, 2.0)),
            -2448.0,
        )

    def test_get_matrix_determinant_swapping_rows_flips_sign(self) -> None:
        matrix = (
            (6.0, 1.0, 1.0),
            (4.0, -2.0, 5.0),
            (2.0, 8.0, 7.0),
        )

        swapped = (
            (4.0, -2.0, 5.0),
            (6.0, 1.0, 1.0),
            (2.0, 8.0, 7.0),
        )

        self.assertEqual(get_matrix_determinant(swapped), 306.0)

        self.assertEqual(
            get_matrix_determinant(swapped),
            -get_matrix_determinant(matrix),
        )

    def test_get_matrix_determinant_invalid_size_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_determinant(matrix)  # type: ignore

    def test_get_matrix_determinant_1x1(self) -> None:
        self.assertEqual(get_matrix_determinant(((-4.0,),)), -4.0)

    def test_get_matrix_determinant_4x4(self) -> None:
        matrix = (
            (1.0, 0.0, 2.0, -1.0),
            (3.0, 0.0, 0.0, 5.0),
            (2.0, 1.0, 4.0, -3.0),
            (1.0, 0.0, 5.0, 0.0),
        )

        self.assertAlmostEqual(get_matrix_determinant(matrix), 30.0, places=12)

    def test_get_matrix_determinant_4x4_upper_triangular_is_product_of_diagonal(
        self,
    ) -> None:
        matrix = (
            (2.0, 7.0, -1.0, 3.0),
            (0.0, 3.0, 4.0, -2.0),
            (0.0, 0.0, 4.0, 6.0),
            (0.0, 0.0, 0.0, 5.0),
        )

        self.assertAlmostEqual(get_matrix_determinant(matrix), 120.0, places=12)

    def test_get_matrix_determinant_4x4_row_swap_is_minus_one(self) -> None:
        matrix = (
            (0.0, 1.0, 0.0, 0.0),
            (1.0, 0.0, 0.0, 0.0),
            (0.0, 0.0, 1.0, 0.0),
            (0.0, 0.0, 0.0, 1.0),
        )

        self.assertEqual(get_matrix_determinant(matrix), -1.0)

    def test_get_matrix_determinant_4x4_singular_is_zero(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0, 4.0),
            (5.0, 6.0, 7.0, 8.0),
            (6.0, 8.0, 10.0, 12.0),
            (2.0, 0.0, 1.0, 3.0),
        )

        self.assertAlmostEqual(get_matrix_determinant(matrix), 0.0, places=12)

    def test_get_matrix_determinant_of_scaled_5x5_identity(self) -> None:
        matrix = get_scaled_matrix(get_identity_matrix(5), 2.0)

        self.assertAlmostEqual(get_matrix_determinant(matrix), 32.0, places=12)

    def test_get_matrix_determinant_of_large_identity_is_one(self) -> None:
        for size in (4, 6, 9):
            self.assertEqual(get_matrix_determinant(get_identity_matrix(size)), 1.0)

    def test_get_matrix_determinant_4x4_product_is_product_of_determinants(
        self,
    ) -> None:
        i = (
            (1.0, 0.0, 2.0, -1.0),
            (3.0, 0.0, 0.0, 5.0),
            (2.0, 1.0, 4.0, -3.0),
            (1.0, 0.0, 5.0, 0.0),
        )

        j = (
            (2.0, 7.0, -1.0, 3.0),
            (0.0, 3.0, 4.0, -2.0),
            (0.0, 0.0, 4.0, 6.0),
            (0.0, 0.0, 0.0, 5.0),
        )

        self.assertAlmostEqual(
            get_matrix_determinant(multiply(i, j)), 30.0 * 120.0, places=9
        )

    def test_get_matrix_determinant_non_square_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0, 4.0),
            (5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_determinant(matrix)

    def test_get_matrix_determinant_ragged_matrix_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0,),
        )

        with self.assertRaises(ValueError):
            get_matrix_determinant(matrix)

    def test_get_matrix_determinant_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.get_matrix_determinant, get_matrix_determinant)
        self.assertIn("get_matrix_determinant", satelles.__all__)


# **************************************************************************************


class TestGetMatrixInverse(unittest.TestCase):
    def test_get_matrix_inverse_2x2(self) -> None:
        matrix: Matrix2x2 = (
            (2.0, 1.0),
            (1.0, 1.0),
        )

        self.assertEqual(
            get_matrix_inverse(matrix),
            (
                (1.0, -1.0),
                (-1.0, 2.0),
            ),
        )

    def test_get_matrix_inverse_2x2_non_unit_determinant(self) -> None:
        matrix: Matrix2x2 = (
            (4.0, 7.0),
            (2.0, 6.0),
        )

        result = get_matrix_inverse(matrix)

        expected = (
            (0.6, -0.7),
            (-0.2, 0.4),
        )

        for row, expected_row in zip(result, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_matrix_inverse_3x3(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0),
            (0.0, 1.0, 4.0),
            (5.0, 6.0, 0.0),
        )

        self.assertEqual(
            get_matrix_inverse(matrix),
            (
                (-24.0, 18.0, 5.0),
                (20.0, -15.0, -4.0),
                (-5.0, 4.0, 1.0),
            ),
        )

    def test_get_matrix_inverse_times_matrix_is_identity(self) -> None:
        matrix_2x2: Matrix2x2 = (
            (4.0, 7.0),
            (2.0, 6.0),
        )

        matrix_3x3 = (
            (6.0, 1.0, 1.0),
            (4.0, -2.0, 5.0),
            (2.0, 8.0, 7.0),
        )

        for result in (
            multiply(matrix_2x2, get_matrix_inverse(matrix_2x2)),
            multiply(get_matrix_inverse(matrix_2x2), matrix_2x2),
        ):
            for row, expected_row in zip(result, get_identity_matrix(2)):
                for value, expected_value in zip(row, expected_row):
                    self.assertAlmostEqual(value, expected_value, places=12)

        for result in (
            multiply(matrix_3x3, get_matrix_inverse(matrix_3x3)),
            multiply(get_matrix_inverse(matrix_3x3), matrix_3x3),
        ):
            for row, expected_row in zip(result, get_identity_matrix(3)):
                for value, expected_value in zip(row, expected_row):
                    self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_matrix_inverse_of_identity_is_identity(self) -> None:
        self.assertEqual(
            get_matrix_inverse(get_identity_matrix(2)),
            get_identity_matrix(2),
        )

        self.assertEqual(
            get_matrix_inverse(get_identity_matrix(3)),
            get_identity_matrix(3),
        )

    def test_get_matrix_inverse_of_rotation_is_transpose(self) -> None:
        for rotation in (
            get_rotation_matrix_x(30.0),
            get_rotation_matrix_y(-75.0),
            get_rotation_matrix_z(135.0),
        ):
            result = get_matrix_inverse(rotation)

            expected = get_matrix_transpose(rotation)

            for row, expected_row in zip(result, expected):
                for value, expected_value in zip(row, expected_row):
                    self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_matrix_inverse_of_inverse_returns_original(self) -> None:
        matrix = (
            (6.0, 1.0, 1.0),
            (4.0, -2.0, 5.0),
            (2.0, 8.0, 7.0),
        )

        result = get_matrix_inverse(get_matrix_inverse(matrix))

        for row, expected_row in zip(result, matrix):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_matrix_inverse_determinant_is_reciprocal(self) -> None:
        matrix = (
            (6.0, 1.0, 1.0),
            (4.0, -2.0, 5.0),
            (2.0, 8.0, 7.0),
        )

        self.assertAlmostEqual(
            get_matrix_determinant(get_matrix_inverse(matrix)),
            -1.0 / 306.0,
            places=15,
        )

    def test_get_matrix_inverse_singular_raises_value_error(self) -> None:
        matrix_2x2: Matrix2x2 = (
            (2.0, 4.0),
            (1.0, 2.0),
        )

        matrix_3x3 = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
            (7.0, 8.0, 9.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_inverse(matrix_2x2)

        with self.assertRaises(ValueError):
            get_matrix_inverse(matrix_3x3)

    def test_get_matrix_inverse_invalid_size_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0),
            (4.0, 5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_inverse(matrix)  # type: ignore

    def test_get_matrix_inverse_returns_matrix(self) -> None:
        i = ((1.0, 2.0), (3.0, 4.0))

        j = get_rotation_matrix_z(30.0)

        self.assertIsInstance(get_matrix_inverse(i), Matrix)
        self.assertIsInstance(get_matrix_inverse(j), Matrix)

    def test_get_matrix_inverse_1x1(self) -> None:
        self.assertEqual(get_matrix_inverse(((4.0,),)), ((0.25,),))

    def test_get_matrix_inverse_4x4_upper_triangular(self) -> None:
        matrix = (
            (1.0, 2.0, 0.0, 0.0),
            (0.0, 1.0, 0.0, 0.0),
            (0.0, 0.0, 1.0, 3.0),
            (0.0, 0.0, 0.0, 1.0),
        )

        expected = (
            (1.0, -2.0, 0.0, 0.0),
            (0.0, 1.0, 0.0, 0.0),
            (0.0, 0.0, 1.0, -3.0),
            (0.0, 0.0, 0.0, 1.0),
        )

        result = get_matrix_inverse(matrix)

        for row, expected_row in zip(result, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_matrix_inverse_4x4_diagonal_is_reciprocal_diagonal(self) -> None:
        matrix = (
            (2.0, 0.0, 0.0, 0.0),
            (0.0, 4.0, 0.0, 0.0),
            (0.0, 0.0, 5.0, 0.0),
            (0.0, 0.0, 0.0, 8.0),
        )

        expected = (
            (0.5, 0.0, 0.0, 0.0),
            (0.0, 0.25, 0.0, 0.0),
            (0.0, 0.0, 0.2, 0.0),
            (0.0, 0.0, 0.0, 0.125),
        )

        result = get_matrix_inverse(matrix)

        for row, expected_row in zip(result, expected):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_matrix_inverse_4x4_row_swap_is_its_own_inverse(self) -> None:
        matrix = (
            (0.0, 1.0, 0.0, 0.0),
            (1.0, 0.0, 0.0, 0.0),
            (0.0, 0.0, 1.0, 0.0),
            (0.0, 0.0, 0.0, 1.0),
        )

        self.assertEqual(get_matrix_inverse(matrix), matrix)

    def test_get_matrix_inverse_4x4_times_matrix_is_identity(self) -> None:
        matrix = (
            (1.0, 0.0, 2.0, -1.0),
            (3.0, 0.0, 0.0, 5.0),
            (2.0, 1.0, 4.0, -3.0),
            (1.0, 0.0, 5.0, 0.0),
        )

        inverse = get_matrix_inverse(matrix)

        for product in (multiply(matrix, inverse), multiply(inverse, matrix)):
            for row, expected_row in zip(product, get_identity_matrix(4)):
                for value, expected_value in zip(row, expected_row):
                    self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_matrix_inverse_of_inverse_of_4x4_returns_original(self) -> None:
        matrix = (
            (1.0, 0.0, 2.0, -1.0),
            (3.0, 0.0, 0.0, 5.0),
            (2.0, 1.0, 4.0, -3.0),
            (1.0, 0.0, 5.0, 0.0),
        )

        result = get_matrix_inverse(get_matrix_inverse(matrix))

        for row, expected_row in zip(result, matrix):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_get_matrix_inverse_of_large_identity_is_identity(self) -> None:
        for size in (4, 6, 9):
            self.assertEqual(
                get_matrix_inverse(get_identity_matrix(size)),
                get_identity_matrix(size),
            )

    def test_get_matrix_inverse_4x4_singular_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0, 3.0, 4.0),
            (5.0, 6.0, 7.0, 8.0),
            (6.0, 8.0, 10.0, 12.0),
            (2.0, 0.0, 1.0, 3.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_inverse(matrix)

    def test_get_matrix_inverse_non_square_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0, 4.0),
            (5.0, 6.0),
        )

        with self.assertRaises(ValueError):
            get_matrix_inverse(matrix)

    def test_get_matrix_inverse_ragged_matrix_raises_value_error(self) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0,),
        )

        with self.assertRaises(ValueError):
            get_matrix_inverse(matrix)

    def test_get_matrix_inverse_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.get_matrix_inverse, get_matrix_inverse)
        self.assertIn("get_matrix_inverse", satelles.__all__)


# **************************************************************************************


class TestMatrix(unittest.TestCase):
    def test_matrix_is_a_tuple_of_rows(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        self.assertIsInstance(matrix, tuple)
        self.assertIsInstance(matrix[0], tuple)

    def test_matrix_equals_equivalent_plain_tuple(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        self.assertEqual(matrix, ((1.0, 2.0), (3.0, 4.0)))

    def test_matrix_rows_and_columns_for_square_matrix(self) -> None:
        matrix = Matrix(
            (
                (1.0, 0.0, 0.0),
                (0.0, 1.0, 0.0),
                (0.0, 0.0, 1.0),
            )
        )

        self.assertEqual(matrix.rows, 3)
        self.assertEqual(matrix.columns, 3)

    def test_matrix_rows_and_columns_for_rectangular_matrix(self) -> None:
        matrix = Matrix(
            (
                (1.0, 2.0, 3.0),
                (4.0, 5.0, 6.0),
            )
        )

        self.assertEqual(matrix.rows, 2)
        self.assertEqual(matrix.columns, 3)

    def test_matrix_rows_and_columns_for_large_matrix(self) -> None:
        matrix = Matrix(tuple(tuple(0.0 for _ in range(6)) for _ in range(6)))

        self.assertEqual(matrix.rows, 6)
        self.assertEqual(matrix.columns, 6)

    def test_matrix_supports_indexing_and_unpacking(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        (a, b), (c, d) = matrix

        self.assertEqual(matrix[1][0], 3.0)
        self.assertEqual((a, b, c, d), (1.0, 2.0, 3.0, 4.0))

    def test_matrix_accepts_any_iterable_of_rows(self) -> None:
        matrix = Matrix([[1.0, 2.0], [3.0, 4.0]])

        self.assertEqual(matrix, ((1.0, 2.0), (3.0, 4.0)))
        self.assertIsInstance(matrix[0], tuple)

    def test_matrix_converts_elements_to_float(self) -> None:
        matrix = Matrix(((1, 2), (3, 4)))

        self.assertIsInstance(matrix[0][0], float)

    def test_matrix_subscripted_generic_constructs_matrix(self) -> None:
        matrix = Matrix[Literal[2], Literal[3]](
            (
                (1.0, 2.0, 3.0),
                (4.0, 5.0, 6.0),
            )
        )

        self.assertIsInstance(matrix, Matrix)
        self.assertEqual(matrix.rows, 2)
        self.assertEqual(matrix.columns, 3)

    def test_matrix_is_immutable(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        with self.assertRaises(TypeError):
            matrix[0] = (5.0, 6.0)  # type: ignore

        with self.assertRaises(AttributeError):
            matrix.extra = 1.0  # type: ignore

    def test_matrix_is_hashable(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        self.assertEqual(hash(matrix), hash(((1.0, 2.0), (3.0, 4.0))))

    def test_matrix_repr(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        self.assertEqual(repr(matrix), "Matrix(((1.0, 2.0), (3.0, 4.0)))")

    def test_matrix_ragged_rows_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            Matrix(((1.0, 2.0), (3.0,)))

    def test_matrix_no_rows_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            Matrix(())

    def test_matrix_empty_row_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            Matrix(((),))

    def test_matrix_matmul_returns_product(self) -> None:
        i = Matrix(
            (
                (1.0, 2.0, 3.0),
                (4.0, 5.0, 6.0),
            )
        )

        j = Matrix(
            (
                (7.0, 8.0),
                (9.0, 10.0),
                (11.0, 12.0),
            )
        )

        result = i @ j

        self.assertIsInstance(result, Matrix)
        self.assertEqual(result, ((58.0, 64.0), (139.0, 154.0)))

    def test_matrix_matmul_mismatched_inner_size_raises_value_error(self) -> None:
        i = Matrix(((1.0, 2.0, 3.0), (4.0, 5.0, 6.0)))

        with self.assertRaises(ValueError):
            i @ i

    def test_matrix_add_is_element_wise_not_concatenation(self) -> None:
        i = Matrix(((1.0, 2.0), (3.0, 4.0)))

        j = Matrix(((10.0, 20.0), (30.0, 40.0)))

        result = i + j

        self.assertIsInstance(result, Matrix)
        self.assertEqual(result, ((11.0, 22.0), (33.0, 44.0)))

    def test_matrix_add_accepts_plain_tuple(self) -> None:
        i = Matrix(((1.0, 2.0), (3.0, 4.0)))

        self.assertEqual(i + ((1.0, 1.0), (1.0, 1.0)), ((2.0, 3.0), (4.0, 5.0)))

    def test_matrix_add_mismatched_sizes_raises_value_error(self) -> None:
        i = Matrix(((1.0, 2.0), (3.0, 4.0)))

        j = Matrix(((1.0, 2.0, 3.0), (4.0, 5.0, 6.0)))

        with self.assertRaises(ValueError):
            i + j

    def test_matrix_sub_is_element_wise(self) -> None:
        i = Matrix(((10.0, 20.0), (30.0, 40.0)))

        j = Matrix(((1.0, 2.0), (3.0, 4.0)))

        result = i - j

        self.assertIsInstance(result, Matrix)
        self.assertEqual(result, ((9.0, 18.0), (27.0, 36.0)))

    def test_matrix_sub_mismatched_sizes_raises_value_error(self) -> None:
        i = Matrix(((1.0, 2.0), (3.0, 4.0)))

        j = Matrix(((1.0,), (2.0,)))

        with self.assertRaises(ValueError):
            i - j

    def test_matrix_mul_by_scalar_scales_elements(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        result = matrix * 0.5

        self.assertIsInstance(result, Matrix)
        self.assertEqual(result, ((0.5, 1.0), (1.5, 2.0)))

    def test_matrix_rmul_by_scalar_scales_elements(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        result = 3.0 * matrix

        self.assertIsInstance(result, Matrix)
        self.assertEqual(result, ((3.0, 6.0), (9.0, 12.0)))

    def test_matrix_mul_by_int_scales_not_repeats(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        self.assertEqual(matrix * 2, ((2.0, 4.0), (6.0, 8.0)))
        self.assertEqual(2 * matrix, ((2.0, 4.0), (6.0, 8.0)))

    def test_matrix_mul_by_non_number_raises_type_error(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        with self.assertRaises(TypeError):
            matrix * "2"  # type: ignore

        with self.assertRaises(TypeError):
            "2" * matrix  # type: ignore

    def test_matrix_truediv_multiplies_by_inverse(self) -> None:
        i = Matrix(((1.0, 2.0), (3.0, 4.0)))

        j = Matrix(((2.0, 0.0), (0.0, 4.0)))

        result = i / j

        self.assertIsInstance(result, Matrix)
        self.assertEqual(result, ((0.5, 0.5), (1.5, 1.0)))

    def test_matrix_truediv_equals_product_with_inverse(self) -> None:
        i = Matrix(((1.0, 2.0), (3.0, 4.0)))

        j = Matrix(((4.0, 7.0), (2.0, 6.0)))

        self.assertEqual(i / j, multiply(i, get_matrix_inverse(j)))

    def test_matrix_truediv_non_square_dividend(self) -> None:
        i = Matrix(
            (
                (1.0, 2.0, 3.0),
                (4.0, 5.0, 6.0),
            )
        )

        j = Matrix(
            (
                (1.0, 0.0, 0.0),
                (0.0, 2.0, 0.0),
                (0.0, 0.0, 4.0),
            )
        )

        self.assertEqual(i / j, ((1.0, 1.0, 0.75), (4.0, 2.5, 1.5)))

    def test_matrix_truediv_by_itself_is_identity(self) -> None:
        matrix = Matrix(
            (
                (1.0, 0.0, 2.0, -1.0),
                (3.0, 0.0, 0.0, 5.0),
                (2.0, 1.0, 4.0, -3.0),
                (1.0, 0.0, 5.0, 0.0),
            )
        )

        result = matrix / matrix

        for row, expected_row in zip(result, get_identity_matrix(4)):
            for value, expected_value in zip(row, expected_row):
                self.assertAlmostEqual(value, expected_value, places=12)

    def test_matrix_truediv_by_singular_matrix_raises_value_error(self) -> None:
        i = Matrix(((1.0, 2.0), (3.0, 4.0)))

        j = Matrix(((2.0, 4.0), (1.0, 2.0)))

        with self.assertRaises(ValueError):
            i / j

    def test_matrix_truediv_by_non_square_matrix_raises_value_error(self) -> None:
        i = Matrix(((1.0, 2.0), (3.0, 4.0)))

        j = Matrix(((1.0, 2.0, 3.0), (4.0, 5.0, 6.0)))

        with self.assertRaises(ValueError):
            i / j

    def test_matrix_truediv_mismatched_sizes_raises_value_error(self) -> None:
        i = Matrix(((1.0, 2.0), (3.0, 4.0)))

        j = get_identity_matrix(3)

        with self.assertRaises(ValueError):
            i / j

    def test_matrix_truediv_by_scalar_divides_elements(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        result = matrix / 2.0

        self.assertIsInstance(result, Matrix)
        self.assertEqual(result, ((0.5, 1.0), (1.5, 2.0)))

    def test_matrix_truediv_by_int_divides_elements(self) -> None:
        matrix = Matrix(((3.0, 6.0), (9.0, 12.0)))

        self.assertEqual(matrix / 3, ((1.0, 2.0), (3.0, 4.0)))

    def test_matrix_truediv_by_scalar_divides_exactly(self) -> None:
        matrix = Matrix(((1.0,),))

        self.assertEqual(matrix / 3.0, ((0.3333333333333333,),))

    def test_matrix_truediv_by_zero_raises_zero_division_error(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        with self.assertRaises(ZeroDivisionError):
            matrix / 0.0

    def test_matrix_truediv_by_non_number_raises_type_error(self) -> None:
        matrix = Matrix(((1.0, 2.0), (3.0, 4.0)))

        with self.assertRaises(TypeError):
            matrix / "2"  # type: ignore

    def test_matrix_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.Matrix, Matrix)
        self.assertIn("Matrix", satelles.__all__)


# **************************************************************************************


class TestGetMatrixVectorProduct(unittest.TestCase):
    def test_get_matrix_vector_product_2x3_by_3_returns_2(self) -> None:
        matrix = Matrix(
            (
                (1.0, 2.0, 3.0),
                (4.0, 5.0, 6.0),
            )
        )

        result = get_matrix_vector_product(matrix, Vector((1.0, 0.0, -1.0)))

        self.assertIsInstance(result, Vector)
        self.assertEqual(result, (-2.0, -2.0))

    def test_get_matrix_vector_product_3x1_by_1_returns_3(self) -> None:
        matrix = Matrix(
            (
                (1.0,),
                (2.0,),
                (3.0,),
            )
        )

        result = get_matrix_vector_product(matrix, Vector((2.0,)))

        self.assertIsInstance(result, Vector)
        self.assertEqual(result, (2.0, 4.0, 6.0))

    def test_get_matrix_vector_product_1x1(self) -> None:
        self.assertEqual(
            get_matrix_vector_product(Matrix(((2.0,),)), Vector((5.0,))), (10.0,)
        )

    def test_get_matrix_vector_product_identity_returns_original(self) -> None:
        vector = Vector((1.0, -2.0, 3.0, -4.0))

        self.assertEqual(
            get_matrix_vector_product(get_identity_matrix(4), vector), vector
        )

    def test_get_matrix_vector_product_rotation_z_90_maps_x_to_y(self) -> None:
        result = get_matrix_vector_product(
            get_rotation_matrix_z(90.0), Vector(x=1.0, y=0.0, z=0.0)
        )

        self.assertIsInstance(result, Vector)
        self.assertAlmostEqual(result.x, 0.0, places=12)
        self.assertAlmostEqual(result.y, 1.0, places=12)
        self.assertAlmostEqual(result.z, 0.0, places=12)

    def test_get_matrix_vector_product_matches_multiply_by_column(self) -> None:
        matrix = Matrix(
            (
                (1.0, 0.0, 2.0, -1.0),
                (3.0, 0.0, 0.0, 5.0),
                (2.0, 1.0, 4.0, -3.0),
            )
        )

        vector = Vector((1.0, 2.0, 3.0, 4.0))

        column = multiply(matrix, Matrix((value,) for value in vector))

        self.assertEqual(
            get_matrix_vector_product(matrix, vector),
            tuple(row[0] for row in column),
        )

    def test_get_matrix_vector_product_accepts_plain_tuple_vector(self) -> None:
        result = get_matrix_vector_product(
            get_identity_matrix(2),
            (3.0, 4.0),  # type: ignore
        )

        self.assertIsInstance(result, Vector)
        self.assertEqual(result, (3.0, 4.0))

    def test_get_matrix_vector_product_mismatched_size_raises_value_error(
        self,
    ) -> None:
        matrix = Matrix(((1.0, 2.0, 3.0), (4.0, 5.0, 6.0)))

        with self.assertRaises(ValueError):
            get_matrix_vector_product(matrix, Vector((1.0, 2.0)))

    def test_get_matrix_vector_product_ragged_matrix_raises_value_error(
        self,
    ) -> None:
        matrix = (
            (1.0, 2.0),
            (3.0,),
        )

        with self.assertRaises(ValueError):
            get_matrix_vector_product(matrix, Vector((1.0, 2.0)))  # type: ignore

    def test_get_matrix_vector_product_cartesian_coordinate(self) -> None:
        result = get_matrix_vector_product(
            get_rotation_matrix_z(90.0), CartesianCoordinate(x=1.0, y=0.0, z=0.0)
        )

        self.assertNotIsInstance(result, Vector)
        self.assertEqual(set(result.keys()), {"x", "y", "z"})
        self.assertAlmostEqual(result["x"], 0.0, places=12)
        self.assertAlmostEqual(result["y"], 1.0, places=12)
        self.assertAlmostEqual(result["z"], 0.0, places=12)

    def test_get_matrix_vector_product_cartesian_coordinate_by_identity(
        self,
    ) -> None:
        coordinate = CartesianCoordinate(x=1.5, y=-2.0, z=3.25)

        self.assertEqual(
            get_matrix_vector_product(get_identity_matrix(3), coordinate),
            {"x": 1.5, "y": -2.0, "z": 3.25},
        )

    def test_get_matrix_vector_product_cartesian_coordinate_requires_3x3(
        self,
    ) -> None:
        coordinate = CartesianCoordinate(x=1.0, y=2.0, z=3.0)

        with self.assertRaises(ValueError):
            get_matrix_vector_product(
                get_identity_matrix(2),
                coordinate,  # type: ignore
            )

        with self.assertRaises(ValueError):
            get_matrix_vector_product(
                Matrix(((1.0, 2.0, 3.0), (4.0, 5.0, 6.0))),
                coordinate,  # type: ignore
            )

    def test_get_matrix_vector_product_is_exported_from_package_root(self) -> None:
        self.assertIs(satelles.get_matrix_vector_product, get_matrix_vector_product)
        self.assertIn("get_matrix_vector_product", satelles.__all__)


# **************************************************************************************

if __name__ == "__main__":
    unittest.main()

# **************************************************************************************
