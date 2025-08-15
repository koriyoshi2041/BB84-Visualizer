from __future__ import annotations

from typing import Sequence, List

from .types import BB84RunConfig, Basis


def validate_config(cfg: BB84RunConfig) -> None:
    if cfg.num_bits <= 0:
        raise ValueError("num_bits must be > 0")
    if not (0.0 < cfg.sample_ratio <= 0.5):
        raise ValueError("sample_ratio must be in (0, 0.5]")
    if not (0.0 < cfg.qber_threshold < 0.5):
        raise ValueError("qber_threshold must be in (0, 0.5)")
    if not (0.0 <= cfg.noise_probability <= 0.5):
        raise ValueError("noise_probability must be in [0, 0.5]")
    if cfg.shots < 1:
        raise ValueError("shots must be >= 1")
    if cfg.eve_strategy not in ("random", "fixed_Z", "fixed_X"):
        raise ValueError("eve_strategy must be one of: random, fixed_Z, fixed_X")


def mask_to_indices(mask: Sequence[bool]) -> List[int]:
    return [i for i, keep in enumerate(mask) if keep]


def compute_same_basis_mask(alice_bases: Sequence[Basis], bob_bases: Sequence[Basis]) -> List[bool]:
    if len(alice_bases) != len(bob_bases):
        raise ValueError("alice_bases and bob_bases must have the same length")
    return [a == b for a, b in zip(alice_bases, bob_bases)]


def pretty_bits(bits: Sequence[int], max_len: int = 64) -> str:
    s = "".join(str(int(b)) for b in bits)
    return s if len(s) <= max_len else f"{s[:max_len]}…({len(s)})"


