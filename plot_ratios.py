"""Plot USA vs. India Nominal and PPP GDP per Capita ratios from README.md."""

from pathlib import Path
import re
import matplotlib.pyplot as plt


def parse_readme_table(readme_path: Path) -> tuple[list[int], list[float], list[float]]:
    """Extract years, nominal ratios, and PPP ratios from the README markdown table."""
    years: list[int] = []
    nominal_ratios: list[float] = []
    ppp_ratios: list[float] = []

    row_pattern = re.compile(
        r"^\|\s*\*\*(\d{4})\*\*.*?\|\s*\*\*([\d.]+)x\*\*\s*\|\s*\*\*([\d.]+)x\*\*\s*\|$"
    )

    for line in readme_path.read_text(encoding="utf-8").splitlines():
        match = row_pattern.match(line.strip())
        if match:
            years.append(int(match.group(1)))
            nominal_ratios.append(float(match.group(2)))
            ppp_ratios.append(float(match.group(3)))

    if not years:
        raise ValueError(f"No data rows found in {readme_path}")

    return years, nominal_ratios, ppp_ratios


def plot_series(
    ax: plt.Axes,
    years: list[int],
    values: list[float],
    title: str,
    color: str,
    ylabel: str,
) -> None:
    """Plot a ratio series with 2026–2050 projections styled as dashed lines."""
    split_idx = years.index(2025) if 2025 in years else len(years) - 1
    actual_years = years[: split_idx + 1]
    actual_vals = values[: split_idx + 1]
    proj_years = years[split_idx:]
    proj_vals = values[split_idx:]

    ax.plot(
        actual_years,
        actual_vals,
        color=color,
        linewidth=2.2,
        marker="o",
        markersize=4,
        label="Actual (2001–2025)",
    )
    ax.plot(
        proj_years,
        proj_vals,
        color=color,
        linewidth=2.2,
        linestyle="--",
        marker="o",
        markersize=4,
        markerfacecolor="white",
        markeredgewidth=1.5,
        label="Projected (2026–2050)",
    )

    # Annotate key milestone years (start and every 5 years) to keep 50-year chart clean
    for idx, (year, val) in enumerate(zip(years, values)):
        if year == years[0] or year % 5 == 0:
            y_offset = 7 if idx % 2 == 0 else -12
            ax.annotate(
                f"{val:.1f}x",
                xy=(year, val),
                xytext=(0, y_offset),
                textcoords="offset points",
                ha="center",
                fontsize=7.5,
                fontweight="bold",
                color=color,
            )

    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Year", fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xticks(range(years[0], years[-1] + 1, 5))
    ax.tick_params(axis="x", rotation=45)
    for label in ax.get_xticklabels():
        label.set_ha("right")
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")


def main() -> None:
    repo_root = Path(__file__).resolve().parent
    readme_path = repo_root / "README.md"
    output_path = repo_root / "assets" / "gdp_per_capita_ratio.png"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    years, nominal_ratios, ppp_ratios = parse_readme_table(readme_path)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.2), dpi=200)
    fig.suptitle(
        "USA vs. India GDP per Capita Ratio (2001–2050)",
        fontsize=14,
        fontweight="bold",
        y=0.98,
    )

    plot_series(
        ax1,
        years,
        nominal_ratios,
        title="Nominal Ratio (US : India)",
        color="#1f77b4",
        ylabel="Ratio (x)",
    )
    plot_series(
        ax2,
        years,
        ppp_ratios,
        title="PPP Ratio (US : India)",
        color="#d95f02",
        ylabel="Ratio (x)",
    )

    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(output_path, bbox_inches="tight")
    plt.show()
    plt.close(fig)
    print(f"Saved plot to {output_path}")


if __name__ == "__main__":
    main()
