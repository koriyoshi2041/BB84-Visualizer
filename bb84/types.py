from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Optional, Sequence

Basis = Literal["Z", "X"]
Bit = Literal[0, 1]


@dataclass(frozen=True)
class BB84RunConfig:
    num_bits: int
    sample_ratio: float
    qber_threshold: float
    use_qiskit: bool
    shots: int
    noise_probability: float
    enable_eve: bool
    eve_strategy: Literal["random", "fixed_Z", "fixed_X"]
    random_seed: Optional[int]


@dataclass(frozen=True)
class BB84RunResult:
    alice_bits: Sequence[Bit]
    alice_bases: Sequence[Basis]
    bob_bases: Sequence[Basis]
    bob_results: Sequence[Bit]
    same_basis_mask: Sequence[bool]
    sift_indices: Sequence[int]
    alice_key: Sequence[Bit]
    bob_key: Sequence[Bit]
    sample_indices: Sequence[int]
    qber: float
    accepted: bool

