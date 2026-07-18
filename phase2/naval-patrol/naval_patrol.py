"""
naval_patrol.py
Naval Patrolling Stackelberg Optimizer
======================================

Solves the defender's optimal patrolling strategy against a rational
intruder over a 30-day horizon, subject to strict aircraft-hour limits.

Why this is much faster than the original zone-patrol DOBSS code
----------------------------------------------------------------
The zone version enumerated routes (one route covers several zones),
which made the game combinatorial:

    |routes|  defender pure strategies  (can be hundreds)
    |zones|   attacker pure strategies
    1 LP per attacker strategy  =>  n LPs

In the naval problem every patrol covers exactly one barrier, so the
defender's mixed strategy collapses to a coverage-fraction vector
x_j  in  [0, 1].  The Stackelberg equilibrium becomes a single LP with
~n + 1 variables.  CBC solves it in under 10 ms.

Model
-----
  x_j  in [0, 1]      fraction of the 30-day horizon barrier j is protected
  p_j                 priority (value) of barrier j
  H_pb                aircraft-hours to fully cover one barrier for the horizon
                      = (planning_hours / protection_window) * patrol_hours
                      = (720 / 9) * 3 = 240  h / barrier
  H_total             total aircraft-hours available
                      = 22 * 55 = 1210 h

Two payoff modes (pick with --formulation):

  * pure_damage  (default, matches "minimize cost to defender"):
        attacker payoff on j    =  p_j * (1 - x_j)            (lost value)
        defender cost on j      =  p_j * (1 - x_j)
        => catching the intruder is neutral to the defender's cost.

  * zero_sum  (matches your original code where Cij = -Rij):
        attacker payoff on j    =  p_j * (1 - 2 x_j)
        defender utility        = -attacker payoff
        => defender is "rewarded" p_j on a successful interception.

Both reduce to the single LP:

        min   u
        s.t.  u >= f(p_j, x_j)           for all j     (follower best response)
              sum_j  H_pb * x_j  <=  H_total           (budget)
              0 <= x_j <= 1

Outputs
-------
  1. Optimal coverage vector x_j
  2. Attacker best-response barrier and its payoff
  3. Expected defender cost / utility
  4. Number of aircraft required for 100% detection (problem 3.2)
  5. A sample realised schedule for the first few days
  6. An interactive Plotly HTML dashboard  (no Streamlit required)

Usage
-----
    pip install pulp numpy pandas plotly
    python naval_patrol.py                        # defaults
    python naval_patrol.py --high-value 12 --medium-value 6 --low-value 1 \
                           --high-barriers 1 2 3 4 --medium-barriers 5 6 7 \
                           --low-barriers 8 9 10 --open
    python naval_patrol.py --aircraft 44 --formulation zero_sum

The output is a single self-contained HTML file (default: naval_report.html)
that opens in any browser.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import math
import sys
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

from pulp import (
    LpProblem, LpVariable, LpMinimize,
    lpSum, PULP_CBC_CMD, LpStatus,
)


# =====================================================================
# Configuration
# =====================================================================

@dataclass
class NavalConfig:
    """All inputs, with validated defaults matching the problem statement."""

    # Fleet
    num_aircraft: int = 22
    hours_per_aircraft_per_month: float = 55.0

    # Barriers
    num_barriers: int = 10
    planning_days: int = 30

    # Patrol mechanics
    patrol_hours: float = 3.0       # active patrol duration
    safe_hours: float = 6.0         # free-ride window after the patrol

    # Priority values (asked first in the UX)
    high_value: float = 10.0
    medium_value: float = 5.0
    low_value: float = 1.0

    # Priority locations (asked second) — 0-indexed inside the dataclass,
    # but the CLI accepts 1-indexed values.
    high_barriers: Tuple[int, ...] = (0, 1, 2, 3)
    medium_barriers: Tuple[int, ...] = (4, 5, 6)
    low_barriers: Tuple[int, ...] = (7, 8, 9)

    # Game payoff structure: "pure_damage" or "zero_sum"
    formulation: str = "pure_damage"

    # ------------------------------------------------------------------
    # Derived quantities
    # ------------------------------------------------------------------
    @property
    def protection_window(self) -> float:
        """Hours of protection provided by one patrol (active + safe)."""
        return self.patrol_hours + self.safe_hours

    @property
    def planning_hours(self) -> float:
        return self.planning_days * 24.0

    @property
    def total_aircraft_hours(self) -> float:
        return self.num_aircraft * self.hours_per_aircraft_per_month

    @property
    def patrols_for_full_cover_one_barrier(self) -> float:
        """Patrols/month needed to cover one barrier 24/7."""
        return self.planning_hours / self.protection_window

    @property
    def hours_for_full_cover_one_barrier(self) -> float:
        return self.patrols_for_full_cover_one_barrier * self.patrol_hours

    def priorities(self) -> np.ndarray:
        p = np.zeros(self.num_barriers, dtype=float)
        for b in self.high_barriers:   p[b] = self.high_value
        for b in self.medium_barriers: p[b] = self.medium_value
        for b in self.low_barriers:    p[b] = self.low_value
        return p

    def classify(self, j: int) -> str:
        if j in self.high_barriers:   return "High"
        if j in self.medium_barriers: return "Medium"
        return "Low"

    def validate(self) -> None:
        assigned = (
            set(self.high_barriers)
            | set(self.medium_barriers)
            | set(self.low_barriers)
        )
        expected = set(range(self.num_barriers))
        if assigned != expected:
            raise ValueError(
                f"Barrier assignment must cover barriers 0..{self.num_barriers-1}; "
                f"got {sorted(assigned)} "
                f"(missing {sorted(expected - assigned)}, extra {sorted(assigned - expected)})"
            )
        overlap = (
            (set(self.high_barriers) & set(self.medium_barriers))
            | (set(self.high_barriers) & set(self.low_barriers))
            | (set(self.medium_barriers) & set(self.low_barriers))
        )
        if overlap:
            raise ValueError(f"Barriers assigned to more than one class: {sorted(overlap)}")
        if self.patrol_hours <= 0 or self.safe_hours < 0:
            raise ValueError("patrol_hours must be > 0 and safe_hours >= 0")
        if self.formulation not in ("pure_damage", "zero_sum"):
            raise ValueError(f"Unknown formulation: {self.formulation}")


# =====================================================================
# Solver — single compact LP
# =====================================================================

def solve_stackelberg(cfg: NavalConfig) -> dict:
    """Stackelberg equilibrium via a single LP (leader commits, follower best-responds)."""
    cfg.validate()
    p = cfg.priorities()
    H_pb = cfg.hours_for_full_cover_one_barrier
    H_tot = cfg.total_aircraft_hours
    n = cfg.num_barriers
    mode = cfg.formulation

    prob = LpProblem("naval_stackelberg", LpMinimize)
    x = [LpVariable(f"x_{j}", lowBound=0, upBound=1) for j in range(n)]
    u = LpVariable("u", lowBound=None)

    # Objective: minimise attacker's best-response payoff.
    prob += u, "minimise_attacker_best_response"

    # Follower best-response envelope
    for j in range(n):
        if mode == "zero_sum":
            prob += u >= p[j] * (1 - 2 * x[j]), f"attacker_BR_{j}"
        else:  # pure_damage
            prob += u >= p[j] * (1 - x[j]), f"attacker_BR_{j}"

    # Aircraft-hour budget
    prob += lpSum(H_pb * x[j] for j in range(n)) <= H_tot, "aircraft_hour_budget"

    prob.solve(PULP_CBC_CMD(msg=0, presolve=True))
    if LpStatus[prob.status] != "Optimal":
        return {"ok": False, "status": LpStatus[prob.status]}

    x_sol = np.array([float(v.value() or 0.0) for v in x])
    u_sol = float(u.value())

    if mode == "zero_sum":
        atk_payoffs = p * (1 - 2 * x_sol)
    else:
        atk_payoffs = p * (1 - x_sol)

    best_j = int(np.argmax(atk_payoffs))
    raw_damage_on_best = float(p[best_j] * (1 - x_sol[best_j]))

    # Expected defender "utility" is defined differently in the two modes,
    # but in both cases the defender minimises the attacker's best response.
    defender_utility = -u_sol
    defender_cost = raw_damage_on_best

    return {
        "ok": True,
        "mode": mode,
        "x": x_sol,
        "priorities": p,
        "attacker_payoff_each": atk_payoffs,
        "attacker_payoff_max": u_sol,
        "defender_expected_utility": defender_utility,
        "expected_damage_if_attacked_best": defender_cost,
        "attacker_target": best_j,
        "hours_used_per_barrier": H_pb * x_sol,
        "hours_used_total": float(np.sum(H_pb * x_sol)),
        "hours_available": H_tot,
        "hours_per_barrier_full": H_pb,
        "budget_util_pct": 100.0 * float(np.sum(H_pb * x_sol)) / H_tot,
    }


def aircraft_for_full_coverage(cfg: NavalConfig) -> dict:
    """Problem 3.2: how many aircraft for 100% detection probability?"""
    total_needed = cfg.num_barriers * cfg.hours_for_full_cover_one_barrier
    aircraft_needed = int(math.ceil(total_needed / cfg.hours_per_aircraft_per_month))
    return {
        "hours_required_total": total_needed,
        "hours_per_barrier": cfg.hours_for_full_cover_one_barrier,
        "patrols_per_barrier": cfg.patrols_for_full_cover_one_barrier,
        "aircraft_needed": aircraft_needed,
        "current_aircraft": cfg.num_aircraft,
        "additional_needed": max(0, aircraft_needed - cfg.num_aircraft),
    }


# =====================================================================
# Sample schedule — post-processing of the solution
# =====================================================================

def build_sample_schedule(cfg: NavalConfig, x: np.ndarray,
                          days: int = 7, seed: int = 42) -> pd.DataFrame:
    """
    One realised schedule consistent (in expectation) with coverage x.

    Slots are spaced every `protection_window` hours (9 h by default) —
    the exact cadence needed for continuous coverage.  The aircraft-hour
    budget is enforced proportionally to the simulated window length.
    """
    rng = np.random.default_rng(seed)
    pw = cfg.protection_window
    total_slots = int(days * 24.0 / pw)
    budget = cfg.total_aircraft_hours * (days / cfg.planning_days)
    used = 0.0
    records = []
    for slot_idx in range(total_slots):
        t_start = slot_idx * pw
        day = int(t_start // 24) + 1
        hod = t_start % 24
        for j in rng.permutation(cfg.num_barriers):
            if used + cfg.patrol_hours > budget:
                continue
            if rng.random() < float(x[j]):
                records.append({
                    "slot": slot_idx,
                    "day": day,
                    "hour_of_day": hod,
                    "t_start": t_start,
                    "t_patrol_end": t_start + cfg.patrol_hours,
                    "t_cover_end": t_start + pw,
                    "barrier": j + 1,
                    "priority": cfg.classify(j),
                })
                used += cfg.patrol_hours
    return pd.DataFrame(records)


# =====================================================================
# Plotly figures
# =====================================================================

PRIORITY_COLOR = {"High": "#d7263d", "Medium": "#f4a261", "Low": "#2a9d8f"}


def _coverage_figure(cfg: NavalConfig, res: dict) -> go.Figure:
    x = res["x"]
    classes = [cfg.classify(j) for j in range(cfg.num_barriers)]
    colors = [PRIORITY_COLOR[c] for c in classes]
    fig = go.Figure(go.Bar(
        x=[f"B{j+1}" for j in range(cfg.num_barriers)],
        y=x * 100.0,
        marker_color=colors,
        text=[f"{v*100:.1f}%" for v in x],
        textposition="outside",
        hovertemplate=("<b>%{x}</b><br>Priority %{customdata[0]} "
                       "(value %{customdata[1]:.2f})<br>Coverage %{y:.2f}%<extra></extra>"),
        customdata=np.stack([classes, res["priorities"]], axis=-1),
    ))
    fig.update_layout(
        title="Optimal coverage fraction x<sub>j</sub> per barrier",
        xaxis_title="Barrier", yaxis_title="Coverage (%)",
        yaxis_range=[0, 110], height=420, template="plotly_white",
        margin=dict(t=60, l=50, r=20, b=40), showlegend=False,
    )
    return fig


def _attacker_figure(cfg: NavalConfig, res: dict) -> go.Figure:
    atk = res["attacker_payoff_each"]
    classes = [cfg.classify(j) for j in range(cfg.num_barriers)]
    colors = [PRIORITY_COLOR[c] for c in classes]
    target = res["attacker_target"]
    line_colors = ["black" if j == target else colors[j] for j in range(cfg.num_barriers)]
    widths = [4 if j == target else 0 for j in range(cfg.num_barriers)]
    fig = go.Figure(go.Bar(
        x=[f"B{j+1}" for j in range(cfg.num_barriers)],
        y=atk,
        marker=dict(color=colors, line=dict(color=line_colors, width=widths)),
        text=[f"{v:.2f}" for v in atk],
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Attacker payoff %{y:.3f}<extra></extra>",
    ))
    fig.add_hline(
        y=res["attacker_payoff_max"], line_dash="dot", line_color="#555",
        annotation_text=f"best response = {res['attacker_payoff_max']:.3f}",
        annotation_position="top right",
    )
    fig.update_layout(
        title=f"Attacker expected payoff  (best response: B{target+1})",
        xaxis_title="Barrier", yaxis_title="Expected payoff",
        height=360, template="plotly_white", showlegend=False,
        margin=dict(t=60, l=50, r=20, b=40),
    )
    return fig


def _budget_figure(cfg: NavalConfig, res: dict, fc: dict) -> go.Figure:
    used = res["hours_used_total"]
    idle = max(0.0, res["hours_available"] - used)
    extra = max(0.0, fc["hours_required_total"] - res["hours_available"])
    fig = go.Figure(go.Pie(
        labels=["Used", "Idle", "Gap to 100% cover"],
        values=[used, idle, extra], hole=0.55,
        marker=dict(colors=["#264653", "#8ab0ab", "#e76f51"]),
        textinfo="label+value", sort=False,
    ))
    fig.update_layout(
        title=(f"Aircraft-hour budget &nbsp;·&nbsp; "
               f"{res['hours_available']:.0f} available / "
               f"{fc['hours_required_total']:.0f} needed for 100%"),
        height=380, template="plotly_white",
        margin=dict(t=60, l=20, r=20, b=20),
    )
    return fig


def _schedule_figure(cfg: NavalConfig, sched: pd.DataFrame) -> go.Figure:
    if sched.empty:
        fig = go.Figure()
        fig.update_layout(title="Sample schedule (no patrols scheduled)",
                          template="plotly_white", height=400)
        return fig
    df = sched.copy()
    y_order = [f"B{b}" for b in sorted(df["barrier"].unique(), reverse=True)]
    fig = go.Figure()
    shown = set()
    for cls in ["High", "Medium", "Low"]:
        sub = df[df["priority"] == cls]
        if sub.empty:
            continue
        # safe window (faded)
        fig.add_bar(
            orientation="h",
            base=sub["t_patrol_end"],
            x=sub["t_cover_end"] - sub["t_patrol_end"],
            y=[f"B{b}" for b in sub["barrier"]],
            marker=dict(color=PRIORITY_COLOR[cls], opacity=0.25,
                        line=dict(width=0)),
            showlegend=False,
            hovertemplate="%{y} · safe window<extra></extra>",
        )
        # active patrol
        fig.add_bar(
            orientation="h",
            base=sub["t_start"],
            x=sub["t_patrol_end"] - sub["t_start"],
            y=[f"B{b}" for b in sub["barrier"]],
            marker=dict(color=PRIORITY_COLOR[cls], line=dict(width=0)),
            name=f"{cls} priority", showlegend=(cls not in shown),
            hovertemplate=(
                "%{y}<br>Day %{customdata[0]} · "
                "%{customdata[1]:02.0f}:00 – %{customdata[2]:02.0f}:00"
                f"<br>{cls} priority<extra></extra>"
            ),
            customdata=np.stack(
                [sub["day"], sub["hour_of_day"],
                 sub["hour_of_day"] + cfg.patrol_hours], axis=-1),
        )
        shown.add(cls)
    fig.update_layout(
        title=f"Sample patrol schedule — first {int(sched['day'].max())} day(s)",
        barmode="overlay", xaxis_title="Hour (cumulative from t=0)",
        yaxis=dict(categoryorder="array", categoryarray=y_order, title="Barrier"),
        height=520, template="plotly_white",
        margin=dict(t=60, l=60, r=20, b=40),
        legend=dict(orientation="h", y=-0.12),
    )
    return fig


def _sensitivity_figure(cfg: NavalConfig) -> go.Figure:
    """Defender utility / attacker payoff vs fleet size."""
    base = cfg.num_aircraft
    fc = aircraft_for_full_coverage(cfg)["aircraft_needed"]
    lo = max(1, min(base, fc) - 8)
    hi = max(base, fc) + 8
    counts = list(range(lo, hi + 1))
    d_utils, a_payoffs = [], []
    for k in counts:
        c2 = dataclasses.replace(cfg, num_aircraft=k)
        r = solve_stackelberg(c2)
        if r["ok"]:
            d_utils.append(r["defender_expected_utility"])
            a_payoffs.append(r["attacker_payoff_max"])
        else:
            d_utils.append(None)
            a_payoffs.append(None)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=counts, y=a_payoffs, mode="lines+markers", name="Attacker best payoff",
        line=dict(color="#d7263d", width=2), marker=dict(size=6),
        hovertemplate="%{x} aircraft<br>Attacker %{y:.3f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=counts, y=d_utils, mode="lines+markers", name="Defender utility",
        line=dict(color="#264653", width=2, dash="dash"), marker=dict(size=6),
        hovertemplate="%{x} aircraft<br>Defender %{y:.3f}<extra></extra>",
    ))
    fig.add_vline(x=base, line_dash="dot", line_color="#d7263d",
                  annotation_text=f"current ({base})", annotation_position="top")
    fig.add_vline(x=fc, line_dash="dot", line_color="#2a9d8f",
                  annotation_text=f"100% cover ({fc})", annotation_position="top")
    fig.update_layout(
        title="Sensitivity — fleet size vs game value",
        xaxis_title="Number of aircraft", yaxis_title="Payoff",
        height=380, template="plotly_white",
        legend=dict(orientation="h", y=-0.2),
        margin=dict(t=60, l=50, r=20, b=50),
    )
    return fig


# =====================================================================
# HTML report
# =====================================================================

def _summary_cards(cfg: NavalConfig, res: dict, fc: dict) -> str:
    tgt = res["attacker_target"]
    cards = [
        ("Formulation", res["mode"]),
        ("Defender exp. utility", f"{res['defender_expected_utility']:+.3f}"),
        ("Attacker best target", f"B{tgt+1} ({cfg.classify(tgt)})"),
        ("Attacker max payoff", f"{res['attacker_payoff_max']:+.3f}"),
        ("Exp. damage if hit", f"{res['expected_damage_if_attacked_best']:.3f}"),
        ("Budget used",
         f"{res['hours_used_total']:.0f} / {res['hours_available']:.0f} h"
         f"  <span class='muted'>({res['budget_util_pct']:.1f}%)</span>"),
        ("Aircraft for 100%",
         f"{fc['aircraft_needed']} "
         f"<span class='delta'>({fc['additional_needed']:+d})</span>"),
    ]
    return ('<div class="cards">'
            + "".join(f'<div class="card"><div class="v">{v}</div>'
                      f'<div class="k">{k}</div></div>' for k, v in cards)
            + '</div>')


def _barrier_table(cfg: NavalConfig, res: dict) -> str:
    df = pd.DataFrame({
        "Barrier":          [f"B{j+1}" for j in range(cfg.num_barriers)],
        "Class":            [cfg.classify(j) for j in range(cfg.num_barriers)],
        "Value p_j":        res["priorities"],
        "Coverage x_j":     np.round(res["x"], 4),
        "Coverage %":       np.round(res["x"] * 100, 2),
        "Hours used":       np.round(res["hours_used_per_barrier"], 1),
        "Patrols/month":    np.round(res["x"] * cfg.patrols_for_full_cover_one_barrier, 1),
        "Attacker payoff":  np.round(res["attacker_payoff_each"], 3),
    })
    return df.to_html(index=False, classes="tbl", border=0, escape=False)


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
 <meta charset="utf-8">
 <title>Naval Patrolling — Stackelberg Optimizer</title>
 <script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
 <style>
  :root {{
    --bg:#f5f7fa; --fg:#1f2937; --card:#ffffff; --border:#e2e8f0;
    --accent:#264653; --muted:#6b7280; --delta:#d7263d;
  }}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--fg);
       font:14px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif}}
  header{{background:var(--accent);color:#fff;padding:18px 28px}}
  header h1{{margin:0 0 2px 0;font-size:20px;font-weight:600}}
  header p{{margin:0;opacity:.85;font-size:13px}}
  main{{max-width:1280px;margin:0 auto;padding:18px 22px 60px}}
  section{{background:var(--card);border:1px solid var(--border);
           border-radius:10px;padding:16px 18px;margin-bottom:16px}}
  section h2{{margin:0 0 10px;font-size:15px;font-weight:600;color:var(--accent)}}
  .row{{display:grid;grid-template-columns:3fr 2fr;gap:16px}}
  .row>section{{margin-bottom:0}}
  @media (max-width:900px){{.row{{grid-template-columns:1fr}}}}
  .cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px}}
  .card{{background:var(--bg);border:1px solid var(--border);
         border-radius:8px;padding:10px 12px}}
  .card .v{{font-size:17px;font-weight:600;color:var(--accent)}}
  .card .k{{font-size:11px;color:var(--muted);text-transform:uppercase;
            letter-spacing:.04em;margin-top:2px}}
  .delta{{color:var(--delta);font-weight:500}}
  .muted{{color:var(--muted);font-weight:400}}
  table.tbl{{border-collapse:collapse;width:100%;font-size:13px}}
  table.tbl th{{text-align:left;padding:8px 10px;background:#eef2f7;
                border-bottom:1px solid var(--border)}}
  table.tbl td{{padding:7px 10px;border-bottom:1px solid var(--border)}}
  pre.cfg{{background:#eef2f7;padding:10px 12px;border-radius:6px;
          font-size:12px;overflow-x:auto;margin:0}}
  .note{{color:var(--muted);font-size:12px;margin-top:6px}}
  .legend-dot{{display:inline-block;width:10px;height:10px;border-radius:2px;
               vertical-align:middle;margin-right:4px}}
 </style>
</head>
<body>
 <header>
  <h1>Naval Patrolling — Stackelberg Optimizer</h1>
  <p>{header_sub}</p>
 </header>
 <main>
  <section>
   <h2>Summary</h2>
   {summary_cards}
   <p class="note">
    <span class="legend-dot" style="background:#d7263d"></span>High priority
    &nbsp;&nbsp;<span class="legend-dot" style="background:#f4a261"></span>Medium
    &nbsp;&nbsp;<span class="legend-dot" style="background:#2a9d8f"></span>Low
   </p>
  </section>

  <div class="row">
   <section>
    <h2>Optimal coverage per barrier</h2>
    {fig_coverage}
   </section>
   <section>
    <h2>Aircraft-hour budget</h2>
    {fig_budget}
   </section>
  </div>

  <section>
   <h2>Attacker best response</h2>
   {fig_attacker}
   <p class="note">Attacker picks the barrier maximising their expected payoff.
    The dotted horizontal line is the attacker's best-response value;
    the outlined bar is the target they would strike.</p>
  </section>

  <section>
   <h2>Sample schedule</h2>
   {fig_schedule}
   <p class="note">One random realisation consistent with the optimal
    coverage (seed 42).  Solid segment = active 3-hour patrol;
    faded segment = 6-hour safe window.</p>
  </section>

  <section>
   <h2>Sensitivity — fleet size</h2>
   {fig_sensitivity}
   <p class="note">Re-solves the LP for each fleet size; lets you read off
    the minimum aircraft count that drives the attacker's payoff to zero
    (= 100% detection probability).</p>
  </section>

  <section>
   <h2>Per-barrier detail</h2>
   {barrier_table}
  </section>

  <section>
   <h2>Inputs used</h2>
   <pre class="cfg">{config_json}</pre>
  </section>
 </main>
</body>
</html>
"""


def build_html_report(cfg: NavalConfig, res: dict, fc: dict,
                      sched: pd.DataFrame, out_path: Path) -> Path:
    opts = dict(include_plotlyjs=False, full_html=False)
    html_cov  = pio.to_html(_coverage_figure(cfg, res), **opts)
    html_atk  = pio.to_html(_attacker_figure(cfg, res), **opts)
    html_bud  = pio.to_html(_budget_figure(cfg, res, fc), **opts)
    html_sch  = pio.to_html(_schedule_figure(cfg, sched), **opts)
    html_sens = pio.to_html(_sensitivity_figure(cfg), **opts)

    cfg_json = json.dumps({
        "num_aircraft": cfg.num_aircraft,
        "hours_per_aircraft_per_month": cfg.hours_per_aircraft_per_month,
        "num_barriers": cfg.num_barriers,
        "planning_days": cfg.planning_days,
        "patrol_hours": cfg.patrol_hours,
        "safe_hours": cfg.safe_hours,
        "formulation": cfg.formulation,
        "high_value": cfg.high_value,
        "medium_value": cfg.medium_value,
        "low_value": cfg.low_value,
        "high_barriers_1idx":   [b + 1 for b in cfg.high_barriers],
        "medium_barriers_1idx": [b + 1 for b in cfg.medium_barriers],
        "low_barriers_1idx":    [b + 1 for b in cfg.low_barriers],
    }, indent=2)

    header_sub = (
        f"{cfg.num_aircraft} aircraft · {cfg.num_barriers} barriers · "
        f"{cfg.planning_days}-day horizon · formulation: <b>{cfg.formulation}</b> "
        "· LP solved in &lt; 10 ms"
    )

    html = HTML_TEMPLATE.format(
        header_sub=header_sub,
        summary_cards=_summary_cards(cfg, res, fc),
        fig_coverage=html_cov,
        fig_budget=html_bud,
        fig_attacker=html_atk,
        fig_schedule=html_sch,
        fig_sensitivity=html_sens,
        barrier_table=_barrier_table(cfg, res),
        config_json=cfg_json,
    )
    out_path.write_text(html, encoding="utf-8")
    return out_path


# =====================================================================
# CLI
# =====================================================================

def parse_args(argv=None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Naval Patrolling Stackelberg Optimizer (compact LP).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument("--aircraft", type=int, default=22)
    ap.add_argument("--hours-per-aircraft", type=float, default=55.0)
    ap.add_argument("--barriers", type=int, default=10)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--patrol-hours", type=float, default=3.0)
    ap.add_argument("--safe-hours", type=float, default=6.0)
    ap.add_argument("--high-value", type=float, default=10.0)
    ap.add_argument("--medium-value", type=float, default=5.0)
    ap.add_argument("--low-value", type=float, default=1.0)
    ap.add_argument("--high-barriers", type=int, nargs="+",
                    default=[1, 2, 3, 4],
                    help="1-indexed ids of high-priority barriers")
    ap.add_argument("--medium-barriers", type=int, nargs="+",
                    default=[5, 6, 7])
    ap.add_argument("--low-barriers", type=int, nargs="+",
                    default=[8, 9, 10])
    ap.add_argument("--formulation", choices=["pure_damage", "zero_sum"],
                    default="pure_damage",
                    help="pure_damage: defender cost = p_j*(1-x_j); "
                         "zero_sum: attacker payoff = p_j*(1-2x_j)")
    ap.add_argument("--schedule-days", type=int, default=7,
                    help="days of schedule to render in the report")
    ap.add_argument("--out", type=Path, default=Path("naval_report.html"))
    ap.add_argument("--open", action="store_true",
                    help="open the HTML report in the default browser")
    return ap.parse_args(argv)


def config_from_args(args: argparse.Namespace) -> NavalConfig:
    return NavalConfig(
        num_aircraft=args.aircraft,
        hours_per_aircraft_per_month=args.hours_per_aircraft,
        num_barriers=args.barriers,
        planning_days=args.days,
        patrol_hours=args.patrol_hours,
        safe_hours=args.safe_hours,
        high_value=args.high_value,
        medium_value=args.medium_value,
        low_value=args.low_value,
        high_barriers=tuple(b - 1 for b in args.high_barriers),
        medium_barriers=tuple(b - 1 for b in args.medium_barriers),
        low_barriers=tuple(b - 1 for b in args.low_barriers),
        formulation=args.formulation,
    )


def print_summary(cfg: NavalConfig, res: dict, fc: dict, out_path: Path) -> None:
    print("\n=== Naval Patrol — Stackelberg Solver ===")
    print(f" Formulation:         {cfg.formulation}")
    print(f" Aircraft:            {cfg.num_aircraft}   "
          f"(hours budget {cfg.total_aircraft_hours:.0f})")
    print(f" Barriers:            {cfg.num_barriers}   "
          f"high={[b+1 for b in cfg.high_barriers]}, "
          f"med={[b+1 for b in cfg.medium_barriers]}, "
          f"low={[b+1 for b in cfg.low_barriers]}")
    print(f" Defender exp. util:  {res['defender_expected_utility']:+.4f}")
    print(f" Attacker best:       B{res['attacker_target']+1}  "
          f"(payoff {res['attacker_payoff_max']:+.4f})")
    print(f" Expected damage:     {res['expected_damage_if_attacked_best']:.4f}")
    print(f" Hours used / avail:  {res['hours_used_total']:.1f} / "
          f"{res['hours_available']:.1f}   ({res['budget_util_pct']:.1f}%)")
    print(f" Aircraft for 100%:   {fc['aircraft_needed']}   "
          f"(need +{fc['additional_needed']} over current)")
    print(f" Report:              {out_path.resolve()}")
    print("\n Per-barrier coverage:")
    for j in range(cfg.num_barriers):
        print(f"   B{j+1:>2} [{cfg.classify(j):>6}, val={res['priorities'][j]:>5.1f}]  "
              f"x = {res['x'][j]:.4f}  ({res['x'][j]*100:5.1f}% cov, "
              f"{res['hours_used_per_barrier'][j]:6.1f} h)")


def main(argv=None) -> None:
    args = parse_args(argv)
    cfg = config_from_args(args)
    res = solve_stackelberg(cfg)
    if not res["ok"]:
        print(f"ERROR: solver status = {res['status']}", file=sys.stderr)
        sys.exit(1)
    fc = aircraft_for_full_coverage(cfg)
    sched = build_sample_schedule(cfg, res["x"], days=args.schedule_days)
    out = build_html_report(cfg, res, fc, sched, args.out)
    print_summary(cfg, res, fc, out)
    if args.open:
        webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
