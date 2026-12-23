import argparse
import json
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def create_phase_oracle(n_qubits: int, target_state: str) -> QuantumCircuit:
    if len(target_state) != n_qubits or set(target_state) - {"0", "1"}:
        raise ValueError("target_state must be a binary string matching n_qubits")

    qc = QuantumCircuit(n_qubits, name="S_omega")
    # Qiskit's little-endian string order differs from the display order.
    reversed_target = target_state[::-1]
    for qubit, bit in enumerate(reversed_target):
        if bit == "0":
            qc.x(qubit)

    if n_qubits > 1:
        qc.h(n_qubits - 1)
        qc.mcx(list(range(n_qubits - 1)), n_qubits - 1)
        qc.h(n_qubits - 1)
    else:
        qc.z(0)

    for qubit, bit in enumerate(reversed_target):
        if bit == "0":
            qc.x(qubit)
    return qc


def create_diffuser(n_qubits: int) -> QuantumCircuit:
    qc = QuantumCircuit(n_qubits, name="Diffuser")
    qc.h(range(n_qubits))
    qc.x(range(n_qubits))

    if n_qubits > 1:
        qc.h(n_qubits - 1)
        qc.mcx(list(range(n_qubits - 1)), n_qubits - 1)
        qc.h(n_qubits - 1)
    else:
        qc.z(0)

    qc.x(range(n_qubits))
    qc.h(range(n_qubits))
    return qc


def calculate_optimal_iterations(n_qubits: int) -> int:
    return int(np.round((np.pi / 4) * np.sqrt(2**n_qubits)))


def build_grover_circuit(n_qubits: int, target_state: str) -> tuple[QuantumCircuit, int]:
    iterations = calculate_optimal_iterations(n_qubits)
    qc = QuantumCircuit(n_qubits, n_qubits)
    qc.h(range(n_qubits))
    oracle = create_phase_oracle(n_qubits, target_state)
    diffuser = create_diffuser(n_qubits)

    for _ in range(iterations):
        qc.compose(oracle, inplace=True)
        qc.compose(diffuser, inplace=True)

    qc.measure(range(n_qubits), range(n_qubits))
    return qc, iterations


def benchmark_success(n_values, shots: int = 10000) -> list[dict]:
    simulator = AerSimulator()
    rows = []
    for n_qubits in n_values:
        target = "1" * n_qubits
        qc, iterations = build_grover_circuit(n_qubits, target)
        transpiled = transpile(qc, simulator)
        counts = simulator.run(transpiled, shots=shots).result().get_counts()
        success_count = counts.get(target, 0)
        rows.append({
            "n": n_qubits,
            "search_space": 2**n_qubits,
            "iterations": iterations,
            "target": target,
            "success_probability": success_count / shots,
            "shots": shots,
        })
    return rows


def benchmark_resources(n_values) -> list[dict]:
    rows = []
    basis_gates = ["u", "cx"]
    for n_qubits in n_values:
        target = "1" * n_qubits
        qc, iterations = build_grover_circuit(n_qubits, target)
        transpiled = transpile(qc, basis_gates=basis_gates, optimization_level=3)
        count_ops = transpiled.count_ops()
        rows.append({
            "n": n_qubits,
            "search_space": 2**n_qubits,
            "iterations": iterations,
            "depth": transpiled.depth(),
            "gate_count": sum(count_ops.values()),
            "gate_operations": dict(sorted(count_ops.items())),
        })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark Grover search in Qiskit")
    parser.add_argument("--qubits", nargs="+", type=int, default=[4, 6, 8, 10])
    parser.add_argument("--shots", type=int, default=10000)
    parser.add_argument("--output", type=Path, default=Path("benchmark_results.json"))
    args = parser.parse_args()

    success = benchmark_success(args.qubits, args.shots)
    resources = benchmark_resources(args.qubits)

    print("n | N    | Iterations | Target | Success Probability")
    print("-" * 62)
    for row in success:
        print(
            f"{row['n']:<2} | {row['search_space']:<4} | "
            f"{row['iterations']:<10} | {row['target']:<6} | "
            f"{row['success_probability']:.4%}"
        )

    print("\nn | Iterations | Circuit depth | Transpiled gate count")
    print("-" * 58)
    for row in resources:
        print(
            f"{row['n']:<2} | {row['iterations']:<10} | "
            f"{row['depth']:<13} | {row['gate_count']}"
        )

    args.output.write_text(json.dumps({
        "success": success,
        "resources": resources,
    }, indent=2), encoding="utf-8")
    print(f"\nResults written to {args.output}")


if __name__ == "__main__":
    main()
