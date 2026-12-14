from pathlib import Path
import csv
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
BLUE, GOLD, TEAL, INK = "#21559a", "#b75519", "#00816d", "#142e48"


def canvas(*args, **kwargs):
    plt.rcParams.update(
        {
            "font.size": 11,
            "axes.titlesize": 13,
            "axes.titleweight": "bold",
            "axes.titlepad": 12,
            "axes.labelpad": 6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#9cacba",
            "axes.labelcolor": INK,
            "axes.axisbelow": True,
            "axes.grid": True,
            "grid.color": "#e6edf2",
            "text.color": INK,
            "xtick.color": INK,
            "ytick.color": INK,
            "legend.fontsize": 10,
            "legend.frameon": False,
            "lines.linewidth": 2.2,
            "lines.markersize": 5,
            "xtick.direction": "out",
            "ytick.direction": "out",
        }
    )
    return plt.subplots(*args, **kwargs, layout="constrained")


def save(fig, name):
    (ROOT / "figures").mkdir(exist_ok=True)
    fig.savefig(
        ROOT / "figures" / (name + ".png"),
        dpi=170,
        facecolor="white",
        bbox_inches="tight",
        pad_inches=0.16,
    )
    plt.close(fig)


def table(name, header, rows):
    (ROOT / "results").mkdir(exist_ok=True)
    with (ROOT / "results" / (name + ".csv")).open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header.split(","))
        writer.writerows(rows)


from transport import slab, binomial_se


def run():
    with (ROOT / "data/skirt.csv").open() as handle:
        adaptive, uniform = list(csv.DictReader(handle))
    ratios = []
    for field in ("elapsed_s", "peak_memory_gb"):
        ratios.append((field, f"{float(uniform[field])/float(adaptive[field]):.6f}"))
    table("grid_comparison", "quantity,cartesian_over_octree", ratios)
    taus = np.array([0.1, 0.25, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4, 5])
    n = 100_000
    rows = []
    for j, tau in enumerate(taus):
        budget = slab(tau, 0.65, n, seed=310 + j)
        f = budget.fractions()
        p = np.exp(-tau)
        residual = (f[0] - p) / binomial_se(p, n)
        rows.append((tau, n, 310 + j, *f, p, residual))
    table(
        "budget",
        "tau,packets,seed,direct,scattered_forward,reflected,absorbed,exact_direct,standardised_residual",
        rows,
    )
    y = np.array(rows)[:, 3:7].T
    fig, (a, b) = canvas(1, 2, figsize=(11, 4.35))
    a.stackplot(taus, y, colors=[BLUE, "#71afd7", TEAL, "#da8343"], alpha=0.94)
    a.set(
        xlabel=r"Optical thickness  $\tau$",
        ylabel="Fraction of incident packets",
        xlim=(0.1, 5),
        ylim=(0, 1),
    )
    a.set_title("Packet fates  ·  albedo 0.65", loc="left")
    for x, z, label, col in [
        (0.57, 0.21, "Direct", "white"),
        (3.85, 0.13, "Reflected", "white"),
        (3.2, 0.69, "Absorbed", INK),
    ]:
        a.text(x, z, label, ha="center", color=col, fontsize=10, weight="bold")
    a.annotate(
        "Scattered forward",
        xy=(1.5, 0.28),
        xytext=(2.3, 0.52),
        arrowprops=dict(arrowstyle="->", color=INK, lw=1.3),
        color=INK,
        fontsize=10,
        weight="bold",
    )
    t = np.linspace(0.05, 5, 120)
    b.semilogy(t, np.exp(-t), color=GOLD, label="Analytical attenuation")
    b.errorbar(
        taus,
        y[0],
        yerr=[2 * binomial_se(p, n) for p in np.exp(-taus)],
        fmt="o",
        mfc="white",
        mec=BLUE,
        ecolor=BLUE,
        capsize=3,
        label=r"Monte Carlo  $\pm 2$ SE",
    )
    b.set(xlabel=r"Optical thickness  $\tau$", ylabel="Unscattered transmission")
    b.set_title("Direct beam", loc="left")
    b.legend(loc="upper right")
    save(fig, "transport")


if __name__ == "__main__":
    run()
