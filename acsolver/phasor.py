"""Phasor and impedance utilities (angles in degrees, magnitudes in rms unless stated)."""
import cmath
import math


def polar(magnitude: float, angle_deg: float = 0.0) -> complex:
    """Build a complex phasor from magnitude and angle in degrees."""
    return cmath.rect(magnitude, math.radians(angle_deg))


def rect(z: complex) -> tuple[float, float]:
    """Return (real, imag)."""
    return z.real, z.imag


def fmt_polar(z: complex, digits: int = 3) -> str:
    """Format a complex number as 'magnitude ∠ angle°'."""
    mag, ang = abs(z), math.degrees(cmath.phase(z))
    return f"{mag:.{digits}f} ∠ {ang:.{digits}f}°"


def impedance_R(r: float) -> complex:
    return complex(r, 0.0)


def impedance_L(l: float, f: float) -> complex:
    """Inductor: Z = jωL."""
    return complex(0.0, 2 * math.pi * f * l)


def impedance_C(c: float, f: float) -> complex:
    """Capacitor: Z = 1 / (jωC)."""
    return 1 / complex(0.0, 2 * math.pi * f * c)


def series(*zs: complex) -> complex:
    return sum(zs, 0j)


def parallel(*zs: complex) -> complex:
    return 1 / sum((1 / z for z in zs), 0j)


def complex_power(v_rms: complex, i_rms: complex) -> complex:
    """S = V I* (rms phasors). Real part = P (W), imag part = Q (VAR)."""
    return v_rms * i_rms.conjugate()


def power_factor(s: complex) -> tuple[float, str]:
    """Return (pf, 'lagging'|'leading'|'unity') from complex power S."""
    pf = s.real / abs(s) if abs(s) else 1.0
    if math.isclose(s.imag, 0.0, abs_tol=1e-12):
        return pf, "unity"
    return pf, "lagging" if s.imag > 0 else "leading"


def resonant_frequency(l: float, c: float) -> float:
    """f0 = 1 / (2π√(LC)) in Hz."""
    return 1 / (2 * math.pi * math.sqrt(l * c))


def quality_factor_series(r: float, l: float, c: float) -> float:
    """Q of a series RLC: (1/R)√(L/C)."""
    return math.sqrt(l / c) / r
