import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUTPUT = BASE / "documentation"
OUTPUT.mkdir(exist_ok=True)

fig, ax = plt.subplots(figsize=(14, 12))
fig.patch.set_facecolor("#F4F7FB")
ax.set_xlim(0, 14)
ax.set_ylim(0, 14)
ax.axis("off")


def box(x, y, w, h, label, color):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.08,rounding_size=0.15",
        facecolor=color,
        edgecolor="white",
        linewidth=1.5
    )
    ax.add_patch(patch)

    ax.text(
        x + w / 2, y + h / 2,
        label,
        ha="center",
        va="center",
        fontsize=11,
        fontweight="bold",
        color="white"
    )


def arrow(x1, y1, x2, y2):
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(
            arrowstyle="-|>",
            color="#64748B",
            lw=1.8
        )
    )


# Title

ax.text(
    7, 13.5,
    "BANKING TRANSACTION INTELLIGENCE",
    ha="center",
    fontsize=21,
    fontweight="bold",
    color="#142D4E"
)

ax.text(
    7, 13.05,
    "HCLTech Hackathon - Day 02 | System Architecture",
    ha="center",
    fontsize=12,
    color="#475569"
)

# Input datasets

box(0.5, 11.7, 3, 0.9, "Customer Master", "#2563EB")
box(3.85, 11.7, 3, 0.9, "Account Master", "#2563EB")
box(7.2, 11.7, 3, 0.9, "Branch Master", "#2563EB")
box(10.55, 11.7, 3, 0.9, "Transaction Logs", "#2563EB")

# Processing

box(
    4.5, 10, 5, 1,
    "Python ETL and Data Quality\nMembers 1 and 2",
    "#0F766E"
)

for x in [2, 5.35, 8.7, 12.05]:
    arrow(x, 11.7, 7, 11)

# Cleaned and rejected datasets

box(
    4.5, 8.3, 5, 1,
    "Cleaned Banking Datasets",
    "#15803D"
)

box(
    10.2, 8.3, 3.2, 1,
    "Invalid and\nIncomplete Records",
    "#B91C1C"
)

arrow(7, 10, 7, 9.3)
arrow(9.5, 10.3, 11.8, 9.3)

# Database

box(
    1, 6.4, 5.5, 1.1,
    "MySQL Banking Transaction System\nMember 3",
    "#1E40AF"
)

arrow(6, 8.3, 3.75, 7.5)

# Risk detection

box(
    7.5, 6.4, 5.5, 1.1,
    "Suspicious Activity Detection\n7 Rules - Member 4",
    "#7C3AED"
)

arrow(8, 8.3, 10.25, 7.5)

# Investigation outputs

box(
    1, 4.6, 5.5, 1,
    "SQL Investigation Reports\n15 Business Queries",
    "#0369A1"
)

box(
    7.5, 4.6, 5.5, 1,
    "Risk Classification Reports\nLow | Medium | High",
    "#9333EA"
)

arrow(3.75, 6.4, 3.75, 5.6)
arrow(10.25, 6.4, 10.25, 5.6)

# Power BI

box(
    4, 2.7, 6, 1.2,
    "Power BI Dashboard - Member 5\n"
    "Transaction | Account | Risk Monitoring",
    "#B45309"
)

arrow(3.75, 4.6, 6, 3.9)
arrow(10.25, 4.6, 8, 3.9)

# Direct database connection to Power BI
ax.plot(
    [1, 0.35, 0.35],
    [6.95, 6.95, 3.3],
    color="#64748B",
    linewidth=1.8
)
arrow(0.35, 3.3, 4, 3.3)

# Final output

box(
    4, 0.9, 6, 1,
    "Banking Investigation Reports",
    "#142D4E"
)

arrow(7, 2.7, 7, 1.9)

plt.savefig(
    OUTPUT / "architecture_diagram.png",
    dpi=300,
    bbox_inches="tight",
    facecolor=fig.get_facecolor()
)

plt.close()

print("Architecture diagram generated successfully!")
print("Saved to:", OUTPUT / "architecture_diagram.png")