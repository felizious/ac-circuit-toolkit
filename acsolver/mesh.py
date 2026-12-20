"""Mesh (loop-current) analysis for planar single-frequency AC circuits."""
from __future__ import annotations
import numpy as np


class MeshCircuit:
    """Meshes are numbered 1..n and every mesh current is assumed *clockwise*.

    A branch that belongs to one mesh is added with ``b=None``. A branch shared by two
    meshes ``a`` and ``b`` is traversed in opposite directions by the two clockwise currents,
    so its current (in the direction of mesh ``a``) is ``I_a - I_b``.

    Conventions (all "in the direction of mesh ``a``'s current"):
      * add_impedance(a, z, b=None): impedance in mesh ``a`` (shared with ``b`` if given).
      * add_vsource(a, v, b=None): source voltage *rise* in the direction of ``I_a``.
      * add_isource(a, i, b=None): source forces ``I_a - I_b = i`` (``I_a = i`` if b is None).
        A shared current source is handled as a *supermesh*.
    """

    def __init__(self, n_meshes: int):
        if n_meshes < 1:
            raise ValueError("need at least one mesh")
        self.n = n_meshes
        self.imps: list[tuple[int, int | None, complex]] = []
        self.vsrc: list[tuple[int, int | None, complex]] = []
        self.isrc: list[tuple[int, int | None, complex]] = []

    def _check(self, a: int, b: int | None):
        for m in (a, b):
            if m is not None and not 1 <= m <= self.n:
                raise ValueError(f"mesh {m} is out of range 1..{self.n}")
        if a == b:
            raise ValueError("a branch cannot be shared by a mesh with itself")

    def add_impedance(self, a: int, z: complex, b: int | None = None):
        self._check(a, b)
        self.imps.append((a, b, complex(z)))
        return self

    def add_vsource(self, a: int, v: complex, b: int | None = None):
        self._check(a, b)
        self.vsrc.append((a, b, complex(v)))
        return self

    def add_isource(self, a: int, i: complex, b: int | None = None):
        self._check(a, b)
        self.isrc.append((a, b, complex(i)))
        return self

    def impedance_matrix(self) -> tuple[np.ndarray, np.ndarray]:
        """Return (Z, E) so that Z @ I = E before any current-source constraints."""
        Z = np.zeros((self.n, self.n), dtype=complex)
        E = np.zeros(self.n, dtype=complex)
        for a, b, z in self.imps:
            Z[a - 1, a - 1] += z
            if b is not None:
                Z[b - 1, b - 1] += z
                Z[a - 1, b - 1] -= z
                Z[b - 1, a - 1] -= z
        for a, b, v in self.vsrc:
            E[a - 1] += v
            if b is not None:
                E[b - 1] -= v
        return Z, E

    def solve(self) -> list[complex]:
        """Return the clockwise mesh currents [I1, ..., In]."""
        Z, E = self.impedance_matrix()

        used: set[int] = set()
        for a, b, _ in self.isrc:
            for m in (a, b):
                if m is not None:
                    if m in used:
                        raise ValueError("each mesh may touch at most one current source")
                    used.add(m)

        for a, b, i in self.isrc:
            ra = a - 1
            if b is None:                       # current source on an outer branch
                Z[ra, :] = 0
                Z[ra, ra] = 1
                E[ra] = i
            else:                               # supermesh
                rb = b - 1
                Z[ra, :] = Z[ra, :] + Z[rb, :]  # KVL around the outer loop of both meshes
                E[ra] = E[ra] + E[rb]
                Z[rb, :] = 0                    # constraint: I_a - I_b = i
                Z[rb, ra] = 1
                Z[rb, rb] = -1
                E[rb] = i

        return list(np.linalg.solve(Z, E))

    @staticmethod
    def branch_current(currents: list[complex], a: int, b: int | None = None) -> complex:
        """Current through a branch in the direction of mesh ``a``."""
        ia = currents[a - 1]
        return ia if b is None else ia - currents[b - 1]
