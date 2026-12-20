"""Series RLC resonance, Q factor and impedance sweep."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from acsolver import *

R, L, C = 10.0, 10e-3, 10e-6
f0 = resonant_frequency(L, C)
print(f"f0 = {f0:.2f} Hz, Q = {quality_factor_series(R, L, C):.2f}")
for f in (0.5 * f0, f0, 2 * f0):
    z = series(impedance_R(R), impedance_L(L, f), impedance_C(C, f))
    print(f"f = {f:8.2f} Hz  Z = {fmt_polar(z)} Ω")
