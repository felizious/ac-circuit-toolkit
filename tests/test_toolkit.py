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


# ---------- mesh analysis ----------
def _two_mesh(v1=10, v2=0, z1=5, z2=10, z3=15):
    m = MeshCircuit(2)
    m.add_vsource(1, v1).add_impedance(1, z1)
    m.add_impedance(1, z2, b=2)
    m.add_impedance(2, z3)
    if v2:
        m.add_vsource(2, v2)
    return m


def test_mesh_known_values():
    m = MeshCircuit(2)
    m.add_vsource(1, 10).add_impedance(1, 2).add_impedance(1, 4, b=2).add_impedance(2, 6)
    i1, i2 = m.solve()
    assert close(i1, 100 / 44) and close(i2, 40 / 44)


def test_mesh_matches_nodal_with_sources_in_both_meshes():
    z1, z2, z3 = 5 + 2j, 10 - 3j, 15 + 4j
    v1, v2 = polar(10, 20), polar(6, -40)
    i1, i2 = _two_mesh(v1, v2, z1, z2, z3).solve()

    c = Circuit()
    c.add_vsource(3, 0, v1).add_impedance(3, 1, z1)   # mesh 1 outer branch (current goes up)
    c.add_impedance(1, 0, z2)                          # shared branch
    c.add_vsource(0, 4, v2).add_impedance(4, 1, z3)    # mesh 2 outer branch (current goes down)
    volts, _ = c.solve()
    assert close(volts[1], (i1 - i2) * z2, 1e-9)


def test_mesh_current_source_outer_branch():
    m = MeshCircuit(2)
    m.add_isource(1, 2.0).add_impedance(1, 3).add_impedance(1, 4, b=2).add_impedance(2, 6)
    i1, i2 = m.solve()
    assert close(i1, 2.0) and close(i2, 2.0 * 4 / 10)


def test_mesh_supermesh_matches_nodal():
    z1, z3, v1, i_src = 5 + 1j, 8 - 2j, polar(12, 0), 1.5
    m = MeshCircuit(2)
    m.add_vsource(1, v1).add_impedance(1, z1)
    m.add_isource(1, i_src, b=2)      # current source in the shared branch -> supermesh
    m.add_impedance(2, z3)
    i1, i2 = m.solve()
    assert close(i1 - i2, i_src)

    c = Circuit()
    c.add_vsource(3, 0, v1).add_impedance(3, 1, z1)
    c.add_isource(1, 0, i_src)
    c.add_impedance(1, 0, z3)
    volts, _ = c.solve()
    assert close((volts[3] - volts[1]) / z1, i1) and close(volts[1] / z3, i2)


def test_mesh_input_validation():
    import pytest
    with pytest.raises(ValueError):
        MeshCircuit(2).add_impedance(3, 1)
    with pytest.raises(ValueError):
        MeshCircuit(2).add_impedance(1, 1, b=1)
    m = MeshCircuit(2).add_isource(1, 1).add_isource(1, 2, b=2)
    with pytest.raises(ValueError):
        m.solve()


def test_noncontiguous_node_labels():
    c = Circuit().add_vsource(10, 0, 10).add_impedance(10, 42, 10).add_impedance(42, 0, 10)
    assert close(c.voltage(42), 5)
