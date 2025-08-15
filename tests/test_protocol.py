from bb84.protocol import generate_random_bits, generate_random_bases, sift_keys, sample_and_compute_qber


def test_generate_random_bits_and_bases_lengths():
    n = 50
    bits = generate_random_bits(n, seed=123)
    bases = generate_random_bases(n, seed=456)
    assert len(bits) == n
    assert len(bases) == n


def test_sift_keys_basic():
    alice_bases = ["Z", "X", "Z", "X"]
    bob_bases =   ["Z", "Z", "Z", "X"]
    alice_bits = [0, 1, 1, 0]
    bob_bits   = [0, 0, 1, 1]
    idx, akey, bkey, mask = sift_keys(alice_bases, bob_bases, alice_bits, bob_bits)
    assert idx == [0, 2, 3]
    assert akey == [0, 1, 0]
    assert bkey == [0, 1, 1]
    assert mask == [True, False, True, True]


def test_sample_and_compute_qber_reproducible():
    akey = [0, 1, 1, 0, 1, 0]
    bkey = [0, 1, 0, 0, 1, 1]
    idx1, q1 = sample_and_compute_qber(akey, bkey, 0.5, seed=42)
    idx2, q2 = sample_and_compute_qber(akey, bkey, 0.5, seed=42)
    assert idx1 == idx2
    assert abs(q1 - q2) < 1e-9


