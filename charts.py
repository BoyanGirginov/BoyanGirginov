"""Rebuild the three profile graphics with Python 3.9+ and no dependencies.

Run python charts.py from any directory. Only the SVGs next to this file change.
See METHODS.md for data sources, definitions and reporting dates.
"""

import csv
from dataclasses import dataclass
from decimal import Decimal
from html import escape
from math import tau
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAPER, INK, SLATE = "#F8F6F0", "#161E2E", "#495466"
BLUE, RUST, LINE = "#244DE4", "#C44825", "#CED1CD"


@dataclass(frozen=True)
class Period:
    year: int
    months: int
    berkshire: Decimal
    index: Decimal

    @property
    def gap(self):
        return self.berkshire - self.index


def read_returns(path=HERE / "returns.csv"):
    """Read published percentages directly, preserving the tenths of a point."""
    with path.open(encoding="utf-8", newline="") as stream:
        rows = [
            Period(int(row["period_end"][:4]), int(row["months"]),
                   Decimal(row["berkshire_pct"]), Decimal(row["sp500_total_return_pct"]))
            for row in csv.DictReader(stream)
        ]
    if [r.year for r in rows] != list(range(1965, 2026)):
        raise ValueError("Expected one row per reporting period, 1965 through 2025.")
    if any(r.months != (15 if r.year == 1967 else 12) for r in rows):
        raise ValueError("Check the transition to calendar years in 1967.")
    return rows


class Chart:
    """Small, static SVG with an accessible text alternative."""

    def __init__(self, width, height, title, description, background=PAPER):
        self.items = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
            f"<title id=\"title\">{escape(title)}</title>",
            f"<desc id=\"desc\">{escape(description)}</desc>",
            f'<rect width="100%" height="100%" rx="14" fill="{background}"/>',
        ]

    def text(self, x, y, label, size, color=INK, bold=False, anchor="start", serif=False):
        family = "Georgia, serif" if serif else "Arial, sans-serif"
        weight = 700 if bold else 400
        self.items.append(
            f'<text x="{x:g}" y="{y:g}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" text-anchor="{anchor}" fill="{color}">'
            f'{escape(str(label))}</text>'
        )

    def rect(self, x, y, width, height, color, label=""):
        tip = f"<title>{escape(label)}</title>" if label else ""
        self.items.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{width:.2f}" height="{height:.2f}" '
            f'fill="{color}">{tip}</rect>'
        )

    def save(self, name):
        (HERE / name).write_bytes(("\n".join(self.items) + "\n</svg>\n").encode("utf-8"))


def performance(rows):
    title = "Berkshire vs. the S&P 500"
    wins = sum(r.gap > 0 for r in rows)
    losses = sum(r.gap < 0 for r in rows)
    description = (f"Berkshire led in {wins} reporting periods and trailed in {losses}. "
                   "Bars show Berkshire's return minus the index return, including dividends.")
    chart = Chart(1120, 508, title, description)
    chart.text(38, 65, title, 45, bold=True, serif=True)
    chart.text(40, 104, "Return gap in percentage points, 1965–2025", 24, SLATE)

    # Count all periods, even the very small leads that are hard to see on screen.
    for x, count, label, color in [(729, wins, "Berkshire wins", BLUE), (926, losses, "S&P 500 wins", RUST)]:
        chart.text(x, 68, count, 56, color, bold=True)
        chart.text(x, 102, label, 21, color, bold=True)

    zero, scale = 347, 1.94
    left, right = 87, 1076
    step = (right - left) / (len(rows) - 1)
    for tick in (100, 50, 0, -50):
        y = zero - tick * scale
        label = f"{tick:+d}".replace("-", "−") if tick else "0"
        chart.text(70, y + 7, label, 19, SLATE, anchor="end")
        chart.rect(left - 7, y, right - left + 14, 1, SLATE if tick == 0 else LINE)

    high = max(rows, key=lambda row: row.gap)
    low = min(rows, key=lambda row: row.gap)
    for i, row in enumerate(rows):
        x = left + i * step
        y = zero - float(row.gap) * scale
        color = BLUE if row.gap > 0 else RUST
        gap = f"{row.gap:+.1f}".replace("-", "−")
        chart.rect(x - 6.4, min(y, zero), 12.8, abs(y - zero), color,
                   f"{row.year} · {gap} percentage points")
        if i % 10 == 0:
            chart.text(x, 483, row.year, 21, SLATE, bold=True, anchor="middle")
        if row == high or row == low:
            y_label = y + (9 if row == high else 4)
            chart.rect(x + 12, y_label - 7, 23, 2, color)
            chart.text(x + 44, y_label, f"{row.year} · {gap}", 22, color, bold=True)
    chart.save("berkshire.svg")


def wealth():
    title = "The top 1%’s share of U.S. wealth"
    chart = Chart(550, 333, title, "The share grew from 22.8% in 1989 to 31.9% in 2025.", "#EDF1FF")
    chart.text(28, 43, "U.S. HOUSEHOLD WEALTH", 18, BLUE, bold=True)
    chart.text(28, 89, "Wealth held by the top 1%", 33, bold=True, serif=True)
    circumference = 72 * tau
    for x, period, share in ((147, "Q3 1989", 22.8), (403, "Q4 2025", 31.9)):
        for fill, length in (("#CFD8F5", 100), (BLUE, share)):
            chart.items.append(
                f'<circle cx="{x}" cy="193" r="72" fill="none" stroke="{fill}" '
                f'stroke-width="21" stroke-dasharray="{circumference * length / 100:.3f} '
                f'{circumference:.3f}" '
                f'transform="rotate(-90 {x} 193)"/>'
            )
        chart.text(x, 204, f"{share}%", 33, bold=True, anchor="middle")
        chart.text(x, 311, period, 21, SLATE, bold=True, anchor="middle")
    chart.save("wealth.svg")


def banks():
    # Total assets in trillions of U.S. dollars, rounded as in the published table.
    assets = [("ICBC", 7.3), ("Agricultural Bank of China", 6.8),
              ("China Construction Bank", 6.2), ("Bank of China", 5.3), ("JPMorgan Chase", 4.4)]
    title = "The largest banks by assets"
    chart = Chart(550, 333, title, "China's four largest banks lead the ranking, followed by JPMorgan Chase.",
                  "#FFF0E6")
    chart.text(28, 43, "GLOBAL BANKING   /   APRIL 2026", 18, RUST, bold=True)
    chart.text(28, 89, title, 34, bold=True, serif=True)
    for i, (name, value) in enumerate(assets):
        y = 131 + i * 42
        chart.text(28, y + 6, name, 18, INK, bold=True)
        chart.rect(284, y - 11, 163 * value / assets[0][1], 22, RUST if i < 4 else INK)
        chart.text(521, y + 7, f"${value:.1f}T", 21, INK, bold=True, anchor="end")
    chart.save("banks.svg")


if __name__ == "__main__":
    performance(read_returns())
    wealth()
    banks()
