from bb84.types import BB84RunConfig
from bb84.simulator import simulate_classical_channel


def test_classical_no_noise_no_eve_same_basis_matches():
    cfg = BB84RunConfig(
        num_bits=4,
        sample_ratio=0.2,
        qber_threshold=0.11,
        use_qiskit=False,
        shots=1,
        noise_probability=0.0,
        enable_eve=False,
        eve_strategy="random",
        random_seed=123,
    )
    alice_bits = [0, 1, 1, 0]
    alice_bases = ["Z", "Z", "X", "X"]
    bob_bases = ["Z", "X", "X", "Z"]

    res = simulate_classical_channel(cfg, alice_bits, alice_bases, bob_bases)
    # positions 0 and 2 have same basis → must match
    assert res[0] == alice_bits[0]
    assert res[2] == alice_bits[2]


