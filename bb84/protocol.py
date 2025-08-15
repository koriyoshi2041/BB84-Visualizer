from __future__ import annotations

import random
from typing import List, Tuple, Sequence, Optional

from .types import Basis, Bit, BB84RunConfig, BB84RunResult
from .utils import compute_same_basis_mask, mask_to_indices


def _rng(seed: Optional[int], salt: int) -> random.Random:
    if seed is None:
        return random.Random()
    return random.Random((seed + salt) & 0xFFFFFFFFFFFF)


def generate_random_bits(num_bits: int, seed: Optional[int]) -> List[Bit]:
    if num_bits <= 0:
        raise ValueError("num_bits must be > 0")
    r = _rng(seed, 17)
    return [r.randint(0, 1) for _ in range(num_bits)]


def generate_random_bases(num_bits: int, seed: Optional[int]) -> List[Basis]:
    if num_bits <= 0:
        raise ValueError("num_bits must be > 0")
    r = _rng(seed, 29)
    return ["Z" if r.randint(0, 1) == 0 else "X" for _ in range(num_bits)]


def sift_keys(
    alice_bases: Sequence[Basis],
    bob_bases: Sequence[Basis],
    alice_bits: Sequence[Bit],
    bob_bits: Sequence[Bit],
) -> Tuple[List[int], List[Bit], List[Bit], List[bool]]:
    n = len(alice_bases)
    if not (len(bob_bases) == len(alice_bits) == len(bob_bits) == n):
        raise ValueError("All input sequences must have the same non-zero length")
    if n == 0:
        raise ValueError("Input sequences cannot be empty")
    same_mask = compute_same_basis_mask(alice_bases, bob_bases)
    keep_idx = mask_to_indices(same_mask)
    alice_key = [alice_bits[i] for i in keep_idx]
    bob_key = [bob_bits[i] for i in keep_idx]
    return keep_idx, alice_key, bob_key, same_mask


def sample_and_compute_qber(
    alice_key: Sequence[Bit],
    bob_key: Sequence[Bit],
    sample_ratio: float,
    seed: Optional[int],
) -> Tuple[List[int], float]:
    if len(alice_key) != len(bob_key):
        raise ValueError("alice_key and bob_key must have the same length")
    k = len(alice_key)
    if k == 0:
        raise ValueError("Key length is 0; increase num_bits or adjust parameters")
    # Allow ratio up to 1.0 for internal computation; UI validation may be stricter
    ratio = max(0.0, min(1.0, float(sample_ratio)))
    sample_size = max(1, int(round(k * ratio)))
    sample_size = min(sample_size, k)
    r = _rng(seed, 41)
    indices = r.sample(range(k), sample_size)
    errors = sum(1 for i in indices if alice_key[i] != bob_key[i])
    qber = errors / float(sample_size)
    indices.sort()
    return list(indices), qber


def build_run_result(
    cfg: BB84RunConfig,
    alice_bits: Sequence[Bit],
    alice_bases: Sequence[Basis],
    bob_bases: Sequence[Basis],
    bob_results: Sequence[Bit],
) -> BB84RunResult:
    sift_idx, a_key, b_key, same_mask = sift_keys(alice_bases, bob_bases, alice_bits, bob_results)
    sample_idx, qber = sample_and_compute_qber(a_key, b_key, cfg.sample_ratio, cfg.random_seed)
    accepted = qber <= cfg.qber_threshold
    return BB84RunResult(
        alice_bits=list(alice_bits),
        alice_bases=list(alice_bases),
        bob_bases=list(bob_bases),
        bob_results=list(bob_results),
        same_basis_mask=list(same_mask),
        sift_indices=list(sift_idx),
        alice_key=list(a_key),
        bob_key=list(b_key),
        sample_indices=list(sample_idx),
        qber=float(qber),
        accepted=bool(accepted),
    )


