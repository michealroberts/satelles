# **************************************************************************************

# @package        satelles
# @license        MIT License Copyright (c) 2025 Michael J. Roberts

# **************************************************************************************

from datetime import datetime
from math import asin, atan2, cos, degrees, pi, pow, radians, sin, sqrt
from typing import TypedDict

from celerity.constants import c as SPEED_OF_LIGHT
from celerity.coordinates import (
    EquatorialCoordinate,
    GeographicCoordinate,
    HorizontalCoordinate,
)
from celerity.equinox import get_equation_of_the_equinoxes
from celerity.temporal import (
    get_greenwich_sidereal_time,
    get_ut1_utc_offset,
)

from .common import CartesianCoordinate, TopocentricCoordinate
from .earth import EARTH_EQUATORIAL_RADIUS, EARTH_FLATTENING_FACTOR
from .matrix import (
    get_matrix_transpose,
    get_matrix_vector_product,
    get_rotation_matrix_x,
    get_rotation_matrix_z,
)
from .orbit import get_orbital_radius

# **************************************************************************************


class PolarMotionParameters(TypedDict):
    x: float
    y: float


# **************************************************************************************


def get_perifocal_coordinate(
    semi_major_axis: float,
    mean_anomaly: float,
    true_anomaly: float,
    eccentricity: float,
) -> CartesianCoordinate:
    """
    Calculate the position in the perifocal coordinate system for a satellite.

    The perifocal coordinate system is a coordinate system that is centered on the
    focal point of the orbit, with the x-axis aligned with the periapsis direction.
    The y-axis is perpendicular to the x-axis in the orbital plane, and the z-axis
    is perpendicular to the orbital plane.

    Args:
        semi_major_axis: The semi-major axis (a) (in meters).
        mean_anomaly: The mean anomaly (M) (in degrees).
        true_anomaly: The true anomaly (ν) (in degrees).
        eccentricity: The orbital eccentricity (e), (unitless).

    Returns:
        CartesianCoordinate: The position in the perifocal coordinate system (x, y, z).
    """
    # Calculate the orbital radius (r) for the body:
    r = get_orbital_radius(
        semi_major_axis=semi_major_axis,
        mean_anomaly=mean_anomaly,
        eccentricity=eccentricity,
    )

    x_perifocal = r * cos(radians(true_anomaly))
    y_perifocal = r * sin(radians(true_anomaly))

    # The z-coordinate is always zero in the perifocal frame:
    return CartesianCoordinate(x=x_perifocal, y=y_perifocal, z=0.0)


# **************************************************************************************


def convert_perifocal_to_eci(
    perifocal: CartesianCoordinate,
    argument_of_perigee: float,
    inclination: float,
    raan: float,
) -> CartesianCoordinate:
    """
    Convert perifocal coordinates to Earth-Centered Inertial (ECI) coordinates.

    Args:
        perifocal (CartesianCoordinate): The perifocal coordinates (x, y, z).
        argument_of_perigee (float): The argument of perigee (ω) (in degrees).
        inclination (float): The inclination (i) (in degrees).
        raan (float): The right ascension of ascending node (Ω) (in degrees).

    Returns:
        CartesianCoordinate: The ECI coordinates (x, y, z).
    """
    # Compose the rotations by argument of perigee about z, inclination about x, then
    # Right Ascension of Ascending Node (RAAN) about z, as R = Rz(Ω) · Rx(i) · Rz(ω):
    rotation = (
        get_rotation_matrix_z(raan)
        @ get_rotation_matrix_x(inclination)
        @ get_rotation_matrix_z(argument_of_perigee)
    )

    # Apply the rotation to move the perifocal coordinates into the ECI frame:
    return get_matrix_vector_product(rotation, perifocal)


# **************************************************************************************


def convert_eci_to_perifocal(
    eci: CartesianCoordinate,
    argument_of_perigee: float,
    inclination: float,
    raan: float,
) -> CartesianCoordinate:
    """
    Convert Earth-Centered Inertial (ECI) coordinates to perifocal coordinates.

    Args:
        eci (CartesianCoordinate): The ECI coordinates (x, y, z).
        argument_of_perigee (float): The argument of perigee (ω) (in degrees).
        inclination (float): The inclination (i) (in degrees).
        raan (float): The right ascension of ascending node (Ω) (in degrees).

    Returns:
        CartesianCoordinate: The perifocal coordinates (x, y, z).
    """
    # Compose the perifocal to ECI rotation, as R = Rz(Ω) · Rx(i) · Rz(ω):
    rotation = (
        get_rotation_matrix_z(raan)
        @ get_rotation_matrix_x(inclination)
        @ get_rotation_matrix_z(argument_of_perigee)
    )

    # A rotation matrix is orthogonal, so its inverse is its transpose:
    return get_matrix_vector_product(get_matrix_transpose(rotation), eci)


# **************************************************************************************


def convert_ecef_to_eci(
    ecef: CartesianCoordinate,
    when: datetime,
    *,
    polar_motion: PolarMotionParameters = PolarMotionParameters(
        x=0.0,
        y=0.0,
    ),
) -> CartesianCoordinate:
    """
    Convert Earth-Centered Earth-Fixed (ECEF) coordinates back to
    Earth-Centered Inertial (ECI) coordinates.

    Args:
        ecef (CartesianCoordinate): The ECEF coordinates (x, y, z).
        when (datetime): The date and time for the conversion.
        polar_motion (PolarMotionParameters): The polar motion parameters (in degrees).

    Returns:
        CartesianCoordinate: The ECI coordinates (x, y, z).
    """
    dut1 = get_ut1_utc_offset(when)

    # Get the Greenwich Mean Sidereal Time (GMST) for the given date:
    GMST = get_greenwich_sidereal_time(
        date=when,
        dut1=dut1,
    )

    # Get the equation of the equinoxes (in degrees):
    E = get_equation_of_the_equinoxes(
        date=when,
    )

    # The library's current ECI frame is true-of-date, so use Greenwich apparent
    # sidereal time:
    GAST = GMST * 15 + E

    x_polar_motion = radians(polar_motion["x"])

    y_polar_motion = radians(polar_motion["y"])

    θ = radians(GAST)

    x1 = ecef["x"]

    y1 = ecef["y"] * cos(y_polar_motion) + ecef["z"] * sin(y_polar_motion)

    z1 = -ecef["y"] * sin(y_polar_motion) + ecef["z"] * cos(y_polar_motion)

    x2 = x1 * cos(x_polar_motion) - z1 * sin(x_polar_motion)

    y2 = y1

    z2 = x1 * sin(x_polar_motion) + z1 * cos(x_polar_motion)

    # Rotate around Z-axis (from ECEF to ECI) using the GAST:
    return CartesianCoordinate(
        x=x2 * cos(θ) - y2 * sin(θ),
        y=x2 * sin(θ) + y2 * cos(θ),
        z=z2,
    )


# **************************************************************************************


def convert_eci_to_ecef(
    eci: CartesianCoordinate,
    when: datetime,
    *,
    polar_motion: PolarMotionParameters = PolarMotionParameters(
        x=0.0,
        y=0.0,
    ),
) -> CartesianCoordinate:
    """
    Convert Earth-Centered Inertial (ECI) coordinates to Earth-Centered Earth Fixed (ECEF)
    coordinates.

    Args:
        eci (CartesianCoordinate): The ECI coordinates (x, y, z).
        when (datetime): The date and time for the conversion.
        polar_motion (PolarMotionParameters): The polar motion parameters (in degrees).

    Returns:
        CartesianCoordinate: The ECEF coordinates (x, y, z).
    """
    dut1 = get_ut1_utc_offset(when)

    # Get the Greenwich Mean Sidereal Time (GMST) for the given date:
    GMST = get_greenwich_sidereal_time(
        date=when,
        dut1=dut1,
    )

    # Get the equation of the equinoxes (in degrees):
    E = get_equation_of_the_equinoxes(
        date=when,
    )

    # The library's current ECI frame is true-of-date, so use Greenwich apparent
    # sidereal time:
    GAST = GMST * 15 + E

    x_polar_motion = radians(polar_motion["x"])

    y_polar_motion = radians(polar_motion["y"])

    θ = radians(GAST)

    # Rotate around Z-axis (from ECI to PEF) using the GAST:
    x1 = eci["x"] * cos(θ) + eci["y"] * sin(θ)

    y1 = -eci["x"] * sin(θ) + eci["y"] * cos(θ)

    z1 = eci["z"]

    # Apply the polar motion (from PEF to ECEF), r_ECEF = R1(-yp) · R2(-xp) · r_PEF:
    x2 = x1 * cos(x_polar_motion) + z1 * sin(x_polar_motion)

    y2 = y1

    z2 = -x1 * sin(x_polar_motion) + z1 * cos(x_polar_motion)

    return CartesianCoordinate(
        x=x2,
        y=y2 * cos(y_polar_motion) - z2 * sin(y_polar_motion),
        z=y2 * sin(y_polar_motion) + z2 * cos(y_polar_motion),
    )


# **************************************************************************************


def convert_eci_to_equatorial(
    eci: CartesianCoordinate,
) -> EquatorialCoordinate:
    """
    Convert ECI coordinates to equatorial coordinates.

    Args:
        eci (CartesianCoordinate): The ECI coordinates (x, y, z).

    Raises:
        ValueError: If the ECI coordinates are a zero vector.

    Returns:
        EquatorialCoordinate: The equatorial coordinates (RA, Dec).
    """
    x, y, z = eci["x"], eci["y"], eci["z"]

    r = sqrt(x**2 + y**2 + z**2)

    if r == 0:
        raise ValueError("Cannot convert zero vector to equatorial coordinates.")

    ra = degrees(atan2(y, x))

    dec = degrees(asin(z / r))

    if ra < 0:
        ra += 360

    return EquatorialCoordinate(ra=ra % 360, dec=dec)


# **************************************************************************************


def convert_eci_to_topocentric(
    eci: CartesianCoordinate,
    when: datetime,
    observer: GeographicCoordinate,
) -> TopocentricCoordinate:
    """
    Convert Earth-Centered Inertial (ECI) coordinates to topocentric coordinates.

    Args:
        eci (CartesianCoordinate): The ECI coordinates (x, y, z).
        when (datetime): The date and time for the conversion.
        observer (GeographicCoordinate): The geographic coordinates (lat, lon, el) of the observer.

    Returns:
        TopocentricCoordinate: The topocentric coordinates (altitude, azimuth, range, time_of_flight).
    """
    # Convert ECI → ECEF at the given time:
    ecef = convert_eci_to_ecef(eci=eci, when=when)

    # Convert ECEF → ENU using the observer's location:
    enu = convert_ecef_to_enu(ecef=ecef, observer=observer)

    # Convert ENU → Horizontal:
    horizontal = convert_enu_to_horizontal(enu=enu)

    # Range from ENU vector magnitude to the satellite (the observer is at the origin
    # as we have already converted to ENU):
    r = sqrt(enu["x"] ** 2 + enu["y"] ** 2 + enu["z"] ** 2)

    # Two-way time of flight (for a light signal):
    time_of_flight = 2 * r / SPEED_OF_LIGHT

    return TopocentricCoordinate(
        at=when,
        altitude=horizontal["alt"],
        azimuth=horizontal["az"],
        range=r,
        time_of_flight=time_of_flight,
    )


# **************************************************************************************


def convert_ecef_to_enu(
    ecef: CartesianCoordinate,
    observer: GeographicCoordinate,
) -> CartesianCoordinate:
    """
    Convert  ECEF (Earth-Centered, Earth-Fixed) coordinates into East-North-Up (ENU)
    coordinates using the observer's latitude (φ) and longitude (θ).

    Args:
        ecef (CartesianCoordinate): The ECEF coordinates (x, y, z).
        observer (GeographicCoordinate): The geographic coordinates (lat, lon, el) of the observer.

    Notes:
        The latitude (φ) and longitude (θ) are in degrees, and the height (el) is in meters above mean sea level.
        The ECEF coordinates (x, y, z) are in meters.
        The ENU coordinates (east, north, up) are in meters.

    Returns:
        CartesianCoordinate: The ENU coordinates (east, north, up).
    """

    site = convert_lla_to_ecef(lla=observer)

    # The ECEF relative coordinates are the coordinates of the observer in the ECEF frame:
    dx = ecef["x"] - site["x"]
    dy = ecef["y"] - site["y"]
    dz = ecef["z"] - site["z"]

    # Convert the latitude and longitude to radians:
    φ = radians(observer["latitude"])
    θ = radians(observer["longitude"])

    # The east coordinate is the projection of the ECEF coordinates onto the local
    # east-west plane. The negative sine is used here because the eastward direction
    # involves a rotation in the negative sense around the z-axis in the ENU
    # coordinate system:
    east = -sin(θ) * dx + cos(θ) * dy

    # The north coordinate is the projection of the ECEF coordinates onto the local
    # meridian:
    north = -sin(φ) * cos(θ) * dx - sin(φ) * sin(θ) * dy + cos(φ) * dz

    # The up coordinate is the projection of the ECEF coordinates onto the local
    # vertical:
    up = cos(φ) * cos(θ) * dx + cos(φ) * sin(θ) * dy + sin(φ) * dz

    # The East North-Up coordinates are now in the rotated frame:
    return CartesianCoordinate(x=east, y=north, z=up)


# **************************************************************************************


def convert_enu_to_horizontal(
    enu: CartesianCoordinate,
) -> HorizontalCoordinate:
    """
    Convert local East-North-Up coordinates to horizontal azimuth and altitude.

    Args:
        enu (CartesianCoordinate): Coordinates in the ENU frame (east, north, up) in meters.

    Returns:
        HorizontalCoordinate: The horizontal coordinates (altitude, azimuth) in degrees.
    """
    # Compute the azimuth along the bearing clockwise from north:
    az = degrees(atan2(enu["x"], enu["y"]))

    if az < 0:
        az += 360.0

    return HorizontalCoordinate(
        {
            "alt": degrees(atan2(enu["z"], sqrt(enu["x"] ** 2 + enu["y"] ** 2))),
            "az": az,
        }
    )


# **************************************************************************************


def convert_ecef_to_lla(
    ecef: CartesianCoordinate,
    *,
    tolerance: float = 1e-12,
    iterations: int = 10,
) -> GeographicCoordinate:
    """
    Convert Earth-Centered Earth-Fixed (ECEF) coordinates to geographic coordinates
    (latitude, longitude, height).

    Args:
        ecef (CartesianCoordinate): The ECEF coordinates (x, y, z).
        tolerance (float): Convergence tolerance for latitude iteration (in radians).
        iterations (int): Maximum number of iterations for convergence.

    Returns:
        GeographicCoordinate: The geographic coordinates for the location.

    Raises:
        ValueError: If the iteration does not converge within the specified iterations.
    """
    earth_radius = EARTH_EQUATORIAL_RADIUS

    x, y, z = ecef["x"], ecef["y"], ecef["z"]

    # Compute the longitude, θ, (in radians):
    θ = atan2(y, x)

    # The flattening factor (f) is the ratio of the difference between the equatorial
    # and polar radii to the equatorial radius, in the WGS-84 ellipsoid model:
    f = EARTH_FLATTENING_FACTOR

    # The square of the flattening factor (FF) is used to calculate the radius of
    # curvature in the prime vertical (N):
    FF = f * (2 - f)

    # Compute the semi-minor axis (b) of the Earth ellipsoid:
    b = earth_radius * (1 - f)

    # Compute the distance from the z-axis:
    r = sqrt(x**2 + y**2)

    # Compute height above the ellipsoid (h) (in meters):
    h = abs(z) - b

    # Handle polar singularity (when directly above a pole, we assume the convention that
    # longitude is zero at the poles):
    if r < 1e-10:
        φ = pi / 2 if z >= 0 else -pi / 2

        return GeographicCoordinate(
            latitude=degrees(φ),
            longitude=0.0,
            elevation=h,
        )

    # Initial estimate for latitude, φ, (in radians) using spherical approximation:
    φ = atan2(z, r * (1 - FF))

    for _ in range(iterations):
        # The radius of curvature in the prime vertical (N) is the Earth’s east–west
        # curvature radius at the given latitude, accounting for ellipsoidal flattening:
        C = 1 / sqrt(1 - (FF * pow(sin(φ), 2)))

        # The radius of curvature in the prime vertical (N):
        N = earth_radius * C

        # Update the estimate for latitude, φ, (in radians):
        φ_prev = φ

        # Compute the current latitude, φ, (in radians):
        φ = atan2(z + FF * N * sin(φ), r)

        # Check for convergence:
        if abs(φ - φ_prev) < tolerance:
            break
    else:
        raise ValueError(
            f"ECEF to LLA conversion did not converge within {iterations} iterations."
        )

    # The radius of curvature in the prime vertical (N) is the Earth’s east–west
    # curvature radius at the given latitude, accounting for ellipsoidal flattening:
    C = 1 / sqrt(1 - (FF * pow(sin(φ), 2)))

    # The radius of curvature in the prime vertical (N):
    N = earth_radius * C

    # Compute height above the ellipsoid (h) (in meters):
    h = r / cos(φ) - N

    return GeographicCoordinate(
        latitude=degrees(φ),
        longitude=degrees(θ),
        elevation=h,
    )


# **************************************************************************************


def convert_lla_to_ecef(
    lla: GeographicCoordinate,
) -> CartesianCoordinate:
    """
    Convert geographic coordinates (latitude, longitude, height) to ECEF coordinates.

    Args:
        lla (GeographicCoordinate): The geographic coordinates for the location.

    Returns:
        CartesianCoordinate: The ECEF coordinates (x, y, z).

    Raises:
        ValueError: If the flattening factor is not between 0 and 1.
        ValueError: If the latitude is not between -90 and 90 degrees.
        ValueError: If the longitude is not between -180 and 180 degrees.
    """
    earth_radius = EARTH_EQUATORIAL_RADIUS

    # Convert the latitude to radians:
    φ = radians(lla["latitude"])

    # Convert the longitude to radians:
    θ = radians(lla["longitude"])

    # The height (el) is the height above the ellipsoid (e.g., the elevation):
    h = lla["elevation"]

    # The flattening factor (f) is the ratio of the difference between the equatorial
    # and polar radii to the equatorial radius, in the WGS-84 ellipsoid model:
    f = EARTH_FLATTENING_FACTOR

    # Ensure that the latitude (φ) is between -π/2 and π/2 radians:
    if abs(φ) > (pi / 2):
        raise ValueError("Latitude must be between -90 and 90 degrees.")

    # Ensure that the longitude (θ) is between -π and π radians:
    if abs(θ) > pi:
        raise ValueError("Longitude must be between -180 and 180 degrees.")

    # Ensure that f is between 0 and 1:
    if f < 0 or f > 1:
        raise ValueError("Earth flattening factor must be between 0 and 1.")

    # The square of the flattening factor (FF) is used to calculate the radius of
    # curvature in the prime vertical (N):
    FF = f * (2 - f)

    # The radius of curvature in the prime vertical (N) is the Earth’s east–west
    # curvature radius at the given latitude, accounting for ellipsoidal flattening:
    C = 1 / sqrt(1 - (FF * pow(sin(φ), 2)))

    # The radius of curvature in the prime vertical (N):
    N = earth_radius * C

    # Compute the x coordinate in the ECEF frame:
    x = (N + h) * cos(φ) * cos(θ)

    # Compute the y coordinate in the ECEF frame:
    y = (N + h) * cos(φ) * sin(θ)

    # Compute the z coordinate in the ECEF frame:
    z = ((N * (1 - FF)) + h) * sin(φ)

    return CartesianCoordinate(
        x=x,
        y=y,
        z=z,
    )


# **************************************************************************************
