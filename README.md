# ac-circuit-toolkit

A small, dependency-light Python toolkit for **phasor-based AC circuit analysis**, built while studying
electrical circuits in Industrial Automation and Robotics Engineering Education.

## Features

- Phasor helpers: polar/rectangular conversion, formatted `magnitude ∠ angle°` output
- Impedance of R, L, C at a given frequency; series and parallel combinations
- Single-frequency **modified nodal analysis (MNA)** with voltage and current sources
- **Mesh analysis** (clockwise loop currents, voltage sources, current sources and supermeshes)
- **Thevenin** and **Norton** equivalents between any two nodes
- Complex power (`S = V·I*`), real/reactive power, power factor (lagging/leading)
- Series RLC resonance frequency and quality factor

## Install

```bash
git clone https://github.com/felizious/ac-circuit-toolkit.git
cd ac-circuit-toolkit
pip install -r requirements.txt
```

## Quick start

```python
from acsolver import *

# 10 V source, R1 = 10 Ω, R2 = 10 Ω (voltage divider)
c = Circuit()
c.add_vsource(1, 0, polar(10, 0))
c.add_impedance(1, 2, impedance_R(10))
c.add_impedance(2, 0, impedance_R(10))

vth, zth = c.thevenin(2, 0)
print(fmt_polar(vth), fmt_polar(zth))   # 5.000 ∠ 0.000°  5.000 ∠ 0.000°
```

More runnable examples are in [`examples/`](examples/):

```bash
python examples/thevenin_demo.py
python examples/rlc_resonance.py
python examples/mesh_demo.py
```

## Conventions

- Node `0` is ground; angles are in degrees.
- `add_vsource(plus, minus, V)` enforces `V(plus) - V(minus) = V`.
- `add_isource(src, dst, I)` pushes current `I` from `src` through the source into `dst`.
- Use rms phasors if you want `complex_power` to return average power directly.

## Tests

```bash
pytest
```

## Mesh analysis

```python
from acsolver import *

# 10 V source with 2 Ω in mesh 1, 4 Ω shared branch, 6 Ω in mesh 2
m = MeshCircuit(2)
m.add_vsource(1, 10).add_impedance(1, 2)
m.add_impedance(1, 4, b=2)          # branch shared by meshes 1 and 2
m.add_impedance(2, 6)

i1, i2 = m.solve()                  # clockwise mesh currents
print(fmt_polar(i1), fmt_polar(i2))
print(fmt_polar(MeshCircuit.branch_current([i1, i2], 1, 2)))  # shared branch, direction of mesh 1
```

All mesh currents are clockwise. `add_vsource(a, v)` is a voltage *rise* in the direction of `I_a`, and
`add_isource(a, i, b=2)` on a shared branch creates a supermesh (`I_a - I_b = i`).

## Method (short)

Mesh analysis solves `Z·I = E`, where `Z[k][k]` is the total impedance of mesh `k`, `Z[j][k]` is minus the impedance shared by meshes `j` and `k`, and `E[k]` is the sum of source voltage rises around mesh `k`.

Nodal analysis (MNA) builds the matrix equation `[G B; C 0] [v; i] = [I; E]` from the admittances (`G`), voltage-source
incidence (`B`, `C`), current sources (`I`) and source voltages (`E`), then solves it with NumPy.
Thevenin impedance is found by turning off independent sources (voltage → short, current → open) and
injecting a 1 A test current; Norton current is `Vth / Zth`.

## License

MIT
