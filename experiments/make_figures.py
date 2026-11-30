"""Figures for the report from results/*.csv. Usage: python -m experiments.make_figures"""
from __future__ import annotations

import csv
import os
import statistics as st
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

OUT = "report/figures"
SERIES = {"bfs": ("BFS", "#257de0", "o"), "astar_h1": ("A* + $h_1$", "#f47230", "s"),
          "astar_h2": ("A* + $h_2$", "#00b894", "^")}
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e5e5e5", "grid.linewidth": 0.6,
                     "lines.linewidth": 2, "lines.markersize": 4, "legend.frameon": False})


def load(path):
    return list(csv.DictReader(open(path))) if os.path.exists(path) else []


def by_opt(rows, key):
    g = defaultdict(list)
    for r in rows:
        g[int(r["opt"])].append(float(r[key]))
    xs = sorted(g)
    return xs, [st.median(g[x]) for x in xs]


def fig_db(rows):
    fig, axes = plt.subplots(1, 2, figsize=(7, 2.6))
    for s, (lab, c, m) in SERIES.items():
        xs, ys = by_opt(rows, s + "_expanded")
        axes[0].plot(xs, ys, color=c, marker=m, label=lab)
        xs, ys = by_opt(rows, s + "_time")
        axes[1].plot(xs, [y * 1000 for y in ys], color=c, marker=m, label=lab)
    axes[0].set(xlabel="optimal number of moves", ylabel="layouts expanded (median)", yscale="log")
    axes[1].set(xlabel="optimal number of moves", ylabel="wall-clock time, ms (median)", yscale="log")
    axes[0].legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(f"{OUT}/db_effort.pdf")


def fig_ratio(rows):
    fig, ax = plt.subplots(figsize=(3.4, 2.4))
    for s in ("astar_h1", "astar_h2"):
        lab, c, m = SERIES[s]
        g = defaultdict(list)
        for r in rows:
            g[int(r["opt"])].append(float(r[s + "_expanded"]) / max(1.0, float(r["bfs_expanded"])))
        xs = sorted(g)
        ax.plot(xs, [st.median(g[x]) for x in xs], color=c, marker=m, label=lab)
    ax.axhline(1, color="#9c9c9c", lw=1, ls="--")
    ax.set(xlabel="optimal number of moves", ylabel="expanded / BFS expanded", ylim=(0, 1.1))
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(f"{OUT}/db_ratio.pdf")


def fig_features(rows):
    fig, axes = plt.subplots(1, 3, figsize=(7, 2.3), sharey=True)
    for ax, key, lab in zip(axes, ("blockers", "k", "density"),
                            ("blockers of the target", "number of vehicles $k$", "density")):
        g = defaultdict(list)
        for r in rows:
            v = float(r[key])
            g[round(v, 2) if key == "density" else int(v)].append(int(r["opt"]))
        xs = sorted(x for x in g if len(g[x]) >= 5)
        ax.plot(xs, [st.median(g[x]) for x in xs], color="#257de0", marker="o")
        ax.fill_between(xs, [sorted(g[x])[len(g[x]) // 4] for x in xs],
                        [sorted(g[x])[3 * len(g[x]) // 4] for x in xs], color="#257de0", alpha=0.15, lw=0)
        ax.set(xlabel=lab)
    axes[0].set(ylabel="optimal moves")
    fig.tight_layout()
    fig.savefig(f"{OUT}/db_features.pdf")


def fig_scaling(rand, hard):
    fig, axes = plt.subplots(1, 2, figsize=(7, 2.6))
    for ax, rows, title, keep in ((axes[0], rand, "random layouts, density 0.6", lambda r: r["target_density"] == "0.6"),
                                  (axes[1], hard, "hardest layout of each component", lambda r: True)):
        for s in ("bfs", "astar_h2"):
            lab, c, m = SERIES[s]
            g = defaultdict(list)
            for r in rows:
                if keep(r) and r["bfs_capped"] == "False" and r["bfs_opt"] not in ("", "None"):
                    g[int(r["n"])].append(float(r[s + "_expanded"]) + 1)
            xs = sorted(x for x in g if len(g[x]) >= 3)
            if xs:
                ax.plot(xs, [st.median(g[x]) for x in xs], color=c, marker=m, label=lab)
        ax.set(xlabel="board size $n$ ($n\\times n$)", ylabel="layouts expanded + 1 (median)", yscale="log",
               title=title)
        ax.title.set_size(9)
        ax.xaxis.get_major_locator().set_params(integer=True)
    axes[0].legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(f"{OUT}/scaling.pdf")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    db = load("results/db_6x6.csv")
    fig_db(db)
    fig_ratio(db)
    fig_features(db)
    fig_scaling(load("results/scaling_random.csv"), load("results/scaling_hard.csv"))
    print("figures written to", OUT)
