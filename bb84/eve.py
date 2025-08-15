from __future__ import annotations

import random
from typing import List, Sequence, Optional, Tuple

from .types import Basis, Bit


class Eve:
    def __init__(self, strategy: str = "random", seed: Optional[int] = None) -> None:
        self.strategy = strategy
        self._rng = random.Random(seed)

    def choose_bases(self, num_bits: int) -> List[Basis]:
        if self.strategy == "fixed_Z":
            return ["Z"] * num_bits
        if self.strategy == "fixed_X":
            return ["X"] * num_bits
        return ["Z" if self._rng.randint(0, 1) == 0 else "X" for _ in range(num_bits)]

    def intercept_resend_classical(
        self,
        alice_bits: Sequence[Bit],
        alice_bases: Sequence[Basis],
    ) -> Tuple[List[Bit], List[Basis]]:
        if len(alice_bits) != len(alice_bases):
            raise ValueError("alice_bits and alice_bases must have the same length")
        n = len(alice_bits)
        eve_bases = self.choose_bases(n)
        eve_bits: List[Bit] = []
        for bit, a_basis, e_basis in zip(alice_bits, alice_bases, eve_bases):
            if a_basis == e_basis:
                eve_bits.append(bit)
            else:
                eve_bits.append(self._rng.randint(0, 1))
        return eve_bits, eve_bases


