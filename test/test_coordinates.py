# **************************************************************************************

# @package        satelles
# @license        MIT License Copyright (c) 2025 Michael J. Roberts

# **************************************************************************************

import unittest
from datetime import datetime, timezone
from math import atan2, cos, degrees, radians, sin, sqrt

from celerity.constants import c as SPEED_OF_LIGHT
from celerity.coordinates import (
    EquatorialCoordinate,
    GeographicCoordinate,
    HorizontalCoordinate,
)
from celerity.equinox import get_equation_of_the_equinoxes
from celerity.temporal import get_greenwich_sidereal_time, get_ut1_utc_offset

from satelles import (
    EARTH_EQUATORIAL_RADIUS,
    EARTH_FLATTENING_FACTOR,
    CartesianCoordinate,
    TopocentricCoordinate,
    convert_ecef_to_eci,
    convert_ecef_to_enu,
    convert_ecef_to_lla,
    convert_eci_to_ecef,
    convert_eci_to_equatorial,
    convert_eci_to_perifocal,
    convert_eci_to_topocentric,
    convert_enu_to_horizontal,
    convert_lla_to_ecef,
    convert_perifocal_to_eci,
    get_eccentric_anomaly,
    get_perifocal_coordinate,
    rotate,
)
from satelles.coordinates import PolarMotionParameters

# **************************************************************************************

# The polar motion from Vallado, "Fundamentals of Astrodynamics and Applications",
# Example 3-15 (xp = -0.140682″, yp = 0.333309″), converted to degrees:
VALLADO_POLAR_MOTION: PolarMotionParameters = PolarMotionParameters(
    x=-0.140682 / 3600,
    y=0.333309 / 3600,
)

# The pseudo Earth-fixed (PEF) position from Vallado, Example 3-15 (in meters):
VALLADO_PEF: CartesianCoordinate = CartesianCoordinate(
    x=-1033475.0312,
    y=7901305.5856,
    z=6380344.5327,
)

# The ITRF position, r_ITRF = rpom · r_PEF, where rpom is ERFA's pom00(xp, yp, 0)
# (pyerfa 2.0.1.5) for the Vallado polar motion above (in meters). This agrees with
# Vallado's published r_ITRF (-1033.4793830, 7901.2952754, 6380.3565958) km to 0.12 mm:
ERFA_ITRF: CartesianCoordinate = CartesianCoordinate(
    x=-1033479.3828855654,
    y=7901295.275415788,
    z=6380356.595751133,
)

# **************************************************************************************


def get_apparent_sidereal_angle(when: datetime) -> float:
    """
    Greenwich apparent sidereal time (in degrees), as used by the ECEF ↔ ECI conversions.
    """
    GMST = get_greenwich_sidereal_time(date=when, dut1=get_ut1_utc_offset(when))

    return GMST * 15 + get_equation_of_the_equinoxes(date=when)


# **************************************************************************************


class TestGetPerifocalPosition(unittest.TestCase):
    def test_zero_eccentricity(self):
        semi_major_axis = 7_000_000.0  # meters
        eccentricity = 0.0
        mean_anomaly = 1.0
        true_anomaly = 2.0

        expected_r = semi_major_axis
        expected_x = expected_r * cos(true_anomaly)
        expected_y = expected_r * sin(true_anomaly)
        expected_z = 0.0

        result = get_perifocal_coordinate(
            semi_major_axis,
            degrees(mean_anomaly),
            degrees(true_anomaly),
            eccentricity,
        )

        self.assertAlmostEqual(result["x"], expected_x, places=6)
        self.assertAlmostEqual(result["y"], expected_y, places=6)
        self.assertAlmostEqual(result["z"], expected_z, places=6)

    def test_nonzero_eccentricity(self):
        semi_major_axis = 7_000_000.0  # meters
        eccentricity = 0.1
        mean_anomaly = 1.2
        true_anomaly = 2.5

        # Compute the eccentric anomaly (E) using get_eccentric_anomaly:
        E = radians(get_eccentric_anomaly(degrees(mean_anomaly), eccentricity))

        expected_r = semi_major_axis * (1 - eccentricity * cos(E))
        expected_x = expected_r * cos(true_anomaly)
        expected_y = expected_r * sin(true_anomaly)
        expected_z = 0.0

        result = get_perifocal_coordinate(
            semi_major_axis,
            degrees(mean_anomaly),
            degrees(true_anomaly),
            eccentricity,
        )

        self.assertAlmostEqual(result["x"], expected_x, places=6)
        self.assertAlmostEqual(result["y"], expected_y, places=6)
        self.assertAlmostEqual(result["z"], expected_z, places=6)

    def test_negative_true_anomaly(self):
        """
        Test that a negative true anomaly (provided in degrees) yields the correct
        perifocal coordinates.
        """
        semi_major_axis = 7_000_000.0  # meters
        eccentricity = 0.2
        mean_anomaly = 0.8
        true_anomaly = -1.0

        # Compute the eccentric anomaly (E) using get_eccentric_anomaly:
        E = radians(get_eccentric_anomaly(degrees(mean_anomaly), eccentricity))
        expected_r = semi_major_axis * (1 - eccentricity * cos(E))
        expected_x = expected_r * cos(true_anomaly)
        expected_y = expected_r * sin(true_anomaly)
        expected_z = 0.0

        result = get_perifocal_coordinate(
            semi_major_axis,
            degrees(mean_anomaly),
            degrees(true_anomaly),
            eccentricity,
        )

        self.assertAlmostEqual(result["x"], expected_x, places=6)
        self.assertAlmostEqual(result["y"], expected_y, places=6)
        self.assertAlmostEqual(result["z"], expected_z, places=6)


# **************************************************************************************


class TestConvertPerifocalToECI(unittest.TestCase):
    def assertCoordinatesAlmostEqual(
        self, coord1: CartesianCoordinate, coord2: CartesianCoordinate, places: int = 6
    ) -> None:
        self.assertAlmostEqual(coord1["x"], coord2["x"], places=places)
        self.assertAlmostEqual(coord1["y"], coord2["y"], places=places)
        self.assertAlmostEqual(coord1["z"], coord2["z"], places=places)

    def test_identity(self) -> None:
        """
        When all angles are zero, the output should equal the input.
        """
        perifocal: CartesianCoordinate = {"x": 1.0, "y": 2.0, "z": 3.0}
        result = convert_perifocal_to_eci(perifocal, 0, 0, 0)
        expected: CartesianCoordinate = {"x": 1.0, "y": 2.0, "z": 3.0}
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_argument_of_perigee_only(self) -> None:
        """
        For input (1, 0, 0) with argument_of_perigee 90° (and other angles zero),
        the expected result should be (0, 1, 0).
        """
        perifocal: CartesianCoordinate = {"x": 1.0, "y": 0.0, "z": 0.0}
        result = convert_perifocal_to_eci(perifocal, 90, 0, 0)
        expected: CartesianCoordinate = {"x": 0.0, "y": 1.0, "z": 0.0}
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_all_rotations(self) -> None:
        """
        Test with all angles set to 90° for input (1, 0, 0).
        Step-by-step:
          - Rotate (1, 0, 0) by 90° about z: (0, 1, 0)
          - Rotate (0, 1, 0) by 90° about x: (0, 0, 1)
          - Rotate (0, 0, 1) by 90° about z: (0, 0, 1) (unchanged)
        Expected result: (0, 0, 1)
        """
        perifocal: CartesianCoordinate = {"x": 1.0, "y": 0.0, "z": 0.0}
        result = convert_perifocal_to_eci(perifocal, 90, 90, 90)
        expected: CartesianCoordinate = {"x": 0.0, "y": 0.0, "z": 1.0}
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_complex_rotation(self) -> None:
        """
        For input (1, 1, 0) with angles (45, 45, 45):
        Expected result (approximately): (-0.70710678, 0.70710678, 1.0)
        """
        perifocal: CartesianCoordinate = {"x": 1.0, "y": 1.0, "z": 0.0}
        result = convert_perifocal_to_eci(perifocal, 45, 45, 45)
        expected: CartesianCoordinate = {"x": -0.70710678, "y": 0.70710678, "z": 1.0}
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_matches_chained_rotations(self) -> None:
        """
        The result should match rotating by ω about z, i about x, then Ω about z.
        """
        perifocal: CartesianCoordinate = {"x": 6524.834, "y": -1234.5, "z": 12.25}

        for ω, i, Ω in ((0.0, 0.0, 0.0), (30.5, 51.6, 247.4), (-73.2, 98.7, 12.0)):
            with self.subTest(argument_of_perigee=ω, inclination=i, raan=Ω):
                result = convert_perifocal_to_eci(perifocal, ω, i, Ω)
                expected = rotate(rotate(rotate(perifocal, ω, "z"), i, "x"), Ω, "z")
                self.assertCoordinatesAlmostEqual(result, expected, places=9)

    def test_preserves_magnitude(self) -> None:
        """
        The rotation should not change the length of the position vector.
        """
        perifocal: CartesianCoordinate = {"x": 6524.834, "y": -1234.5, "z": 12.25}
        result = convert_perifocal_to_eci(perifocal, 30.5, 51.6, 247.4)
        self.assertAlmostEqual(
            sqrt(result["x"] ** 2 + result["y"] ** 2 + result["z"] ** 2),
            sqrt(perifocal["x"] ** 2 + perifocal["y"] ** 2 + perifocal["z"] ** 2),
            places=9,
        )

    def test_round_trip_with_eci_to_perifocal(self) -> None:
        """
        Converting to ECI and back to perifocal should restore the input.
        """
        perifocal: CartesianCoordinate = {"x": 6524.834, "y": -1234.5, "z": 12.25}
        eci = convert_perifocal_to_eci(perifocal, 30.5, 51.6, 247.4)
        result = convert_eci_to_perifocal(eci, 30.5, 51.6, 247.4)
        self.assertCoordinatesAlmostEqual(result, perifocal, places=9)

    def test_returns_cartesian_coordinate(self) -> None:
        """
        The result should be a plain CartesianCoordinate dict.
        """
        perifocal: CartesianCoordinate = {"x": 1.0, "y": 2.0, "z": 3.0}
        result = convert_perifocal_to_eci(perifocal, 30.5, 51.6, 247.4)
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), {"x", "y", "z"})


# **************************************************************************************


class TestConvertECEFToECI(unittest.TestCase):
    def assertCoordinatesAlmostEqual(
        self, coord1: CartesianCoordinate, coord2: CartesianCoordinate, places: int = 4
    ) -> None:
        self.assertAlmostEqual(coord1["x"], coord2["x"], places=places)
        self.assertAlmostEqual(coord1["y"], coord2["y"], places=places)
        self.assertAlmostEqual(coord1["z"], coord2["z"], places=places)

    def test_identity(self) -> None:
        """
        Verifies the conversion from ECEF to ECI coordinates for a specific
        date and time.
        """
        ecef: CartesianCoordinate = CartesianCoordinate(
            {
                "x": 1.7748323217117372,
                "y": -1.3601361070890385,
                "z": 3.0,
            }
        )
        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        result = convert_ecef_to_eci(ecef, when)
        expected: CartesianCoordinate = {"x": 1.0, "y": 2.0, "z": 3.0}

        self.assertCoordinatesAlmostEqual(result, expected)

    def test_rotation_90_degrees(self) -> None:
        """
        With GMST = 90°, ECEF (0,-1,0) should become ECI (1,0,0).
        """
        ecef: CartesianCoordinate = CartesianCoordinate(
            {
                "x": 0,
                "y": -1,
                "z": 0.0,
            }
        )

        when = datetime(
            2025, 1, 1, 23, 12, 35, 600000
        )  # A time roughly giving 90° GMST

        result = convert_ecef_to_eci(ecef, when)
        expected: CartesianCoordinate = {"x": 1.0, "y": 0.0, "z": 0.0}

        self.assertCoordinatesAlmostEqual(result, expected, 4)

    def test_nontrivial_rotation(self) -> None:
        """
        With a realistic GMST, ECEF coordinates rotate correctly to ECI.
        """
        eci: CartesianCoordinate = CartesianCoordinate(
            {
                "x": 1.0,
                "y": 1.0,
                "z": 0.0,
            }
        )

        when = datetime(2025, 1, 1, 3, 0, 0)

        GMST = get_greenwich_sidereal_time(date=when)

        E = get_equation_of_the_equinoxes(date=when)

        GAST = GMST * 15 + E

        ecef: CartesianCoordinate = CartesianCoordinate(
            {
                "x": (eci["x"] * cos(radians(GAST))) + (eci["y"] * sin(radians(GAST))),
                "y": -(eci["x"] * sin(radians(GAST))) + (eci["y"] * cos(radians(GAST))),
                "z": eci["z"],
            }
        )

        expected = CartesianCoordinate(
            {
                "x": 1.0,
                "y": 1.0,
                "z": 0.0,
            }
        )

        result = convert_ecef_to_eci(ecef, when)
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_x_polar_motion_affects_z_component(self) -> None:
        """
        X polar motion should tilt ECEF +x toward +z before the sidereal rotation.
        """
        ecef: CartesianCoordinate = CartesianCoordinate(
            {
                "x": 1.0,
                "y": 0.0,
                "z": 0.0,
            }
        )
        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        result = convert_ecef_to_eci(
            ecef=ecef,
            when=when,
            polar_motion={"x": 1.0, "y": 0.0},
        )

        self.assertAlmostEqual(result["z"], sin(radians(1.0)), places=6)

    def test_y_polar_motion_affects_z_component(self) -> None:
        """
        Y polar motion should tilt ECEF +y toward -z before the sidereal rotation.
        """
        ecef: CartesianCoordinate = CartesianCoordinate(
            {
                "x": 0.0,
                "y": 1.0,
                "z": 0.0,
            }
        )
        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        result = convert_ecef_to_eci(
            ecef=ecef,
            when=when,
            polar_motion={"x": 0.0, "y": 1.0},
        )

        self.assertAlmostEqual(result["z"], -sin(radians(1.0)), places=6)

    def test_polar_motion_matches_erfa_pom00_transpose(self) -> None:
        """
        The polar motion step (ITRF → PEF) should match the transpose of ERFA's pom00
        for the Vallado Example 3-15 polar motion.
        """
        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        eci = convert_ecef_to_eci(
            ecef=ERFA_ITRF,
            when=when,
            polar_motion=VALLADO_POLAR_MOTION,
        )

        # Undo the sidereal rotation alone to recover the PEF position:
        result = convert_eci_to_ecef(eci=eci, when=when)

        self.assertAlmostEqual(result["x"], VALLADO_PEF["x"], delta=1e-4)
        self.assertAlmostEqual(result["y"], VALLADO_PEF["y"], delta=1e-4)
        self.assertAlmostEqual(result["z"], VALLADO_PEF["z"], delta=1e-4)

    def test_matches_chained_rotations(self) -> None:
        """
        The result should match rotating by -yp about x, -xp about y, then GAST about z.
        """
        ecef: CartesianCoordinate = CartesianCoordinate(
            x=-1033479.3828855654,
            y=7901295.275415788,
            z=6380356.595751133,
        )

        when = datetime(2025, 1, 1, 3, 0, 0, tzinfo=timezone.utc)

        GAST = get_apparent_sidereal_angle(when)

        for xp, yp in ((0.0, 0.0), (0.5, -0.25), (-0.140682 / 3600, 0.333309 / 3600)):
            with self.subTest(xp=xp, yp=yp):
                result = convert_ecef_to_eci(
                    ecef=ecef,
                    when=when,
                    polar_motion=PolarMotionParameters(x=xp, y=yp),
                )
                expected = rotate(rotate(rotate(ecef, -yp, "x"), -xp, "y"), GAST, "z")
                self.assertAlmostEqual(result["x"], expected["x"], delta=1e-6)
                self.assertAlmostEqual(result["y"], expected["y"], delta=1e-6)
                self.assertAlmostEqual(result["z"], expected["z"], delta=1e-6)

    def test_preserves_magnitude(self) -> None:
        """
        The rotation should not change the length of the position vector.
        """
        ecef: CartesianCoordinate = CartesianCoordinate(
            x=-1033479.3828855654,
            y=7901295.275415788,
            z=6380356.595751133,
        )

        result = convert_ecef_to_eci(
            ecef=ecef,
            when=datetime(2025, 1, 1, 3, 0, 0, tzinfo=timezone.utc),
            polar_motion=PolarMotionParameters(x=0.5, y=-0.25),
        )

        self.assertAlmostEqual(
            sqrt(result["x"] ** 2 + result["y"] ** 2 + result["z"] ** 2),
            sqrt(ecef["x"] ** 2 + ecef["y"] ** 2 + ecef["z"] ** 2),
            delta=1e-6,
        )

    def test_round_trip_with_eci_to_ecef(self) -> None:
        """
        ECEF → ECI → ECEF with non-zero polar motion should return the original position.
        """
        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        ecef: CartesianCoordinate = CartesianCoordinate(
            x=-1033479.3828855654,
            y=7901295.275415788,
            z=6380356.595751133,
        )

        eci = convert_ecef_to_eci(
            ecef=ecef,
            when=when,
            polar_motion=VALLADO_POLAR_MOTION,
        )

        result = convert_eci_to_ecef(
            eci=eci,
            when=when,
            polar_motion=VALLADO_POLAR_MOTION,
        )

        self.assertAlmostEqual(result["x"], ecef["x"], delta=1e-6)
        self.assertAlmostEqual(result["y"], ecef["y"], delta=1e-6)
        self.assertAlmostEqual(result["z"], ecef["z"], delta=1e-6)

    def test_returns_cartesian_coordinate(self) -> None:
        """
        The result should be a plain CartesianCoordinate dict.
        """
        result = convert_ecef_to_eci(
            ecef=CartesianCoordinate(x=1.0, y=2.0, z=3.0),
            when=datetime(2025, 1, 1, 3, 0, 0, tzinfo=timezone.utc),
        )
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), {"x", "y", "z"})


# **************************************************************************************


class TestConvertECIToECEF(unittest.TestCase):
    def assertCoordinatesAlmostEqual(
        self, coord1: CartesianCoordinate, coord2: CartesianCoordinate, places: int = 6
    ) -> None:
        self.assertAlmostEqual(coord1["x"], coord2["x"], places=places)
        self.assertAlmostEqual(coord1["y"], coord2["y"], places=places)
        self.assertAlmostEqual(coord1["z"], coord2["z"], places=places)

    def test_identity(self) -> None:
        """
        Verifies the conversion from ECI to ECEF coordinates for a specific
        date and time.
        """
        eci: CartesianCoordinate = {"x": 1.0, "y": 2.0, "z": 3.0}
        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        result = convert_eci_to_ecef(eci, when)
        expected: CartesianCoordinate = CartesianCoordinate(
            {
                "x": 1.7748262585634051,
                "y": -1.3601440188133849,
                "z": 3.0,
            }
        )
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_rotation_90_degrees(self) -> None:
        """
        With GMST = 90°, ECI (1,0,0) should become ECEF (0,-1,0).
        """
        eci: CartesianCoordinate = CartesianCoordinate(
            {
                "x": 1.0,
                "y": 0.0,
                "z": 0.0,
            }
        )
        when = datetime(
            2025, 1, 1, 23, 12, 35, 600000
        )  # A time roughly giving 90° GMST

        result = convert_eci_to_ecef(eci, when)
        expected: CartesianCoordinate = CartesianCoordinate(
            {
                "x": 0,
                "y": -1,
                "z": 0.0,
            }
        )
        self.assertCoordinatesAlmostEqual(result, expected, 4)

    def test_nontrivial_rotation(self) -> None:
        """
        With a realistic GMST, ECI coordinates rotate correctly to ECEF.
        """
        eci: CartesianCoordinate = CartesianCoordinate(
            {
                "x": 1.0,
                "y": 1.0,
                "z": 0.0,
            }
        )
        when = datetime(2025, 1, 1, 3, 0, 0)  # Arbitrary realistic datetime

        expected: CartesianCoordinate = CartesianCoordinate(
            {
                "x": -0.2704026305470004,
                "y": -1.3881219029297327,
                "z": eci["z"],
            }
        )

        result = convert_eci_to_ecef(eci, when)
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_x_polar_motion_affects_z_component(self) -> None:
        """
        X polar motion should tilt PEF +x toward -z after the sidereal rotation.
        """
        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        # The ECI vector that the sidereal rotation alone carries onto PEF +x:
        eci = convert_ecef_to_eci(
            ecef=CartesianCoordinate(x=1.0, y=0.0, z=0.0),
            when=when,
        )

        result = convert_eci_to_ecef(
            eci=eci,
            when=when,
            polar_motion={"x": 1.0, "y": 0.0},
        )

        self.assertAlmostEqual(result["z"], -sin(radians(1.0)), places=6)

    def test_y_polar_motion_affects_z_component(self) -> None:
        """
        Y polar motion should tilt PEF +y toward +z after the sidereal rotation.
        """
        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        # The ECI vector that the sidereal rotation alone carries onto PEF +y:
        eci = convert_ecef_to_eci(
            ecef=CartesianCoordinate(x=0.0, y=1.0, z=0.0),
            when=when,
        )

        result = convert_eci_to_ecef(
            eci=eci,
            when=when,
            polar_motion={"x": 0.0, "y": 1.0},
        )

        self.assertAlmostEqual(result["z"], sin(radians(1.0)), places=6)

    def test_polar_motion_matches_erfa_pom00(self) -> None:
        """
        The polar motion step (PEF → ITRF) should match ERFA's pom00 for the Vallado
        Example 3-15 polar motion.
        """
        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        # The ECI position that the sidereal rotation alone carries onto the PEF position:
        eci = convert_ecef_to_eci(ecef=VALLADO_PEF, when=when)

        result = convert_eci_to_ecef(
            eci=eci,
            when=when,
            polar_motion=VALLADO_POLAR_MOTION,
        )

        self.assertAlmostEqual(result["x"], ERFA_ITRF["x"], delta=1e-4)
        self.assertAlmostEqual(result["y"], ERFA_ITRF["y"], delta=1e-4)
        self.assertAlmostEqual(result["z"], ERFA_ITRF["z"], delta=1e-4)

    def test_round_trip_with_polar_motion_is_identity(self) -> None:
        """
        ECI → ECEF → ECI with non-zero polar motion should return the original position.
        """
        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        eci: CartesianCoordinate = CartesianCoordinate(
            x=5102508.958,
            y=6123011.401,
            z=6378136.928,
        )

        ecef = convert_eci_to_ecef(
            eci=eci,
            when=when,
            polar_motion=VALLADO_POLAR_MOTION,
        )

        result = convert_ecef_to_eci(
            ecef=ecef,
            when=when,
            polar_motion=VALLADO_POLAR_MOTION,
        )

        self.assertAlmostEqual(result["x"], eci["x"], delta=1e-4)
        self.assertAlmostEqual(result["y"], eci["y"], delta=1e-4)
        self.assertAlmostEqual(result["z"], eci["z"], delta=1e-4)

    def test_matches_chained_rotations(self) -> None:
        """
        The result should match rotating by -GAST about z, xp about y, then yp about x.
        """
        eci: CartesianCoordinate = CartesianCoordinate(
            x=5102508.958,
            y=6123011.401,
            z=6378136.928,
        )

        when = datetime(2025, 1, 1, 3, 0, 0, tzinfo=timezone.utc)

        GAST = get_apparent_sidereal_angle(when)

        for xp, yp in ((0.0, 0.0), (0.5, -0.25), (-0.140682 / 3600, 0.333309 / 3600)):
            with self.subTest(xp=xp, yp=yp):
                result = convert_eci_to_ecef(
                    eci=eci,
                    when=when,
                    polar_motion=PolarMotionParameters(x=xp, y=yp),
                )
                expected = rotate(rotate(rotate(eci, -GAST, "z"), xp, "y"), yp, "x")
                self.assertAlmostEqual(result["x"], expected["x"], delta=1e-6)
                self.assertAlmostEqual(result["y"], expected["y"], delta=1e-6)
                self.assertAlmostEqual(result["z"], expected["z"], delta=1e-6)

    def test_preserves_magnitude(self) -> None:
        """
        The rotation should not change the length of the position vector.
        """
        eci: CartesianCoordinate = CartesianCoordinate(
            x=5102508.958,
            y=6123011.401,
            z=6378136.928,
        )

        result = convert_eci_to_ecef(
            eci=eci,
            when=datetime(2025, 1, 1, 3, 0, 0, tzinfo=timezone.utc),
            polar_motion=PolarMotionParameters(x=0.5, y=-0.25),
        )

        self.assertAlmostEqual(
            sqrt(result["x"] ** 2 + result["y"] ** 2 + result["z"] ** 2),
            sqrt(eci["x"] ** 2 + eci["y"] ** 2 + eci["z"] ** 2),
            delta=1e-6,
        )

    def test_returns_cartesian_coordinate(self) -> None:
        """
        The result should be a plain CartesianCoordinate dict.
        """
        result = convert_eci_to_ecef(
            eci=CartesianCoordinate(x=1.0, y=2.0, z=3.0),
            when=datetime(2025, 1, 1, 3, 0, 0, tzinfo=timezone.utc),
        )
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), {"x", "y", "z"})


# **************************************************************************************


class TestConvertECIToEquatorial(unittest.TestCase):
    def assertEquatorialAlmostEqual(
        self,
        coord1: EquatorialCoordinate,
        coord2: EquatorialCoordinate,
        places: int = 6,
    ) -> None:
        self.assertAlmostEqual(coord1["ra"], coord2["ra"], places=places)
        self.assertAlmostEqual(coord1["dec"], coord2["dec"], places=places)

    def test_positive_x_axis(self) -> None:
        """
        For an ECI coordinate along the +x-axis: (1, 0, 0)
        Expected equatorial coordinates: RA = 0°, Dec = 0°.
        """
        eci: CartesianCoordinate = {"x": 1.0, "y": 0.0, "z": 0.0}
        result = convert_eci_to_equatorial(eci)
        expected: EquatorialCoordinate = {"ra": 0.0, "dec": 0.0}
        self.assertEquatorialAlmostEqual(result, expected)

    def test_positive_y_axis(self) -> None:
        """
        For an ECI coordinate along the +y-axis: (0, 1, 0)
        Expected equatorial coordinates: RA = 90°, Dec = 0°.
        """
        eci: CartesianCoordinate = {"x": 0.0, "y": 1.0, "z": 0.0}
        result = convert_eci_to_equatorial(eci)
        expected: EquatorialCoordinate = {"ra": 90.0, "dec": 0.0}
        self.assertEquatorialAlmostEqual(result, expected)

    def test_positive_z_axis(self) -> None:
        """
        For an ECI coordinate along the +z-axis: (0, 0, 1)
        Expected equatorial coordinates: RA = 0° (ambiguous), Dec = 90°.
        """
        eci: CartesianCoordinate = {"x": 0.0, "y": 0.0, "z": 1.0}
        result = convert_eci_to_equatorial(eci)
        expected: EquatorialCoordinate = {"ra": 0.0, "dec": 90.0}
        self.assertEquatorialAlmostEqual(result, expected)

    def test_negative_x_axis(self) -> None:
        """
        For an ECI coordinate along the -x-axis: (-1, 0, 0)
        Expected equatorial coordinates: RA = 180°, Dec = 0°.
        """
        eci: CartesianCoordinate = {"x": -1.0, "y": 0.0, "z": 0.0}
        result = convert_eci_to_equatorial(eci)
        expected: EquatorialCoordinate = {"ra": 180.0, "dec": 0.0}
        self.assertEquatorialAlmostEqual(result, expected)

    def test_negative_y(self) -> None:
        """
        For an ECI coordinate: (1, -1, 0)
        Here, RA = degrees(atan2(-1, 1)) = -45°, which should be adjusted to 315°.
        Dec = 0°.
        """
        eci: CartesianCoordinate = {"x": 1.0, "y": -1.0, "z": 0.0}
        result = convert_eci_to_equatorial(eci)
        expected: EquatorialCoordinate = {"ra": 315.0, "dec": 0.0}
        self.assertEquatorialAlmostEqual(result, expected)

    def test_negative_z(self) -> None:
        """
        For an ECI coordinate: (0, 1, -1)
        r = sqrt(0^2 + 1^2 + (-1)^2) = sqrt(2).
        RA = 90°; Dec = degrees(asin(-1/sqrt(2))) ≈ -45°.
        """
        eci: CartesianCoordinate = {"x": 0.0, "y": 1.0, "z": -1.0}
        result = convert_eci_to_equatorial(eci)
        expected: EquatorialCoordinate = {"ra": 90.0, "dec": -45.0}
        self.assertEquatorialAlmostEqual(result, expected)

    def test_non_trivial(self) -> None:
        """
        For an ECI coordinate: (1, 1, 1)
        r = sqrt(3); RA = degrees(atan2(1, 1)) = 45°;
        Dec = degrees(asin(1/sqrt(3))) ≈ 35.26439°.
        """
        eci: CartesianCoordinate = {"x": 1.0, "y": 1.0, "z": 1.0}
        result = convert_eci_to_equatorial(eci)
        expected: EquatorialCoordinate = {"ra": 45.0, "dec": 35.26439}
        self.assertEquatorialAlmostEqual(result, expected)


# **************************************************************************************


class TestConvertECIToPerifocal(unittest.TestCase):
    def assertCoordinatesAlmostEqual(
        self, coord1: CartesianCoordinate, coord2: CartesianCoordinate, places: int = 6
    ) -> None:
        self.assertAlmostEqual(coord1["x"], coord2["x"], places=places)
        self.assertAlmostEqual(coord1["y"], coord2["y"], places=places)
        self.assertAlmostEqual(coord1["z"], coord2["z"], places=places)

    def test_identity(self) -> None:
        """
        When all angles are zero, the output should equal the input.
        """
        eci: CartesianCoordinate = {"x": 1.0, "y": 2.0, "z": 3.0}
        result = convert_eci_to_perifocal(eci, 0, 0, 0)
        expected: CartesianCoordinate = {"x": 1.0, "y": 2.0, "z": 3.0}
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_argument_of_perigee_only(self) -> None:
        """
        For input (0, 1, 0) with argument_of_perigee 90° (and other angles zero),
        the expected result should be (1, 0, 0).
        """
        eci: CartesianCoordinate = {"x": 0.0, "y": 1.0, "z": 0.0}
        result = convert_eci_to_perifocal(eci, 90, 0, 0)
        expected: CartesianCoordinate = {"x": 1.0, "y": 0.0, "z": 0.0}
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_all_rotations(self) -> None:
        """
        Test with all angles set to 90° for input (0, 0, 1).
        Step-by-step:
          - Rotate (0, 0, 1) by 90° about z: (0, 0, 1) (unchanged)
          - Rotate (0, 0, 1) by 90° about x: (0, -1, 0)
          - Rotate (0, -1, 0) by 90° about z: (1, 0, 0)
        Expected result: (0, 0, 1)
        """
        eci: CartesianCoordinate = {"x": 0.0, "y": 0.0, "z": 1.0}
        result = convert_eci_to_perifocal(eci, 90, 90, 90)
        expected: CartesianCoordinate = {"x": 1.0, "y": 0.0, "z": 0.0}
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_complex_rotation(self) -> None:
        """
        For input (-0.70710678, 0.70710678, 1.0) with angles (45, 45, 45):
        Expected result (approximately): (1, 1, 0)
        """
        eci: CartesianCoordinate = {"x": -0.70710678, "y": 0.70710678, "z": 1.0}
        result = convert_eci_to_perifocal(eci, 45, 45, 45)
        expected: CartesianCoordinate = {"x": 1.0, "y": 1.0, "z": 0.0}
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_matches_chained_inverse_rotations(self) -> None:
        """
        The result should match rotating by -Ω about z, -i about x, then -ω about z.
        """
        eci: CartesianCoordinate = {"x": -4321.75, "y": 5012.5, "z": 1789.125}

        for ω, i, Ω in ((0.0, 0.0, 0.0), (30.5, 51.6, 247.4), (-73.2, 98.7, 12.0)):
            with self.subTest(argument_of_perigee=ω, inclination=i, raan=Ω):
                result = convert_eci_to_perifocal(eci, ω, i, Ω)
                expected = rotate(rotate(rotate(eci, -Ω, "z"), -i, "x"), -ω, "z")
                self.assertCoordinatesAlmostEqual(result, expected, places=9)

    def test_preserves_magnitude(self) -> None:
        """
        The rotation should not change the length of the position vector.
        """
        eci: CartesianCoordinate = {"x": -4321.75, "y": 5012.5, "z": 1789.125}
        result = convert_eci_to_perifocal(eci, 30.5, 51.6, 247.4)
        self.assertAlmostEqual(
            sqrt(result["x"] ** 2 + result["y"] ** 2 + result["z"] ** 2),
            sqrt(eci["x"] ** 2 + eci["y"] ** 2 + eci["z"] ** 2),
            places=9,
        )

    def test_round_trip_with_perifocal_to_eci(self) -> None:
        """
        Converting to perifocal and back to ECI should restore the input.
        """
        eci: CartesianCoordinate = {"x": -4321.75, "y": 5012.5, "z": 1789.125}
        perifocal = convert_eci_to_perifocal(eci, 30.5, 51.6, 247.4)
        result = convert_perifocal_to_eci(perifocal, 30.5, 51.6, 247.4)
        self.assertCoordinatesAlmostEqual(result, eci, places=9)

    def test_returns_cartesian_coordinate(self) -> None:
        """
        The result should be a plain CartesianCoordinate dict.
        """
        eci: CartesianCoordinate = {"x": 1.0, "y": 2.0, "z": 3.0}
        result = convert_eci_to_perifocal(eci, 30.5, 51.6, 247.4)
        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), {"x", "y", "z"})


# **************************************************************************************


class TestConvertECIToTopocentric(unittest.TestCase):
    def assertTopocentricAlmostEqual(
        self,
        result: TopocentricCoordinate,
        expected: TopocentricCoordinate,
        places: int = 4,
    ) -> None:
        self.assertEqual(result["at"], expected["at"])
        self.assertAlmostEqual(result["altitude"], expected["altitude"], places=places)
        self.assertAlmostEqual(result["azimuth"], expected["azimuth"], places=places)
        self.assertAlmostEqual(result["range"], expected["range"], places=places)
        self.assertAlmostEqual(
            result["time_of_flight"], expected["time_of_flight"], places=places
        )

    def test_directly_overhead(self) -> None:
        """
        At latitude=0°, longitude=0°, a satellite 400km directly above should have
        altitude=90° and range=400km.
        """
        observer = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )

        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        height = 400_000.0

        ecef = CartesianCoordinate(
            {
                "x": EARTH_EQUATORIAL_RADIUS + height,
                "y": 0.0,
                "z": 0.0,
            }
        )

        eci = convert_ecef_to_eci(ecef=ecef, when=when)

        result = convert_eci_to_topocentric(eci=eci, when=when, observer=observer)

        # The azimuth is undefined at the zenith (the east and north components are
        # only floating point residuals), so it is deliberately not asserted here:
        self.assertEqual(result["at"], when)
        self.assertAlmostEqual(result["altitude"], 90.0, places=4)
        self.assertAlmostEqual(result["range"], 400_000.0, places=4)
        self.assertAlmostEqual(
            result["time_of_flight"], 2 * 400_000.0 / SPEED_OF_LIGHT, places=4
        )

    def test_pure_east(self) -> None:
        """
        At latitude=0°, longitude=0°, a satellite at ECEF (R, R, 0) should have
        azimuth=90° and altitude=0°.
        """
        observer = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )

        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        ecef = CartesianCoordinate(
            {
                "x": EARTH_EQUATORIAL_RADIUS,
                "y": EARTH_EQUATORIAL_RADIUS,
                "z": 0.0,
            }
        )
        eci = convert_ecef_to_eci(ecef=ecef, when=when)

        result = convert_eci_to_topocentric(eci=eci, when=when, observer=observer)

        expected = TopocentricCoordinate(
            at=when,
            altitude=0.0,
            azimuth=90.0,
            range=EARTH_EQUATORIAL_RADIUS,
            time_of_flight=2 * EARTH_EQUATORIAL_RADIUS / SPEED_OF_LIGHT,
        )

        self.assertTopocentricAlmostEqual(result, expected)

    def test_pure_north(self) -> None:
        """
        At latitude=0°, longitude=0°, a satellite at ECEF (R, 0, R) should have
        azimuth=0° and altitude=0°.
        """
        observer = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )

        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        ecef = CartesianCoordinate(
            {
                "x": EARTH_EQUATORIAL_RADIUS,
                "y": 0.0,
                "z": EARTH_EQUATORIAL_RADIUS,
            }
        )

        eci = convert_ecef_to_eci(ecef=ecef, when=when)

        result = convert_eci_to_topocentric(eci=eci, when=when, observer=observer)

        expected = TopocentricCoordinate(
            at=when,
            altitude=0.0,
            azimuth=0.0,
            range=EARTH_EQUATORIAL_RADIUS,
            time_of_flight=2 * EARTH_EQUATORIAL_RADIUS / SPEED_OF_LIGHT,
        )

        self.assertTopocentricAlmostEqual(result, expected)

    def test_pure_west(self) -> None:
        """
        At latitude=0°, longitude=0°, a satellite at ECEF (R, -R, 0) should have
        azimuth=270° and altitude=0°.
        """
        observer = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )

        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        ecef = CartesianCoordinate(
            {
                "x": EARTH_EQUATORIAL_RADIUS,
                "y": -EARTH_EQUATORIAL_RADIUS,
                "z": 0.0,
            }
        )
        eci = convert_ecef_to_eci(ecef=ecef, when=when)

        result = convert_eci_to_topocentric(eci=eci, when=when, observer=observer)

        expected = TopocentricCoordinate(
            at=when,
            altitude=0.0,
            azimuth=270.0,
            range=EARTH_EQUATORIAL_RADIUS,
            time_of_flight=2 * EARTH_EQUATORIAL_RADIUS / SPEED_OF_LIGHT,
        )

        self.assertTopocentricAlmostEqual(result, expected)

    def test_pure_south(self) -> None:
        """
        At latitude=0°, longitude=0°, a satellite at ECEF (R, 0, -R) should have
        azimuth=180° and altitude=0°.
        """
        observer = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )

        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        ecef = CartesianCoordinate(
            {
                "x": EARTH_EQUATORIAL_RADIUS,
                "y": 0.0,
                "z": -EARTH_EQUATORIAL_RADIUS,
            }
        )
        eci = convert_ecef_to_eci(ecef=ecef, when=when)

        result = convert_eci_to_topocentric(eci=eci, when=when, observer=observer)

        expected = TopocentricCoordinate(
            at=when,
            altitude=0.0,
            azimuth=180.0,
            range=EARTH_EQUATORIAL_RADIUS,
            time_of_flight=2 * EARTH_EQUATORIAL_RADIUS / SPEED_OF_LIGHT,
        )

        self.assertTopocentricAlmostEqual(result, expected)

    def test_northeast_elevated(self) -> None:
        """
        At latitude=0°, longitude=0°, a satellite offset +100km in each of up, east,
        and north should have azimuth=45°.
        """
        observer = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )

        when = datetime(2025, 1, 1, 0, 0, 0, tzinfo=timezone.utc)

        offset = 100_000.0

        ecef = CartesianCoordinate(
            {
                "x": EARTH_EQUATORIAL_RADIUS + offset,
                "y": offset,
                "z": offset,
            }
        )

        eci = convert_ecef_to_eci(ecef=ecef, when=when)

        expected_range = sqrt(offset**2 + offset**2 + offset**2)

        result = convert_eci_to_topocentric(eci=eci, when=when, observer=observer)

        expected = TopocentricCoordinate(
            at=when,
            altitude=degrees(atan2(offset, sqrt(offset**2 + offset**2))),
            azimuth=45.0,
            range=expected_range,
            time_of_flight=2 * expected_range / SPEED_OF_LIGHT,
        )

        self.assertTopocentricAlmostEqual(result, expected)


# **************************************************************************************


class TestConvertECEFToEastNorthUp(unittest.TestCase):
    def assertCoordinatesAlmostEqual(
        self, coord1: CartesianCoordinate, coord2: CartesianCoordinate, places: int = 6
    ) -> None:
        self.assertAlmostEqual(coord1["x"], coord2["x"], places=places)
        self.assertAlmostEqual(coord1["y"], coord2["y"], places=places)
        self.assertAlmostEqual(coord1["z"], coord2["z"], places=places)

    def test_zero_offset(self):
        """
        If the satellite ECEF equals the observer's ECEF, ENU should be (0, 0, 0).
        """
        observer = GeographicCoordinate(
            {
                "latitude": 10.0,
                "longitude": 20.0,
                "elevation": 100.0,
            }
        )
        site_ecef = convert_lla_to_ecef(lla=observer)

        result = convert_ecef_to_enu(ecef=site_ecef, observer=observer)
        expected = CartesianCoordinate({"x": 0.0, "y": 0.0, "z": 0.0})

        self.assertCoordinatesAlmostEqual(result, expected)

    def test_pure_east(self):
        """
        At latitude=0°, longitude=0°, an offset of +1 m in ECEF y should map to +1 m East.
        """
        observer = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )
        site_ecef = convert_lla_to_ecef(lla=observer)
        sat_ecef = CartesianCoordinate(
            {
                "x": site_ecef["x"],
                "y": site_ecef["y"] + 1.0,
                "z": site_ecef["z"],
            }
        )

        result = convert_ecef_to_enu(ecef=sat_ecef, observer=observer)
        expected = CartesianCoordinate({"x": 1.0, "y": 0.0, "z": 0.0})

        self.assertCoordinatesAlmostEqual(result, expected)

    def test_pure_north(self):
        """
        At latitude=0°, longitude=0°, an offset of +1 m in ECEF z should map to +1 m North.
        """
        observer = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )
        site_ecef = convert_lla_to_ecef(lla=observer)
        sat_ecef = CartesianCoordinate(
            {
                "x": site_ecef["x"],
                "y": site_ecef["y"],
                "z": site_ecef["z"] + 1.0,
            }
        )

        result = convert_ecef_to_enu(ecef=sat_ecef, observer=observer)
        expected = CartesianCoordinate({"x": 0.0, "y": 1.0, "z": 0.0})

        self.assertCoordinatesAlmostEqual(result, expected)

    def test_pure_up(self):
        """
        At latitude=0°, longitude=0°, an offset of +1 m in ECEF x should map to +1 m Up.
        """
        observer = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )
        site_ecef = convert_lla_to_ecef(lla=observer)
        sat_ecef = CartesianCoordinate(
            {
                "x": site_ecef["x"] + 1.0,
                "y": site_ecef["y"],
                "z": site_ecef["z"],
            }
        )

        result = convert_ecef_to_enu(ecef=sat_ecef, observer=observer)
        expected = CartesianCoordinate({"x": 0.0, "y": 0.0, "z": 1.0})

        self.assertCoordinatesAlmostEqual(result, expected)

    def test_matches_chained_rotations(self) -> None:
        """
        The result should match rotating the observer-relative offset by -(90° + λ)
        about z, then by -(90° - φ) about x.
        """
        ecef = CartesianCoordinate(x=-1033479.383, y=7901295.275, z=6380356.596)

        for latitude, longitude in (
            (0.0, 0.0),
            (19.8207, -155.468),
            (-33.8688, 151.2093),
            (51.4769, -0.0005),
            (-89.5, 45.0),
        ):
            with self.subTest(latitude=latitude, longitude=longitude):
                observer = GeographicCoordinate(
                    latitude=latitude,
                    longitude=longitude,
                    elevation=4205.0,
                )

                site = convert_lla_to_ecef(lla=observer)

                offset = CartesianCoordinate(
                    x=ecef["x"] - site["x"],
                    y=ecef["y"] - site["y"],
                    z=ecef["z"] - site["z"],
                )

                result = convert_ecef_to_enu(ecef=ecef, observer=observer)

                expected = rotate(
                    rotate(offset, -(90.0 + longitude), "z"),
                    -(90.0 - latitude),
                    "x",
                )

                self.assertAlmostEqual(result["x"], expected["x"], delta=1e-6)
                self.assertAlmostEqual(result["y"], expected["y"], delta=1e-6)
                self.assertAlmostEqual(result["z"], expected["z"], delta=1e-6)

    def test_preserves_distance_to_observer(self) -> None:
        """
        The ENU vector should have the same length as the ECEF offset from the observer.
        """
        ecef = CartesianCoordinate(x=-1033479.383, y=7901295.275, z=6380356.596)

        observer = GeographicCoordinate(
            latitude=19.8207,
            longitude=-155.468,
            elevation=4205.0,
        )

        site = convert_lla_to_ecef(lla=observer)

        result = convert_ecef_to_enu(ecef=ecef, observer=observer)

        self.assertAlmostEqual(
            sqrt(result["x"] ** 2 + result["y"] ** 2 + result["z"] ** 2),
            sqrt(
                (ecef["x"] - site["x"]) ** 2
                + (ecef["y"] - site["y"]) ** 2
                + (ecef["z"] - site["z"]) ** 2
            ),
            delta=1e-6,
        )

    def test_pure_north_at_north_pole_is_negative_x(self) -> None:
        """
        At the north pole with longitude 0°, North points along ECEF -x.
        """
        observer = GeographicCoordinate(latitude=90.0, longitude=0.0, elevation=0.0)

        site = convert_lla_to_ecef(lla=observer)

        sat_ecef = CartesianCoordinate(x=site["x"] - 1.0, y=site["y"], z=site["z"])

        result = convert_ecef_to_enu(ecef=sat_ecef, observer=observer)

        self.assertCoordinatesAlmostEqual(
            result, CartesianCoordinate(x=0.0, y=1.0, z=0.0)
        )

    def test_pure_east_at_longitude_90_is_negative_x(self) -> None:
        """
        At latitude 0°, longitude 90°, East points along ECEF -x.
        """
        observer = GeographicCoordinate(latitude=0.0, longitude=90.0, elevation=0.0)

        site = convert_lla_to_ecef(lla=observer)

        sat_ecef = CartesianCoordinate(x=site["x"] - 1.0, y=site["y"], z=site["z"])

        result = convert_ecef_to_enu(ecef=sat_ecef, observer=observer)

        self.assertCoordinatesAlmostEqual(
            result, CartesianCoordinate(x=1.0, y=0.0, z=0.0)
        )

    def test_returns_cartesian_coordinate(self) -> None:
        """
        The result should be a plain CartesianCoordinate dict.
        """
        observer = GeographicCoordinate(latitude=10.0, longitude=20.0, elevation=100.0)

        result = convert_ecef_to_enu(
            ecef=CartesianCoordinate(x=1.0, y=2.0, z=3.0),
            observer=observer,
        )

        self.assertIsInstance(result, dict)
        self.assertEqual(set(result.keys()), {"x", "y", "z"})


# **************************************************************************************


class TestConvertEnuToHorizontal(unittest.TestCase):
    def assertHorizontalCoordinatesAlmostEqual(
        self,
        result: HorizontalCoordinate,
        expected: HorizontalCoordinate,
        places: int = 6,
    ) -> None:
        """
        Assert that two HorizontalCoordinate objects have alt and az equal within tolerance.
        """
        self.assertAlmostEqual(result["alt"], expected["alt"], places=places)
        self.assertAlmostEqual(result["az"], expected["az"], places=places)

    def test_pure_north_vector_has_zero_azimuth_and_zero_elevation(self) -> None:
        """
        An ENU vector pointing straight north (east=0, north>0, up=0) should have
        azimuth 0° and elevation 0°.
        """
        enu = CartesianCoordinate({"x": 0.0, "y": 10.0, "z": 0.0})
        expected = HorizontalCoordinate({"az": 0.0, "alt": 0.0})
        result = convert_enu_to_horizontal(enu)
        self.assertHorizontalCoordinatesAlmostEqual(result, expected)

    def test_pure_east_vector_has_ninety_degree_azimuth_and_zero_elevation(
        self,
    ) -> None:
        """
        An ENU vector pointing straight east (east>0, north=0, up=0) should have
        azimuth 90° and elevation 0°.
        """
        enu = CartesianCoordinate({"x": 10.0, "y": 0.0, "z": 0.0})
        expected = HorizontalCoordinate({"az": 90.0, "alt": 0.0})
        result = convert_enu_to_horizontal(enu)
        self.assertHorizontalCoordinatesAlmostEqual(result, expected)

    def test_pure_south_vector_has_180_degree_azimuth_and_zero_elevation(self) -> None:
        """
        An ENU vector pointing straight south (east=0, north<0, up=0) should have
        azimuth 180° and elevation 0°.
        """
        enu = CartesianCoordinate({"x": 0.0, "y": -5.0, "z": 0.0})
        expected = HorizontalCoordinate({"az": 180.0, "alt": 0.0})
        result = convert_enu_to_horizontal(enu)
        self.assertHorizontalCoordinatesAlmostEqual(result, expected)

    def test_pure_west_vector_has_270_degree_azimuth_and_zero_elevation(self) -> None:
        """
        An ENU vector pointing straight west (east<0, north=0, up=0) should have
        azimuth 270° and elevation 0°.
        """
        enu = CartesianCoordinate({"x": -8.0, "y": 0.0, "z": 0.0})
        expected = HorizontalCoordinate({"az": 270.0, "alt": 0.0})
        result = convert_enu_to_horizontal(enu)
        self.assertHorizontalCoordinatesAlmostEqual(result, expected)

    def test_diagonal_vector_with_upward_component(self) -> None:
        """
        An ENU vector with equal east and north and positive up should have
        azimuth 45° and elevation tan⁻¹(up/horizontal_distance).
        """
        east = 1.0
        north = 1.0
        up = 1.0
        enu = CartesianCoordinate(
            {
                "x": 1.0,
                "y": 1.0,
                "z": 1.0,
            }
        )
        expected = HorizontalCoordinate(
            {
                "az": 45.0,
                "alt": degrees(atan2(up, sqrt(east**2 + north**2))),
            }
        )
        result = convert_enu_to_horizontal(enu)
        self.assertHorizontalCoordinatesAlmostEqual(result, expected)

    def test_northwest_quadrant_vector_wraps_azimuth_to_315(self) -> None:
        """
        An ENU vector in the northwest quadrant (east<0, north>0) should wrap
        azimuth to 360-45=315°.
        """
        enu = CartesianCoordinate({"x": -1.0, "y": 1.0, "z": 0.0})
        expected = HorizontalCoordinate({"az": 315.0, "alt": 0.0})
        result = convert_enu_to_horizontal(enu)
        self.assertHorizontalCoordinatesAlmostEqual(result, expected)


# **************************************************************************************


class TestConvertECEFToLLA(unittest.TestCase):
    def assertGeographicAlmostEqual(
        self,
        coord1: GeographicCoordinate,
        coord2: GeographicCoordinate,
        places: int = 6,
    ) -> None:
        self.assertAlmostEqual(coord1["latitude"], coord2["latitude"], places=places)
        self.assertAlmostEqual(coord1["longitude"], coord2["longitude"], places=places)
        self.assertAlmostEqual(coord1["elevation"], coord2["elevation"], places=places)

    def test_equator_prime_meridian(self) -> None:
        """
        At ECEF (R, 0, 0), the result should be latitude=0°, longitude=0°, elevation=0.
        """
        ecef = CartesianCoordinate(
            {
                "x": EARTH_EQUATORIAL_RADIUS,
                "y": 0.0,
                "z": 0.0,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )

        self.assertGeographicAlmostEqual(result, expected)

    def test_equator_ninety_east(self) -> None:
        """
        At ECEF (0, R, 0), the result should be latitude=0°, longitude=90°, elevation=0.
        """
        ecef = CartesianCoordinate(
            {
                "x": 0.0,
                "y": EARTH_EQUATORIAL_RADIUS,
                "z": 0.0,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 90.0,
                "elevation": 0.0,
            }
        )

        self.assertGeographicAlmostEqual(result, expected)

    def test_equator_ninety_west(self) -> None:
        """
        At ECEF (0, -R, 0), the result should be latitude=0°, longitude=-90°, elevation=0.
        """
        ecef = CartesianCoordinate(
            {
                "x": 0.0,
                "y": -EARTH_EQUATORIAL_RADIUS,
                "z": 0.0,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": -90.0,
                "elevation": 0.0,
            }
        )

        self.assertGeographicAlmostEqual(result, expected)

    def test_equator_antimeridian(self) -> None:
        """
        At ECEF (-R, 0, 0), the result should be latitude=0°, longitude=180°, elevation=0.
        """
        ecef = CartesianCoordinate(
            {
                "x": -EARTH_EQUATORIAL_RADIUS,
                "y": 0.0,
                "z": 0.0,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 180.0,
                "elevation": 0.0,
            }
        )

        self.assertGeographicAlmostEqual(result, expected)

    def test_north_pole(self) -> None:
        """
        At the North Pole, latitude=90°, longitude=0° (by convention), elevation=0.
        """
        a = EARTH_EQUATORIAL_RADIUS
        f = EARTH_FLATTENING_FACTOR
        e2 = f * (2 - f)
        b = a * sqrt(1 - e2)

        ecef = CartesianCoordinate(
            {
                "x": 0.0,
                "y": 0.0,
                "z": b,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": 90.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )

        self.assertGeographicAlmostEqual(result, expected)

    def test_south_pole(self) -> None:
        """
        At the South Pole, latitude=-90°, longitude=0° (by convention), elevation=0.
        """
        a = EARTH_EQUATORIAL_RADIUS
        f = EARTH_FLATTENING_FACTOR
        e2 = f * (2 - f)
        b = a * sqrt(1 - e2)

        ecef = CartesianCoordinate(
            {
                "x": 0.0,
                "y": 0.0,
                "z": -b,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": -90.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )

        self.assertGeographicAlmostEqual(result, expected)

    def test_with_elevation(self) -> None:
        """
        At latitude=0°, longitude=0° with height=1000m, ECEF x = R + h.
        """
        h = 1000.0

        ecef = CartesianCoordinate(
            {
                "x": EARTH_EQUATORIAL_RADIUS + h,
                "y": 0.0,
                "z": 0.0,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": h,
            }
        )

        self.assertGeographicAlmostEqual(result, expected)

    def test_roundtrip_equator(self) -> None:
        """
        Round-trip: LLA → ECEF → LLA should return the original coordinates.
        """
        original = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 45.0,
                "elevation": 500.0,
            }
        )

        ecef = convert_lla_to_ecef(original)
        result = convert_ecef_to_lla(ecef)

        self.assertGeographicAlmostEqual(result, original)

    def test_roundtrip_mid_latitude(self) -> None:
        """
        Round-trip: LLA → ECEF → LLA for a mid-latitude location.
        """
        original = GeographicCoordinate(
            {
                "latitude": 45.0,
                "longitude": 45.0,
                "elevation": 1000.0,
            }
        )

        ecef = convert_lla_to_ecef(original)
        result = convert_ecef_to_lla(ecef)

        self.assertGeographicAlmostEqual(result, original)

    def test_roundtrip_southern_hemisphere(self) -> None:
        """
        Round-trip: LLA → ECEF → LLA for a southern hemisphere location.
        """
        original = GeographicCoordinate(
            {
                "latitude": -33.8688,
                "longitude": 151.2093,
                "elevation": 58.0,
            }
        )

        ecef = convert_lla_to_ecef(original)
        result = convert_ecef_to_lla(ecef)

        self.assertGeographicAlmostEqual(result, original, places=4)

    def test_roundtrip_negative_longitude(self) -> None:
        """
        Round-trip: LLA → ECEF → LLA for a negative longitude (western hemisphere).
        """
        original = GeographicCoordinate(
            {
                "latitude": 40.7128,
                "longitude": -74.0060,
                "elevation": 10.0,
            }
        )

        ecef = convert_lla_to_ecef(original)
        result = convert_ecef_to_lla(ecef)

        self.assertGeographicAlmostEqual(result, original, places=4)

    def test_roundtrip_high_altitude(self) -> None:
        """
        Round-trip: LLA → ECEF → LLA for a high altitude (e.g., aircraft or satellite).
        """
        original = GeographicCoordinate(
            {
                "latitude": 51.4700,
                "longitude": -0.4543,
                "elevation": 10_000.0,
            }
        )

        ecef = convert_lla_to_ecef(original)
        result = convert_ecef_to_lla(ecef)

        self.assertGeographicAlmostEqual(result, original, places=4)

    def test_roundtrip_near_pole(self) -> None:
        """
        Round-trip: LLA → ECEF → LLA for a location near the North Pole.
        """
        original = GeographicCoordinate(
            {
                "latitude": 89.0,
                "longitude": 45.0,
                "elevation": 0.0,
            }
        )

        ecef = convert_lla_to_ecef(original)
        result = convert_ecef_to_lla(ecef)

        self.assertGeographicAlmostEqual(result, original, places=4)

    def test_geostationary_orbit_altitude(self) -> None:
        """
        Round-trip: LLA → ECEF → LLA for geostationary orbit altitude (~35,786 km).
        """
        original = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 35_786_000.0,
            }
        )

        ecef = convert_lla_to_ecef(original)
        result = convert_ecef_to_lla(ecef)

        self.assertGeographicAlmostEqual(result, original, places=2)

    def assertGeographicWithinSubMillimetre(
        self,
        coord1: GeographicCoordinate,
        coord2: GeographicCoordinate,
    ) -> None:
        # 1e-9 degrees of latitude is ~0.11 mm along the meridian:
        self.assertAlmostEqual(coord1["latitude"], coord2["latitude"], delta=1e-9)
        self.assertAlmostEqual(coord1["longitude"], coord2["longitude"], delta=1e-9)
        self.assertAlmostEqual(coord1["elevation"], coord2["elevation"], delta=1e-4)

    def test_equator_matches_erfa_gc2gd(self) -> None:
        """
        ECEF → LLA on the equator with height, against ERFA's gc2gd(1, xyz) for the
        WGS-84 ellipsoid (pyerfa 2.0.1.5).
        """
        ecef = CartesianCoordinate(
            {
                "x": 1272164.1977329878,
                "y": -6252886.801164353,
                "z": 0.0,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": -78.5,
                "elevation": 2849.999999998935,
            }
        )

        self.assertGeographicWithinSubMillimetre(result, expected)

    def test_mid_latitude_with_height_matches_erfa_gc2gd(self) -> None:
        """
        ECEF → LLA at a mid-latitude with height, against ERFA's gc2gd(1, xyz) for the
        WGS-84 ellipsoid (pyerfa 2.0.1.5).
        """
        ecef = CartesianCoordinate(
            {
                "x": 3194919.1450605746,
                "y": 3194919.145060574,
                "z": 4488055.515647106,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": 44.99999999999999,
                "longitude": 45.0,
                "elevation": 1000.0000000000925,
            }
        )

        self.assertGeographicWithinSubMillimetre(result, expected)

    def test_near_pole_matches_erfa_gc2gd(self) -> None:
        """
        ECEF → LLA near the North Pole with height, against ERFA's gc2gd(1, xyz) for the
        WGS-84 ellipsoid (pyerfa 2.0.1.5).
        """
        ecef = CartesianCoordinate(
            {
                "x": 48368.064299624,
                "y": 27925.314943569036,
                "z": 6357008.618384691,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": 89.5,
                "longitude": 29.999999999999993,
                "elevation": 499.99999999992247,
            }
        )

        self.assertGeographicWithinSubMillimetre(result, expected)

    def test_southern_hemisphere_matches_erfa_gc2gd(self) -> None:
        """
        ECEF → LLA in the southern hemisphere with height, against ERFA's gc2gd(1, xyz)
        for the WGS-84 ellipsoid (pyerfa 2.0.1.5).
        """
        ecef = CartesianCoordinate(
            {
                "x": 1946449.0419438367,
                "y": -5467592.60045204,
                "z": -2642720.1365294475,
            }
        )

        result = convert_ecef_to_lla(ecef)

        expected = GeographicCoordinate(
            {
                "latitude": -24.627500000000005,
                "longitude": -70.4044,
                "elevation": 2634.9999999988618,
            }
        )

        self.assertGeographicWithinSubMillimetre(result, expected)


# **************************************************************************************


class TestConvertLLAToECEF(unittest.TestCase):
    def assertCoordinatesAlmostEqual(
        self,
        coord1: CartesianCoordinate,
        coord2: CartesianCoordinate,
        places: int = 6,
    ) -> None:
        self.assertAlmostEqual(coord1["x"], coord2["x"], places=places)
        self.assertAlmostEqual(coord1["y"], coord2["y"], places=places)
        self.assertAlmostEqual(coord1["z"], coord2["z"], places=places)

    def test_equator_prime_meridian(self) -> None:
        """
        At latitude=0°, longitude=0°, height=0, x should equal Earth's equatorial
        radius, y and z should be 0.
        """
        lla = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )
        result = convert_lla_to_ecef(lla)

        expected = CartesianCoordinate(
            {
                "x": EARTH_EQUATORIAL_RADIUS,
                "y": 0.0,
                "z": 0.0,
            }
        )
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_equator_ninety_east(self) -> None:
        """
        At latitude=0°, longitude=90°, height=0, y should equal Earth's equatorial
        radius, x and z should be 0.
        """
        lla = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": 90.0,
                "elevation": 0.0,
            }
        )
        result = convert_lla_to_ecef(lla)

        expected = CartesianCoordinate(
            {
                "x": 0.0,
                "y": EARTH_EQUATORIAL_RADIUS,
                "z": 0.0,
            }
        )
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_north_pole(self) -> None:
        """
        At latitude=90°, longitude arbitrary, height=0; x and y remain zero, z = a * √(1-e²) for the pole.
        """
        a = EARTH_EQUATORIAL_RADIUS
        f = EARTH_FLATTENING_FACTOR
        e2 = f * (2 - f)
        expected_z = a * sqrt(1 - e2)

        lla = GeographicCoordinate(
            {
                "latitude": 90.0,
                "longitude": 0.0,
                "elevation": 0.0,
            }
        )
        result = convert_lla_to_ecef(lla)

        expected = CartesianCoordinate(
            {
                "x": 0.0,
                "y": 0.0,
                "z": expected_z,
            }
        )
        self.assertCoordinatesAlmostEqual(result, expected)

    def test_with_height(self) -> None:
        """
        For a point at latitude=45°, longitude=45° with height above the ellipsoid,
        changes in each ECEF component match h times the local unit vectors.
        """
        h = 1000.0
        phi = radians(45.0)
        lam = radians(45.0)

        base = GeographicCoordinate(
            {
                "latitude": 45.0,
                "longitude": 45.0,
                "elevation": 0.0,
            }
        )
        elevated = GeographicCoordinate(
            {
                "latitude": 45.0,
                "longitude": 45.0,
                "elevation": h,
            }
        )

        result0 = convert_lla_to_ecef(base)
        resulth = convert_lla_to_ecef(elevated)

        dx = resulth["x"] - result0["x"]
        dy = resulth["y"] - result0["y"]
        dz = resulth["z"] - result0["z"]

        self.assertAlmostEqual(dx, h * cos(phi) * cos(lam), places=6)
        self.assertAlmostEqual(dy, h * cos(phi) * sin(lam), places=6)
        self.assertAlmostEqual(dz, h * sin(phi), places=6)

    def assertCoordinatesWithinSubMillimetre(
        self,
        coord1: CartesianCoordinate,
        coord2: CartesianCoordinate,
    ) -> None:
        self.assertAlmostEqual(coord1["x"], coord2["x"], delta=1e-4)
        self.assertAlmostEqual(coord1["y"], coord2["y"], delta=1e-4)
        self.assertAlmostEqual(coord1["z"], coord2["z"], delta=1e-4)

    def test_equator_matches_erfa_gd2gc(self) -> None:
        """
        LLA → ECEF on the equator with height, against ERFA's gd2gc(1, elong, phi,
        height) for the WGS-84 ellipsoid (pyerfa 2.0.1.5).
        """
        lla = GeographicCoordinate(
            {
                "latitude": 0.0,
                "longitude": -78.5,
                "elevation": 2850.0,
            }
        )

        result = convert_lla_to_ecef(lla)

        expected = CartesianCoordinate(
            {
                "x": 1272164.1977329878,
                "y": -6252886.801164353,
                "z": 0.0,
            }
        )

        self.assertCoordinatesWithinSubMillimetre(result, expected)

    def test_mid_latitude_with_height_matches_erfa_gd2gc(self) -> None:
        """
        LLA → ECEF at a mid-latitude with height, against ERFA's gd2gc(1, elong, phi,
        height) for the WGS-84 ellipsoid (pyerfa 2.0.1.5).
        """
        lla = GeographicCoordinate(
            {
                "latitude": 45.0,
                "longitude": 45.0,
                "elevation": 1000.0,
            }
        )

        result = convert_lla_to_ecef(lla)

        expected = CartesianCoordinate(
            {
                "x": 3194919.1450605746,
                "y": 3194919.145060574,
                "z": 4488055.515647106,
            }
        )

        self.assertCoordinatesWithinSubMillimetre(result, expected)

    def test_near_pole_matches_erfa_gd2gc(self) -> None:
        """
        LLA → ECEF near the North Pole with height, against ERFA's gd2gc(1, elong, phi,
        height) for the WGS-84 ellipsoid (pyerfa 2.0.1.5).
        """
        lla = GeographicCoordinate(
            {
                "latitude": 89.5,
                "longitude": 30.0,
                "elevation": 500.0,
            }
        )

        result = convert_lla_to_ecef(lla)

        expected = CartesianCoordinate(
            {
                "x": 48368.064299624,
                "y": 27925.314943569036,
                "z": 6357008.618384691,
            }
        )

        self.assertCoordinatesWithinSubMillimetre(result, expected)

    def test_southern_hemisphere_matches_erfa_gd2gc(self) -> None:
        """
        LLA → ECEF in the southern hemisphere with height, against ERFA's gd2gc(1,
        elong, phi, height) for the WGS-84 ellipsoid (pyerfa 2.0.1.5).
        """
        lla = GeographicCoordinate(
            {
                "latitude": -24.6275,
                "longitude": -70.4044,
                "elevation": 2635.0,
            }
        )

        result = convert_lla_to_ecef(lla)

        expected = CartesianCoordinate(
            {
                "x": 1946449.0419438367,
                "y": -5467592.60045204,
                "z": -2642720.1365294475,
            }
        )

        self.assertCoordinatesWithinSubMillimetre(result, expected)


# **************************************************************************************

if __name__ == "__main__":
    unittest.main()

# **************************************************************************************
