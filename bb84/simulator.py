from __future__ import annotations

import random
from typing import List, Sequence, Optional

from .types import Basis, Bit, BB84RunConfig


def _rng(seed: Optional[int], salt: int) -> random.Random:
    if seed is None:
        return random.Random()
    return random.Random((seed + salt) & 0xFFFFFFFFFFFF)


def simulate_classical_channel(
    cfg: BB84RunConfig,
    alice_bits: Sequence[Bit],
    alice_bases: Sequence[Basis],
    bob_bases: Sequence[Basis],
    eve_bits: Optional[Sequence[Bit]] = None,
    eve_bases: Optional[Sequence[Basis]] = None,
) -> List[Bit]:
    n = len(alice_bits)
    if not (len(alice_bases) == len(bob_bases) == n):
        raise ValueError("All input sequences must have matching length")
    r = _rng(cfg.random_seed, 97)

    results: List[Bit] = []
    for i in range(n):
        src_bit: Bit
        src_basis: Basis

        if eve_bits is not None and eve_bases is not None:
            src_bit = int(eve_bits[i])  # Eve's resent bit
            src_basis = eve_bases[i]
        else:
            src_bit = int(alice_bits[i])
            src_basis = alice_bases[i]

        if bob_bases[i] == src_basis:
            measured = src_bit
        else:
            measured = r.randint(0, 1)

        # Channel noise (bit flip with probability p)
        if r.random() < cfg.noise_probability:
            measured = 1 - measured

        results.append(int(measured))

    return results


def simulate_qiskit_channel(
    cfg: BB84RunConfig,
    alice_bits: Sequence[Bit],
    alice_bases: Sequence[Basis],
    bob_bases: Sequence[Basis],
) -> List[Bit]:
    try:
        from qiskit import QuantumCircuit
        from qiskit_aer import AerSimulator
    except Exception as exc:  # pragma: no cover - optional path
        raise RuntimeError(
            "Qiskit/Aer not available. Disable 'Use Qiskit' in UI or install qiskit and qiskit-aer."
        ) from exc

    n = len(alice_bits)
    if not (len(alice_bases) == len(bob_bases) == n):
        raise ValueError("All input sequences must have matching length")

    sim = AerSimulator()
    out: List[Bit] = []
    for bit, a_basis, b_basis in zip(alice_bits, alice_bases, bob_bases):
        qc = QuantumCircuit(1, 1)
        # Preparation
        if a_basis == "Z":
            if bit == 1:
                qc.x(0)
        else:  # X basis
            if bit == 1:
                qc.x(0)
            qc.h(0)

        # Measurement in chosen basis
        if b_basis == "X":
            qc.h(0)
        qc.measure(0, 0)

        res = sim.run(qc, shots=1).result().get_counts()
        measured_bit = 1 if res.get("1", 0) > 0 else 0
        out.append(measured_bit)

    return out


