# Grover Search Resource Complexity with Qiskit

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Reproducible implementation and benchmark of Grover's quantum search algorithm for 4, 6, 8, and 10 qubits. The project compares logical iteration counts with complete circuit transpilation costs and reports success probability, circuit depth, and physical gate count.

The original study is provided in [`FinalProjectQC.pdf`](FinalProjectQC.pdf), with the Colab notebook in [`grovers.ipynb`](grovers.ipynb).

## Project overview

Grover's algorithm provides \(O(\sqrt{N})\) query complexity for an unstructured search over \(N=2^n\) states. This implementation measures the practical overhead omitted by a logical gate analysis:

- scalable phase oracle for an arbitrary binary target,
- diffusion operator implemented as an inversion about the mean,
- optimal iteration count \(r \approx \operatorname{round}((\pi/4)\sqrt{N})\),
- `AerSimulator` success-probability testing,
- transpilation to the `{u, cx}` basis with optimization level 3,
- circuit-depth and gate-count benchmarking.

## Implementation

`grover_benchmark.py` contains:

| Function | Purpose |
|---|---|
| `create_phase_oracle` | Marks a target bitstring using X gates and a multi-controlled Z construction |
| `create_diffuser` | Implements inversion about the mean |
| `calculate_optimal_iterations` | Calculates the expected Grover iteration count |
| `build_grover_circuit` | Builds initialization, oracle/diffusion rounds, and measurement |
| `benchmark_success` | Runs simulation with configurable shot count |
| `benchmark_resources` | Transpiles circuits and measures depth and gate operations |

The oracle and diffuser use no ancillary qubits. A multi-controlled Z is synthesized from a multi-controlled X with surrounding H gates. State targeting is performed with X gates and uncomputed after the phase kickback.

## Stack

- Python 3.10+
- NumPy
- Qiskit 2.2+
- Qiskit Aer 0.17+
- Jupyter/Google Colab

## Testing

Create an isolated environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python grover_benchmark.py
```

Run a small smoke test without downloading or running the full 10-qubit benchmark:

```bash
python grover_benchmark.py --qubits 4 --shots 1000
```

The source can also be executed interactively through [`grovers.ipynb`](grovers.ipynb).

## Results

The PDF report's baseline measurements use 10,000 shots for success probability and optimization-level-3 transpilation to `{u, cx}`.

| Qubits (`n`) | Search space (`N`) | Optimal iterations | Success probability | Circuit depth | Transpiled gates |
|---:|---:|---:|---:|---:|---:|
| 4 | 16 | 3 | 96.03% | 158 | 182 |
| 6 | 64 | 6 | 99.71% | 1,517 | 2,053 |
| 8 | 256 | 13 | 98.59% | 6,504 | 10,285 |
| 10 | 1,024 | 25 | 99.91% | 25,752 | 35,520 |

The logical iteration count grows approximately as \(\sqrt{N}\), while transpiled resource costs grow much faster. The 10-qubit case reached a depth of 25,752 operations and 35,520 total gates after decomposition and optimization. This demonstrates the practical depth wall associated with multi-controlled gate synthesis in NISQ environments.

### Current dependency re-run

An executable re-run with the pinned dependency range (Qiskit 2.2.3 and Qiskit Aer 0.17.2) is recorded in [`benchmark_results.json`](benchmark_results.json). It produced 96.06%, 99.69%, 98.57%, and 99.98% success probabilities for n=4, 6, 8, and 10. The corresponding optimized depths were 158, 1,172, 3,993, and 10,501, with 185, 2,141, 9,414, and 30,518 gates. Transpiler implementations vary by Qiskit release, so resource counts should be compared under the same package versions and optimization settings.

## Repository contents

- `grover_benchmark.py` - reusable implementation and benchmark CLI
- `grovers.ipynb` - original notebook
- `FinalProjectQC.pdf` - project report
- `requirements.txt` - Python dependencies
- `LICENSE` - MIT license

## Author

**Showkath Ali Mohammed**  
Purdue University Northwest

## References

1. L. K. Grover, "A fast quantum mechanical algorithm for database search," STOC, 1996.
2. M. A. Nielsen and I. L. Chuang, *Quantum Computation and Quantum Information*, 2010.
3. A. Barenco et al., "Elementary gates for quantum computation," Physical Review A, 1995.
4. Qiskit Community, "Qiskit: An Open-source Framework for Quantum Computing."
