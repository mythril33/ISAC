"""Physical constants in SI units.

Where a convention is needed the WGS84 value is used. The Earth rotation rate is the WGS84
value 7.292115e-5 rad/s: the audit numbers of the earlier simulation reproduce only with it
(see results/n0_reproduction.md).
"""

C = 299_792_458.0
"""Speed of light [m/s]."""

MU_EARTH = 3.986004418e14
"""Earth's gravitational parameter (WGS84) [m^3/s^2]."""

R_EARTH = 6_378_137.0
"""WGS84 semi-major axis; also the reference radius for orbit altitude [m]."""

F_EARTH = 1.0 / 298.257223563
"""WGS84 flattening."""

E2_EARTH = F_EARTH * (2.0 - F_EARTH)
"""WGS84 first eccentricity squared."""

OMEGA_EARTH = 7.292115e-5
"""Earth rotation rate (WGS84) [rad/s]."""
