from __future__ import annotations

from typing import Optional

import streamlit as st

from bb84.types import BB84RunConfig


def _int_input(label: str, value: int, min_value: int, max_value: int, step: int = 1) -> int:
    return int(
        st.number_input(label, min_value=min_value, max_value=max_value, value=value, step=step)
    )


def _float_slider(label: str, value: float, min_value: float, max_value: float, step: float) -> float:
    return float(st.slider(label, min_value=min_value, max_value=max_value, value=value, step=step))


def _optional_seed(label: str) -> Optional[int]:
    seed_str = st.text_input(label, value="")
    if seed_str.strip() == "":
        return None
    try:
        return int(seed_str)
    except Exception:
        st.warning("Seed must be an integer or left empty.")
        return None


def render_sidebar(default_use_qiskit: bool = False):
    st.sidebar.header("Parameters")

    num_bits = _int_input("Number of bits", 400, 50, 5000, 50)
    sample_ratio = _float_slider("Sampling ratio", 0.2, 0.05, 0.5, 0.01)
    qber_threshold = _float_slider("QBER threshold", 0.11, 0.01, 0.3, 0.01)
    noise_probability = _float_slider("Channel noise", 0.0, 0.0, 0.2, 0.01)

    st.sidebar.markdown("---")
    enable_eve = st.sidebar.checkbox("Enable Eve", value=False)
    eve_strategy = st.sidebar.selectbox("Eve strategy", ["random", "fixed_Z", "fixed_X"], index=0)

    st.sidebar.markdown("---")
    use_qiskit = st.sidebar.checkbox("Use Qiskit (Aer)", value=default_use_qiskit)
    shots = _int_input("Shots per qubit (Qiskit)", 1, 1, 1)
    seed = _optional_seed("Random seed (optional)")

    cfg = BB84RunConfig(
        num_bits=num_bits,
        sample_ratio=sample_ratio,
        qber_threshold=qber_threshold,
        use_qiskit=use_qiskit,
        shots=shots,
        noise_probability=noise_probability,
        enable_eve=enable_eve,
        eve_strategy=eve_strategy,
        random_seed=seed,
    )

    st.sidebar.markdown("---")
    col1, col2, col3 = st.sidebar.columns(3)
    with col1:
        run_clicked = st.button("Run", use_container_width=True)
    with col2:
        step_clicked = st.button("Step", use_container_width=True)
    with col3:
        reset_clicked = st.button("Reset", use_container_width=True)

    actions = {"run": run_clicked, "step": step_clicked, "reset": reset_clicked}

    return cfg, actions


