"""Modified nodal analysis (MNA) for single-frequency AC circuits."""
from __future__ import annotations
import numpy as np


class Circuit:
    """Node 0 is ground. Nodes are non-negative integers.

    Conventions:
      * add_impedance(a, b, Z): impedance between nodes a and b.
      * add_vsource(plus, minus, V): ideal voltage source, V(plus) - V(minus) = V.
      * add_isource(src, dst, I): current I flows through the source from src to dst
        (it leaves node `src` and enters node `dst`... i.e. pushes I into `dst`).
    """

    def __init__(self):
        self.imps: list[tuple[int, int, complex]] = []
        self.vsrc: list[tuple[int, int, complex]] = []
        self.isrc: list[tuple[int, int, complex]] = []

    def add_impedance(self, a: int, b: int, z: complex):
        self.imps.append((a, b, complex(z)))
        return self

    def add_vsource(self, plus: int, minus: int, v: complex):
        self.vsrc.append((plus, minus, complex(v)))
        return self

    def add_isource(self, src: int, dst: int, i: complex):
        self.isrc.append((src, dst, complex(i)))
        return self

    def _nodes(self) -> int:
        all_nodes = [n for a, b, _ in self.imps + self.vsrc + self.isrc for n in (a, b)]
        return max(all_nodes, default=0)

    def solve(self):
        """Return (node_voltages dict incl. ground=0, vsource_currents list)."""
        n, m = self._nodes(), len(self.vsrc)
        size = n + m
        A = np.zeros((size, size), dtype=complex)
        rhs = np.zeros(size, dtype=complex)

        for a, b, z in self.imps:
            y = 1 / z
            for p, q, s in ((a, a, 1), (b, b, 1), (a, b, -1), (b, a, -1)):
                if p and q:
                    A[p - 1, q - 1] += s * y

        for k, (plus, minus, v) in enumerate(self.vsrc):
            row = n + k
            if plus:
                A[plus - 1, row] += 1
                A[row, plus - 1] += 1
            if minus:
                A[minus - 1, row] -= 1
                A[row, minus - 1] -= 1
            rhs[row] = v

        for src, dst, i in self.isrc:
            if dst:
                rhs[dst - 1] += i
            if src:
                rhs[src - 1] -= i

        x = np.linalg.solve(A, rhs)
        volts = {0: 0j, **{i + 1: x[i] for i in range(n)}}
        return volts, list(x[n:])

    def voltage(self, a: int, b: int = 0) -> complex:
        v, _ = self.solve()
        return v[a] - v[b]

    def thevenin(self, a: int, b: int = 0) -> tuple[complex, complex]:
        """Return (Vth, Zth) seen looking into terminals a-b."""
        vth = self.voltage(a, b)
        dead = Circuit()
        dead.imps = list(self.imps)
        dead.vsrc = [(p, m, 0j) for p, m, _ in self.vsrc]  # sources -> short
        dead.isrc = []                                      # sources -> open
        dead.add_isource(b, a, 1 + 0j)                      # 1 A test current into a
        zth = dead.voltage(a, b)
        return vth, zth

    def norton(self, a: int, b: int = 0) -> tuple[complex, complex]:
        """Return (In, Zn) with In = Vth/Zth."""
        vth, zth = self.thevenin(a, b)
        return vth / zth, zth
