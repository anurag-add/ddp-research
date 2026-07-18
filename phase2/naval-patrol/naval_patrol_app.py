"""
naval_patrol_app.py
Streamlit UI for the Naval Patrol Stackelberg Optimizer.

Run with:
    streamlit run naval_patrol_app.py

That command starts a local web server (default http://localhost:8501) and
opens a browser tab automatically.  All inputs live in the sidebar — change
anything and the solution re-computes and re-renders.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from naval_patrol_comp import (
    NavalConfig,
    solve_stackelberg,
    aircraft_for_full_coverage,
    build_sample_schedule,
    _coverage_figure,
    _attacker_figure,
    _budget_figure,
    _schedule_figure,
    _sensitivity_figure,
)


# =====================================================================
# Page setup
# =====================================================================

st.set_page_config(
    page_title="Naval Patrol — Stackelberg Optimizer",
    page_icon="⚓",
    layout="wide",
)

st.title("⚓ Naval Patrol — Stackelberg Optimizer")
st.caption(
    "Optimal defender patrolling strategy against a rational intruder, "
    "solved as a compact LP. Change any input in the sidebar — the solution "
    "updates instantly."
)


# =====================================================================
# Sidebar — all inputs
# =====================================================================

with st.sidebar:
    st.header("1. Priority values")
    col_v1, col_v2, col_v3 = st.columns(3)
    high_value = col_v1.number_input(
        "High", min_value=0.01, value=10.0, step=0.5, format="%.2f"
    )
    medium_value = col_v2.number_input(
        "Medium", min_value=0.01, value=5.0, step=0.5, format="%.2f"
    )
    low_value = col_v3.number_input(
        "Low", min_value=0.01, value=1.0, step=0.5, format="%.2f"
    )
    if not (high_value >= medium_value >= low_value):
        st.warning(
            "Values are not in descending order (High ≥ Medium ≥ Low). "
            "The solver will still run, but the priority labels may not match intuition."
        )

    st.header("2. Barriers")
    num_barriers = st.slider(
        "Number of barriers", min_value=3, max_value=20, value=10
    )
    all_b = list(range(1, num_barriers + 1))

    high_barriers = st.multiselect(
        "High-priority barriers (1-indexed)",
        options=all_b,
        default=[b for b in [1, 2, 3, 4] if b <= num_barriers],
    )
    medium_pool = [b for b in all_b if b not in high_barriers]
    medium_default = [b for b in [5, 6, 7] if b in medium_pool]
    medium_barriers = st.multiselect(
        "Medium-priority barriers",
        options=medium_pool,
        default=medium_default,
    )
    low_barriers = [
        b for b in all_b
        if b not in high_barriers and b not in medium_barriers
    ]
    st.markdown(f"**Low-priority (auto):** {low_barriers if low_barriers else 'none'}")

    st.header("3. Fleet")
    num_aircraft = st.slider(
        "Number of aircraft", min_value=1, max_value=80, value=22
    )
    hours_per_aircraft = st.number_input(
        "Flight hours / aircraft / month", min_value=1.0, value=55.0, step=1.0
    )

    with st.expander("Patrol mechanics"):
        patrol_hours = st.number_input(
            "Patrol duration (hours)", min_value=0.5, value=3.0, step=0.5
        )
        safe_hours = st.number_input(
            "Safe-window duration (hours)", min_value=0.0, value=6.0, step=0.5
        )
        planning_days = st.number_input(
            "Planning horizon (days)", min_value=1, value=30, step=1
        )

    st.header("4. Game formulation")
    formulation = st.radio(
        "Payoff model",
        options=["pure_damage", "zero_sum"],
        index=0,
        help=(
            "pure_damage: attacker payoff = p·(1−x). Defender cost minimised; "
            "higher-priority barriers get more coverage.\n\n"
            "zero_sum: attacker payoff = p·(1−2x). Defender earns a catch-reward; "
            "at loose budgets this can invert priority order (see report notes)."
        ),
    )
    schedule_days = st.slider(
        "Sample-schedule length (days)", min_value=1, max_value=30, value=7
    )


# =====================================================================
# Build config & validate
# =====================================================================

cfg = NavalConfig(
    num_aircraft=int(num_aircraft),
    hours_per_aircraft_per_month=float(hours_per_aircraft),
    num_barriers=int(num_barriers),
    planning_days=int(planning_days),
    patrol_hours=float(patrol_hours),
    safe_hours=float(safe_hours),
    high_value=float(high_value),
    medium_value=float(medium_value),
    low_value=float(low_value),
    high_barriers=tuple(b - 1 for b in high_barriers),
    medium_barriers=tuple(b - 1 for b in medium_barriers),
    low_barriers=tuple(b - 1 for b in low_barriers),
    formulation=formulation,
)

try:
    cfg.validate()
except ValueError as e:
    st.error(f"**Invalid configuration:** {e}")
    st.stop()


# =====================================================================
# Solve
# =====================================================================

@st.cache_data(show_spinner=False)
def _solve_cached(cfg_tuple):
    """Cache the LP solve keyed by the full config (dataclass is hashable via tuple)."""
    # rebuild cfg from the tuple (Streamlit caches on hashable keys)
    return solve_stackelberg(cfg)


# Build a hashable key from the dataclass fields
cfg_key = (
    cfg.num_aircraft, cfg.hours_per_aircraft_per_month, cfg.num_barriers,
    cfg.planning_days, cfg.patrol_hours, cfg.safe_hours,
    cfg.high_value, cfg.medium_value, cfg.low_value,
    cfg.high_barriers, cfg.medium_barriers, cfg.low_barriers,
    cfg.formulation,
)
res = _solve_cached(cfg_key)

if not res["ok"]:
    st.error(f"Solver failed: {res.get('status', 'unknown')}")
    st.stop()

fc = aircraft_for_full_coverage(cfg)
sched = build_sample_schedule(cfg, res["x"], days=schedule_days)


# =====================================================================
# Top metrics row
# =====================================================================

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(
    "Defender expected utility",
    f"{res['defender_expected_utility']:+.3f}",
    help="Negative in pure_damage mode because it equals -(expected damage).",
)
c2.metric(
    "Expected damage",
    f"{res['expected_damage_if_attacked_best']:.3f}",
    help="Priority value lost if the attacker hits their best target.",
)
c3.metric(
    "Attacker best target",
    f"B{res['attacker_target'] + 1}",
    help="Ties are broken arbitrarily; all equal-payoff barriers are in the attacker's support.",
)
c4.metric(
    "Hours used",
    f"{res['hours_used_total']:.0f} / {res['hours_available']:.0f}",
    f"{res['budget_util_pct']:.1f}%",
)
c5.metric(
    "Aircraft for 100% cover",
    fc["aircraft_needed"],
    f"{fc['additional_needed']:+d} vs current",
    delta_color="inverse",
)


# =====================================================================
# Charts — tabs
# =====================================================================

tab_cov, tab_atk, tab_bud, tab_sched, tab_sens, tab_info = st.tabs([
    "Coverage",
    "Attacker payoffs",
    "Budget",
    "Sample schedule",
    "Fleet sensitivity",
    "Details",
])

with tab_cov:
    st.plotly_chart(_coverage_figure(cfg, res), use_container_width=True)
    st.caption(
        "Each bar is the equilibrium coverage fraction xⱼ for barrier j. "
        "Black borders / special colouring indicate ties in the attacker's best-response set."
    )

with tab_atk:
    st.plotly_chart(_attacker_figure(cfg, res), use_container_width=True)
    st.caption(
        "Attacker's expected payoff if they attack each barrier, given the "
        "defender's committed mixed strategy. At equilibrium, all barriers in "
        "the attacker's support have equal (maximum) payoff."
    )

with tab_bud:
    st.plotly_chart(_budget_figure(cfg, res, fc), use_container_width=True)
    st.caption(
        "Flight-hours allocated per barrier, against the 240-hour ceiling for "
        "24/7 coverage of a single barrier over 30 days."
    )

with tab_sched:
    st.plotly_chart(_schedule_figure(cfg, sched), use_container_width=True)
    st.caption(
        "One realised schedule consistent with the mixed strategy. Each block "
        "is a 9-hour protection window (3 h patrol + 6 h safe). Re-run the app "
        "for a different random draw."
    )

with tab_sens:
    st.plotly_chart(_sensitivity_figure(cfg), use_container_width=True)
    st.caption(
        "Expected damage as a function of fleet size. The LP is re-solved "
        "from 10 to 50 aircraft; the current fleet and the 100% coverage "
        "threshold are marked."
    )

with tab_info:
    st.subheader("Per-barrier coverage")
    df = pd.DataFrame({
        "Barrier": [f"B{j + 1}" for j in range(cfg.num_barriers)],
        "Priority": [cfg.classify(j) for j in range(cfg.num_barriers)],
        "Value": res["priorities"],
        "Coverage x": res["x"],
        "Coverage %": res["x"] * 100.0,
        "Hours used": res["hours_used_per_barrier"],
        "Attacker payoff": res["attacker_payoff_each"],
    })
    st.dataframe(
        df.style.format({
            "Value": "{:.2f}",
            "Coverage x": "{:.4f}",
            "Coverage %": "{:.1f}%",
            "Hours used": "{:.1f}",
            "Attacker payoff": "{:+.4f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Model parameters")
    st.json({
        "hours_per_barrier_full_cover": cfg.hours_for_full_cover_one_barrier,
        "patrols_per_barrier_full_cover": cfg.patrols_for_full_cover_one_barrier,
        "total_aircraft_hours": cfg.total_aircraft_hours,
        "protection_window_hours": cfg.protection_window,
        "budget_in_coverage_units": cfg.total_aircraft_hours
                                     / cfg.hours_for_full_cover_one_barrier,
    })

    st.subheader("Download the report")
    st.markdown(
        "Click **⋯ → Print → Save as PDF** in your browser, or run the CLI "
        "to get a standalone HTML file:\n\n"
        "```\n"
        "python naval_patrol_comp.py --out report.html\n"
        "```"
    )

    with st.expander("Raw configuration"):
        st.json({
            "num_aircraft": cfg.num_aircraft,
            "hours_per_aircraft_per_month": cfg.hours_per_aircraft_per_month,
            "num_barriers": cfg.num_barriers,
            "planning_days": cfg.planning_days,
            "patrol_hours": cfg.patrol_hours,
            "safe_hours": cfg.safe_hours,
            "high_value": cfg.high_value,
            "medium_value": cfg.medium_value,
            "low_value": cfg.low_value,
            "high_barriers_1indexed": [b + 1 for b in cfg.high_barriers],
            "medium_barriers_1indexed": [b + 1 for b in cfg.medium_barriers],
            "low_barriers_1indexed": [b + 1 for b in cfg.low_barriers],
            "formulation": cfg.formulation,
        })
