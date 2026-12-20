"""Mesh analysis of a two-mesh AC circuit at 50 Hz, cross-checked with nodal analysis."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from acsolver import *

f = 50
z1 = series(impedance_R(10), impedance_L(0.05, f))   # mesh 1 outer branch
z2 = impedance_C(200e-6, f)                           # shared branch
z3 = series(impedance_R(20), impedance_L(0.02, f))   # mesh 2 outer branch
vs = polar(100, 0)

m = MeshCircuit(2)
m.add_vsource(1, vs).add_impedance(1, z1)
m.add_impedance(1, z2, b=2)
m.add_impedance(2, z3)
i1, i2 = m.solve()
print("I1 =", fmt_polar(i1), "A")
print("I2 =", fmt_polar(i2), "A")
i_shared = MeshCircuit.branch_current([i1, i2], 1, 2)
print("Shared branch current =", fmt_polar(i_shared), "A")
print("Source complex power  =", fmt_polar(complex_power(vs, i1)), "VA")

# Cross-check with nodal analysis (node 1 = top of the shared branch)
c = Circuit()
c.add_vsource(3, 0, vs).add_impedance(3, 1, z1)
c.add_impedance(1, 0, z2)
c.add_impedance(1, 0, z3)
v1 = c.voltage(1)
print("Nodal check: V(shared) =", fmt_polar(v1), "V  vs  mesh:", fmt_polar(i_shared * z2), "V")
