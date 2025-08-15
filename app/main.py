from __future__ import annotations

import json
from typing import List

import sys
from pathlib import Path

# Ensure project root is on sys.path so that 'bb84' and 'app' imports work when running from app/ directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from bb84.types import BB84RunConfig
from bb84.utils import validate_config
from bb84.protocol import (
    generate_random_bits,
    generate_random_bases,
    build_run_result,
)
from bb84.simulator import simulate_classical_channel, simulate_qiskit_channel
from bb84.eve import Eve

from app.state import reset_state, set_config, set_result, get_step, advance_step, export_summary_json
from app.components.sidebar import render_sidebar
from app.components.visualizations import (
    plot_bases_grid,
    plot_measurement_compare,
    plot_qber_gauge,
    plot_key_length,
    plot_sifting_highlight,
)


st.set_page_config(page_title="BB84 QKD Visualization", layout="wide")


def _run_simulation(cfg: BB84RunConfig):
    validate_config(cfg)

    alice_bits = generate_random_bits(cfg.num_bits, cfg.random_seed)
    alice_bases = generate_random_bases(cfg.num_bits, cfg.random_seed)
    bob_bases = generate_random_bases(cfg.num_bits, (cfg.random_seed or 0) + 12345)

    eve_bits = None
    eve_bases = None
    if cfg.enable_eve:
        eve = Eve(cfg.eve_strategy, seed=(cfg.random_seed or 0) + 2024)
        eve_bits, eve_bases = eve.intercept_resend_classical(alice_bits, alice_bases)

    if cfg.use_qiskit:
        try:
            bob_results = simulate_qiskit_channel(cfg, alice_bits, alice_bases, bob_bases)
        except Exception as exc:
            st.error(str(exc))
            st.stop()
    else:
        bob_results = simulate_classical_channel(
            cfg, alice_bits, alice_bases, bob_bases, eve_bits=eve_bits, eve_bases=eve_bases
        )

    return build_run_result(cfg, alice_bits, alice_bases, bob_bases, bob_results)


def _header():
    st.title("BB84 QKD Visualization")
    st.caption(
        "Interactive demo of the BB84 protocol. Focused on visualization and intuition rather than full QKD post-processing."
    )


def _controls():
    with st.sidebar:
        st.subheader("Run")
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("Run simulation", use_container_width=True):
                cfg = render_sidebar()  # we render below again for values; keep call order
        with col2:
            if st.button("Step forward", use_container_width=True):
                advance_step()
        with col3:
            if st.button("Reset", use_container_width=True):
                reset_state()


def main():
    _header()
    cfg, actions = render_sidebar()
    if cfg:
        set_config(cfg)

    col_l, col_r = st.columns([3, 2])

    with col_l:
        st.markdown("### Visualization")
        if actions.get("run"):
            try:
                if cfg is None:
                    st.stop()
                res = _run_simulation(cfg)
            except Exception as e:
                st.error(str(e))
                st.stop()
            set_result(res)

        if actions.get("step"):
            advance_step()
        if actions.get("reset"):
            reset_state()

        step = get_step()
        if "alice_bits" in st.session_state:
            st.plotly_chart(
                plot_bases_grid(st.session_state["alice_bases"], st.session_state["bob_bases"]),
                use_container_width=True,
            )
            st.plotly_chart(
                plot_measurement_compare(
                    st.session_state["alice_bits"],
                    st.session_state.get("bob_results", []),
                    st.session_state.get("same_basis_mask", [False] * len(st.session_state["alice_bits"]))
                ),
                use_container_width=True,
            )

            st.markdown("---")
            colm1, colm2 = st.columns(2)
            with colm1:
                st.plotly_chart(plot_key_length(len(st.session_state.get("sift_indices", []))), use_container_width=True)
            with colm2:
                if "qber" in st.session_state and "cfg" in st.session_state:
                    st.plotly_chart(
                        plot_qber_gauge(st.session_state["qber"], st.session_state["cfg"].qber_threshold),
                        use_container_width=True,
                    )

            if "same_basis_mask" in st.session_state:
                st.plotly_chart(
                    plot_sifting_highlight(st.session_state["same_basis_mask"]),
                    use_container_width=True,
                )

            if "accepted" in st.session_state:
                if st.session_state["accepted"]:
                    st.success("Accepted: QBER is below threshold.")
                else:
                    st.error("Rejected: QBER exceeds threshold.")

    with col_r:
        st.markdown("### Explanation")
        st.markdown(
            """
            - Alice prepares qubits using random bits and random bases (Z/X).
            - Bob measures with his own random bases.
            - After measurement, they publicly compare bases and keep only positions where bases match (sifting).
            - A small subset is revealed to estimate QBER (error rate). If it exceeds the threshold, the key exchange is rejected.
            - If Eve intercepts-and-resends, she introduces disturbance which increases QBER.
            """
        )

        if "alice_bits" in st.session_state:
            with st.expander("Export run summary (JSON)"):
                st.code(json.dumps(export_summary_json(), indent=2))


if __name__ == "__main__":
    main()


