import math
import cmath
from acsolver import *


def close(a, b, tol=1e-9):
    return abs(a - b) < tol


def test_impedances():
    assert close(impedance_L(0.1, 50), 1j * 2 * math.pi * 50 * 0.1)
    assert close(impedance_C(1e-6, 1000), -1j / (2 * math.pi * 1000 * 1e-6))


def test_series_parallel():
    assert close(series(10, 20j), 10 + 20j)
    assert close(parallel(10, 10), 5)


def test_complex_power_and_pf():
    s = complex_power(polar(120, 30), polar(2, 0))
    assert close(s.real, 240 * math.cos(math.radians(30)))
    pf, kind = power_factor(s)
    assert kind == "lagging" and close(pf, math.cos(math.radians(30)))


def test_resonance():
    f0 = resonant_frequency(1e-3, 1e-6)
    assert close(f0, 1 / (2 * math.pi * math.sqrt(1e-9)), 1e-6)


def test_voltage_divider():
    c = Circuit().add_vsource(1, 0, 10).add_impedance(1, 2, 10).add_impedance(2, 0, 10)
    assert close(c.voltage(2), 5)


def test_thevenin_norton():
    c = Circuit().add_vsource(1, 0, 10).add_impedance(1, 2, 10).add_impedance(2, 0, 10)
    vth, zth = c.thevenin(2)
    assert close(vth, 5) and close(zth, 5)
    i_n, z_n = c.norton(2)
    assert close(i_n, 1) and close(z_n, 5)


def test_rl_series_current():
    c = Circuit().add_vsource(1, 0, polar(100, 0)).add_impedance(1, 2, 30).add_impedance(2, 0, 40j)
    v, cur = c.solve()
    i = (v[1] - v[2]) / 30
    assert close(abs(i), 2.0)  # |100 / (30+j40)| = 2
