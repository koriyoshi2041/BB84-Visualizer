from __future__ import annotations

from dataclasses import asdict
from typing import Literal

import streamlit as st

from bb84.types import BB84RunConfig, BB84RunResult


SESSION_KEYS = {
    "cfg",
    "alice_bits",
    "alice_bases",
    "bob_bases",
    "bob_results",
    "same_basis_mask",
    "sift_indices",
    "alice_key",
    "bob_key",
    "sample_indices",
    "qber",
    "accepted",
    "step",
}


def reset_state() -> None:
    for k in list(SESSION_KEYS):
        if k in st.session_state:
            del st.session_state[k]
    st.session_state["step"] = "prepare"


def set_config(cfg: BB84RunConfig) -> None:
    st.session_state["cfg"] = cfg


def set_result(res: BB84RunResult) -> None:
    st.session_state["alice_bits"] = res.alice_bits
    st.session_state["alice_bases"] = res.alice_bases
    st.session_state["bob_bases"] = res.bob_bases
    st.session_state["bob_results"] = res.bob_results
    st.session_state["same_basis_mask"] = res.same_basis_mask
    st.session_state["sift_indices"] = res.sift_indices
    st.session_state["alice_key"] = res.alice_key
    st.session_state["bob_key"] = res.bob_key
    st.session_state["sample_indices"] = res.sample_indices
    st.session_state["qber"] = res.qber
    st.session_state["accepted"] = res.accepted


def get_step() -> Literal["prepare", "measure", "sift", "sample", "result"]:
    return st.session_state.get("step", "prepare")


def advance_step() -> None:
    order = ["prepare", "measure", "sift", "sample", "result"]
    cur = get_step()
    idx = order.index(cur)
    if idx < len(order) - 1:
        st.session_state["step"] = order[idx + 1]


def export_summary_json() -> dict:
    # Do not leak final secret bits; only include public/aggregate info
    cfg: BB84RunConfig = st.session_state.get("cfg")
    return {
        "config": asdict(cfg) if cfg else None,
        "num_bits": len(st.session_state.get("alice_bits", [])),
        "sift_len": len(st.session_state.get("sift_indices", [])),
        "qber": st.session_state.get("qber"),
        "accepted": st.session_state.get("accepted"),
        "sample_size": len(st.session_state.get("sample_indices", [])),
    }


