"""Thevenin/Norton and power analysis of a small AC circuit at 50 Hz."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from acsolver import *

f = 50
c = Circuit()
c.add_vsource(1, 0, polar(120, 0))          # 120∠0° V source
c.add_impedance(1, 2, impedance_R(10))      # R1
c.add_impedance(2, 0, impedance_L(0.05, f)) # L to ground
c.add_impedance(2, 3, impedance_C(100e-6, f))  # series C to load node

vth, zth = c.thevenin(3, 0)
i_n, _ = c.norton(3, 0)
print("Vth =", fmt_polar(vth), "V")
print("Zth =", fmt_polar(zth), "Ω")
print("IN  =", fmt_polar(i_n), "A")

# Maximum power transfer: load = conjugate of Zth
z_load = zth.conjugate()
i_load = vth / (zth + z_load)
s = complex_power(i_load * z_load, i_load)
print("Load for max power:", fmt_polar(z_load), "Ω ->", f"P = {s.real:.3f} W")
