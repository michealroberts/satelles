# **************************************************************************************

# @package        satelles
# @license        MIT License Copyright (c) 2025 Michael J. Roberts

# **************************************************************************************

from math import acos, cos, degrees, isclose, radians, sin, sqrt
from sys import float_info
from typing import Generic, Iterable, Literal, Optional, Tuple, TypeVar

from .common import CartesianCoordinate

# **************************************************************************************

TOLERANCE = float_info.epsilon

# **************************************************************************************

N = TypeVar("N", bound=int)

# **************************************************************************************


def add(vector: CartesianCoordinate, delta: CartesianCoordinate) -> CartesianCoordinate:
    """
    Add two 3D vectors (x, y, z) component-wise.

    Args:
        vector (CartesianCoordinate): The original vector.
        delta (CartesianCoordinate): The vector to add.

    Returns:
        CartesianCoordinate: The resulting vector after addition.
    """
    return CartesianCoordinate(
        x=vector["x"] + delta["x"],
        y=vector["y"] + delta["y"],
        z=vector["z"] + delta["z"],
    )


# **************************************************************************************


def subtract(
    vector: CartesianCoordinate, delta: CartesianCoordinate
) -> CartesianCoordinate:
    """
    Subtract one 3D vector (x, y, z) from another component-wise.

    Args:
        vector (CartesianCoordinate): The original vector.
        delta (CartesianCoordinate): The vector to subtract.

    Returns:
        CartesianCoordinate: The resulting vector after subtraction.
    """
    return CartesianCoordinate(
        x=vector["x"] - delta["x"],
        y=vector["y"] - delta["y"],
        z=vector["z"] - delta["z"],
    )


# **************************************************************************************


def dilate(vector: CartesianCoordinate, scale: float) -> CartesianCoordinate:
    """
    Scale a 3D vector (x, y, z) by a given scale.

    Args:
        vector (CartesianCoordinate): The vector to scale.
        scale (float): The scaling factor.

    Returns:
        CartesianCoordinate: The scaled vector.
    """
    return CartesianCoordinate(
        x=vector["x"] * scale,
        y=vector["y"] * scale,
        z=vector["z"] * scale,
    )


# **************************************************************************************


def normalise(
    vector: CartesianCoordinate,
) -> CartesianCoordinate:
    """
    Normalise a 3D vector (x, y, z) to a unit vector.

    Args:
        vector (CartesianCoordinate): The input vector.

    Returns:
        CartesianCoordinate: The unit vector in the same direction as the input vector.

    Raises:
        ValueError: If the input vector's magnitude is zero.
    """
    # Compute the vector's magnitude (length):
    r = magnitude(vector)

    if isclose(r, 0.0, abs_tol=TOLERANCE):
        raise ValueError("Cannot convert a zero-length vector to a unit vector.")

    return CartesianCoordinate(
        x=vector["x"] / r,
        y=vector["y"] / r,
        z=vector["z"] / r,
    )


# **************************************************************************************


def magnitude(vector: CartesianCoordinate) -> float:
    """
    Compute the magnitude (length) of a 3D vector.

    Args:
        vector (CartesianCoordinate): The input vector.

    Returns:
        float: The magnitude of the vector.
    """
    x, y, z = vector["x"], vector["y"], vector["z"]

    return sqrt(x**2 + y**2 + z**2)


# **************************************************************************************


def distance(i: CartesianCoordinate, j: CartesianCoordinate) -> float:
    """
    Compute the distance between two points in 3D space.

    Args:
        i (CartesianCoordinate): The first point.
        j (CartesianCoordinate): The second point.

    Returns:
        float: The distance between the two points.
    """
    return magnitude(subtract(j, i))


# **************************************************************************************


def dot(i: CartesianCoordinate, j: CartesianCoordinate) -> float:
    """
    Compute the dot product of two 3D vectors.

    Args:
        i (CartesianCoordinate): The first vector.
        j (CartesianCoordinate): The second vector.

    Returns:
        float: The dot product of the two vectors.
    """
    return i["x"] * j["x"] + i["y"] * j["y"] + i["z"] * j["z"]


# **************************************************************************************


def cross(i: CartesianCoordinate, j: CartesianCoordinate) -> CartesianCoordinate:
    """
    Compute the cross product of two 3D vectors.

    Args:
        i (CartesianCoordinate): The first vector.
        j (CartesianCoordinate): The second vector.

    Returns:
        CartesianCoordinate: The cross product of the two vectors.
    """
    return CartesianCoordinate(
        x=i["y"] * j["z"] - i["z"] * j["y"],
        y=i["z"] * j["x"] - i["x"] * j["z"],
        z=i["x"] * j["y"] - i["y"] * j["x"],
    )


# **************************************************************************************


def angle(i: CartesianCoordinate, j: CartesianCoordinate) -> float:
    """
    Compute the angle in degrees between two 3D vectors.

    Args:
        i (CartesianCoordinate): The first vector.
        j (CartesianCoordinate): The second vector.

    Returns:
        float: The angle between the two vectors in degrees.
    """
    # Compute the magnitude of vector i:
    im = magnitude(i)

    # Compute the magnitude of vector j:
    jm = magnitude(j)

    # Check for zero-length vectors to avoid division by zero:
    if isclose(im, 0.0, abs_tol=TOLERANCE) or isclose(jm, 0.0, abs_tol=TOLERANCE):
        raise ValueError("Cannot compute the angle with a zero-length vector.")

    # Compute the cosine of the angle using the dot product formula:
    angle = dot(i, j) / (im * jm)

    # Clamp the cosine value to the valid range [-1, 1] to avoid numerical issues:
    angle = max(-1.0, min(1.0, angle))

    # Compute the angle in radians and then convert to degrees:
    return degrees(acos(angle))


# **************************************************************************************


def rotate(
    vector: CartesianCoordinate, angle: float, axis: Literal["x", "y", "z"]
) -> CartesianCoordinate:
    """
    Rotate a 3D vector (x, y, z) by a given angle (in degrees) around the specified axis.

    Args:
        vector (CartesianCoordinate): The vector to rotate.
        angle (float): The rotation angle (in degrees).
        axis (Literal['x', 'y', 'z']): The axis to rotate around ('x', 'y', or 'z').

    Returns:
        CartesianCoordinate: The rotated vector as a CartesianCoordinate object.

    Raises:
        ValueError: If the provided axis is not one of 'x', 'y', or 'z'.
    """
    x, y, z = vector["x"], vector["y"], vector["z"]

    A = radians(angle)

    # Rotate the vector around the z-axis:
    if axis == "z":
        return CartesianCoordinate(
            x=x * cos(A) - y * sin(A),
            y=x * sin(A) + y * cos(A),
            z=z,
        )

    # Rotate the vector around the x-axis:
    if axis == "x":
        return CartesianCoordinate(
            x=x,
            y=y * cos(A) - z * sin(A),
            z=y * sin(A) + z * cos(A),
        )

    # Rotate the vector around the y-axis:
    if axis == "y":
        return CartesianCoordinate(
            x=x * cos(A) + z * sin(A),
            y=y,
            z=-x * sin(A) + z * cos(A),
        )

    raise ValueError("Axis must be 'x', 'y', or 'z'.")


# **************************************************************************************


def project(
    vector: CartesianCoordinate, onto: CartesianCoordinate
) -> CartesianCoordinate:
    """
    Project one 3D vector onto another.

    Args:
        vector (CartesianCoordinate): The vector to be projected.
        onto (CartesianCoordinate): The vector to project onto.

    Returns:
        CartesianCoordinate: The projected vector.
    """
    # Compute the dot product of 'onto' with itself:
    oo = dot(onto, onto)

    # Check for zero-length 'onto' vector to avoid division by zero:
    if isclose(oo, 0.0, abs_tol=TOLERANCE):
        raise ValueError("Cannot project onto a zero-length vector.")

    # Compute the scaling factor for the projection:
    scale = dot(vector, onto) / oo

    # Return the projected vector:
    return dilate(onto, scale)


# **************************************************************************************


def reject(
    vector: CartesianCoordinate, base: CartesianCoordinate
) -> CartesianCoordinate:
    """
    Compute the rejection of one 3D vector from another.

    Args:
        vector (CartesianCoordinate): The vector to be rejected.
        base (CartesianCoordinate): The vector to reject from.

    Returns:
        CartesianCoordinate: The rejection vector.
    """
    # Compute the rejection by subtracting the projection from the original vector:
    return subtract(vector, project(vector, base))


# **************************************************************************************


class Vector(Tuple[float, ...], Generic[N]):
    """
    An immutable vector of N components, stored as a tuple.

    Create it either from its components, e.g., Vector((1.0, 2.0, 3.0, 4.0)), or, for
    a 3D vector, from its x, y and z components, e.g., Vector(x=1.0, y=2.0, z=3.0),
    but not both. The component count is carried as a type parameter, e.g.,
    Vector[Literal[3]]. As Vector subclasses tuple, it compares equal to a plain tuple
    with the same components.

    Args:
        components (Iterable[float] | None): The components of the vector.
        x (float | None): The x component of a 3D vector.
        y (float | None): The y component of a 3D vector.
        z (float | None): The z component of a 3D vector.

    Raises:
        TypeError: If both components and x, y, z are given, or neither components
        nor all of x, y and z are given.
        ValueError: If the vector has no components.
    """

    __slots__ = ()

    def __new__(
        cls,
        components: Optional[Iterable[float]] = None,
        *,
        x: Optional[float] = None,
        y: Optional[float] = None,
        z: Optional[float] = None,
    ) -> "Vector[N]":
        if components is not None:
            if x is not None or y is not None or z is not None:
                raise TypeError(
                    "Cannot create a vector from both components and x, y, z."
                )

            elements = tuple(float(value) for value in components)
        else:
            if x is None or y is None or z is None:
                raise TypeError(
                    "Cannot create a vector without components or all of x, y and z."
                )

            elements = (float(x), float(y), float(z))

        if len(elements) == 0:
            raise ValueError("Cannot create a vector with no components.")

        return super().__new__(cls, elements)

    @property
    def size(self) -> int:
        """
        The number of components in the vector.
        """
        return len(self)

    @property
    def x(self) -> float:
        """
        The x component, (the first component) of the vector.
        """
        return self[0]

    @property
    def y(self) -> float:
        """
        The y component, (the second component) of the vector.
        """
        return self[1]

    @property
    def z(self) -> float:
        """
        The z component, (the third component) of the vector.
        """
        return self[2]

    def __repr__(self) -> str:
        return f"Vector({tuple.__repr__(self)})"

    def add(self, delta: "Vector[N]") -> "Vector[N]":
        """
        Add another Vector of the same size to this Vector component-wise.

        Args:
            delta (Vector[N]): The vector to add.

        Returns:
            Vector[N]: The resulting vector after addition.

        Raises:
            ValueError: If the vectors are not the same size.
        """
        if len(delta) != self.size:
            raise ValueError(
                f"Cannot add a {len(delta)}-dimensional vector to a "
                f"{self.size}-dimensional vector."
            )

        return Vector(a + b for a, b in zip(self, delta))

    def subtract(self, delta: "Vector[N]") -> "Vector[N]":
        """
        Subtract another Vector of the same size from this Vector component-wise.

        Args:
            delta (Vector[N]): The vector to subtract.

        Returns:
            Vector[N]: The resulting vector after subtraction.

        Raises:
            ValueError: If the vectors are not the same size.
        """
        if len(delta) != self.size:
            raise ValueError(
                f"Cannot subtract a {len(delta)}-dimensional vector from a "
                f"{self.size}-dimensional vector."
            )

        return Vector(a - b for a, b in zip(self, delta))

    def dilate(self, scale: float) -> "Vector[N]":
        """
        Scale every component of this Vector by a given scale.

        Args:
            scale (float): The scaling factor.

        Returns:
            Vector[N]: The scaled vector.
        """
        return Vector(value * scale for value in self)

    def normalise(self) -> "Vector[N]":
        """
        Normalise this Vector to a unit vector.

        Returns:
            Vector[N]: The unit vector in the same direction as this vector.

        Raises:
            ValueError: If the vector's magnitude is zero.
        """
        r = self.magnitude()

        if isclose(r, 0.0, abs_tol=TOLERANCE):
            raise ValueError("Cannot convert a zero-length vector to a unit vector.")

        return Vector(value / r for value in self)

    def magnitude(self) -> float:
        """
        Compute the magnitude (Euclidean length) of this Vector.

        Returns:
            float: The magnitude of the vector.
        """
        return sqrt(sum(value**2 for value in self))

    def distance(self, other: "Vector[N]") -> float:
        """
        Compute the distance between this Vector and another Vector of the same size.

        Args:
            other (Vector[N]): The other vector.

        Returns:
            float: The distance between the two vectors.

        Raises:
            ValueError: If the vectors are not the same size.
        """
        return self.subtract(other).magnitude()

    def dot(self, other: "Vector[N]") -> float:
        """
        Compute the dot product of this Vector with another Vector of the same size.

        Args:
            other (Vector[N]): The other vector.

        Returns:
            float: The dot product of the two vectors.

        Raises:
            ValueError: If the vectors are not the same size.
        """
        if len(other) != self.size:
            raise ValueError(
                f"Cannot get the dot product of a {self.size}-dimensional vector and "
                f"a {len(other)}-dimensional vector."
            )

        return sum(a * b for a, b in zip(self, other))

    def cross(self, other: "Vector[N]") -> "Vector[N]":
        """
        Compute the cross product of this 3D Vector with another 3D Vector.

        Args:
            other (Vector[N]): The other vector.

        Returns:
            Vector[N]: The cross product of the two vectors.

        Raises:
            ValueError: If either vector is not 3D.
        """
        if self.size != 3 or len(other) != 3:
            raise ValueError(
                f"Cannot get the cross product of a {self.size}-dimensional vector "
                f"and a {len(other)}-dimensional vector, (both must be 3D)."
            )

        return Vector(
            x=self.y * other[2] - self.z * other[1],
            y=self.z * other[0] - self.x * other[2],
            z=self.x * other[1] - self.y * other[0],
        )

    def angle(self, other: "Vector[N]") -> float:
        """
        Compute the angle in degrees between this Vector and another Vector of the
        same size.

        Args:
            other (Vector[N]): The other vector.

        Returns:
            float: The angle between the two vectors in degrees.

        Raises:
            ValueError: If the vectors are not the same size, or either is zero-length.
        """
        # Compute the magnitude of each vector:
        im = self.magnitude()

        jm = Vector(other).magnitude()

        # Check for zero-length vectors to avoid division by zero:
        if isclose(im, 0.0, abs_tol=TOLERANCE) or isclose(jm, 0.0, abs_tol=TOLERANCE):
            raise ValueError("Cannot compute the angle with a zero-length vector.")

        # Compute the cosine of the angle using the dot product formula, clamped to
        # the valid range [-1, 1] to avoid numerical issues:
        cosine = max(-1.0, min(1.0, self.dot(other) / (im * jm)))

        # Compute the angle in radians and then convert to degrees:
        return degrees(acos(cosine))

    def rotate(self, angle: float, axis: Literal["x", "y", "z"]) -> "Vector[N]":
        """
        Rotate this 3D Vector by a given angle (in degrees) around the specified axis.

        Args:
            angle (float): The rotation angle (in degrees).
            axis (Literal['x', 'y', 'z']): The axis to rotate around ('x', 'y', or 'z').

        Returns:
            Vector[N]: The rotated vector.

        Raises:
            ValueError: If the vector is not 3D.
        """
        rotated = rotate(
            vector=self.to_cartesian(),
            angle=angle,
            axis=axis,
        )

        return Vector(x=rotated["x"], y=rotated["y"], z=rotated["z"])

    def project(self, onto: "Vector[N]") -> "Vector[N]":
        """
        Project this Vector onto another Vector of the same size.

        Args:
            onto (Vector[N]): The vector to project onto.

        Returns:
            Vector[N]: The projected vector.

        Raises:
            ValueError: If the vectors are not the same size, or onto is zero-length.
        """
        target = Vector(onto)

        # Compute the dot product of 'onto' with itself:
        oo = target.dot(target)

        # Check for zero-length 'onto' vector to avoid division by zero:
        if isclose(oo, 0.0, abs_tol=TOLERANCE):
            raise ValueError("Cannot project onto a zero-length vector.")

        # Scale 'onto' by the projection factor:
        return target.dilate(self.dot(target) / oo)

    def reject(self, base: "Vector[N]") -> "Vector[N]":
        """
        Compute the rejection of this Vector from another Vector of the same size.

        Args:
            base (Vector[N]): The vector to reject from.

        Returns:
            Vector[N]: The rejection vector.

        Raises:
            ValueError: If the vectors are not the same size, or base is zero-length.
        """
        # Compute the rejection by subtracting the projection from the original vector:
        return self.subtract(self.project(base))

    def __add__(  # ty: ignore[invalid-method-override]
        self, other: "Vector[N]"
    ) -> "Vector[N]":
        return self.add(other)

    def __sub__(self, other: "Vector[N]") -> "Vector[N]":
        return self.subtract(other)

    def __neg__(self) -> "Vector[N]":
        """
        Negate the vector using the unary - operator.

        Returns:
            Vector[N]: The negated vector.
        """
        return Vector(-value for value in self)

    def __mul__(self, scalar: float) -> "Vector":  # ty: ignore[invalid-method-override]
        """
        Scale the vector using the * operator.

        Args:
            scalar (float): The scaling factor.

        Returns:
            Vector: The scaled vector.
        """
        if not isinstance(scalar, (int, float)):
            raise TypeError("Vector can only be multiplied by a scalar.")

        return self.dilate(scalar)

    def __rmul__(self, other: float) -> "Vector":  # ty: ignore[invalid-method-override]
        """
        Multiply the vector by a scalar using the * operator with reversed operands.

        Args:
            other (float): The scalar factor.

        Returns:
            Vector: The scaled vector.
        """
        return self.__mul__(other)

    def __truediv__(self, scalar: float) -> "Vector":
        """
        Divide the vector by a scalar using the / operator.

        Args:
            scalar (float): The scalar divisor.

        Returns:
            Vector: The scaled vector.
        """
        # Check for valid scalar type:
        if not isinstance(scalar, (int, float)):
            raise TypeError("Vector can only be divided by a scalar.")

        # Check for division by zero with tolerance:
        if isclose(scalar, 0.0, abs_tol=TOLERANCE):
            raise ZeroDivisionError("Cannot divide a vector by zero.")

        # Perform the division by dilating with the reciprocal of the scalar:
        return self.dilate(1.0 / float(scalar))

    def to_cartesian(self) -> CartesianCoordinate:
        """
        Convert the Vector instance to a CartesianCoordinate typed dictionary.

        Returns:
            CartesianCoordinate: The CartesianCoordinate representation of the vector.

        Raises:
            ValueError: If the vector is not 3D.
        """
        if self.size != 3:
            raise ValueError(
                f"Cannot convert a {self.size}-dimensional vector to a "
                "CartesianCoordinate, (it must be 3D)."
            )

        return CartesianCoordinate(x=self.x, y=self.y, z=self.z)

    @staticmethod
    def from_cartesian(coordinate: CartesianCoordinate) -> "Vector":
        """
        Create a Vector from a CartesianCoordinate typed dictionary.

        Args:
            coordinate (CartesianCoordinate): The input coordinate.

        Returns:
            Vector: The constructed vector.
        """
        return Vector(x=coordinate["x"], y=coordinate["y"], z=coordinate["z"])


# **************************************************************************************
