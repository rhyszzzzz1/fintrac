"""End-to-end flow diagram for FinTrac.

This single landscape diagram shows how a transaction moves through every
layer of the system, from user onboarding to final financial reports.

Layers (top → bottom):
    1. Actors (SME user, Admin, Khalti)
    2. Onboarding (Signup → OTP → KYC → Approval)
    3. Master data (Items, Warehouses, Relationships)
    4. Sales chain   (Quote → Order → Invoice → Credit note)
    5. Procurement   (PO → GRN → Bill → Debit note)
    6. Settlement    (Receipts, Payments, Khalti)
    7. Engine        (Atomic posting with journals + stock movements)
    8. Reports       (Trial bal, P&L, BS, Aging, Reconciliation)
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from matplotlib.patches import FancyBboxPatch, Rectangle, Circle

from _draw import (
    PALETTE, arrow, box, new_canvas, save, stick_actor, title,
)


# ---------------------------------------------------------------------------
# Helpers (specific to this diagram, kept local so we don't bloat _draw.py)
# ---------------------------------------------------------------------------

def _swim(ax, x, y, w, h, label, *, fc="#f1f5f9"):
    """Background swim-lane band with a left-edge label."""
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=PALETTE["line"], lw=0.6))
    ax.add_patch(Rectangle((x, y), 14, h, fc="white", ec=PALETTE["line"], lw=0.6))
    ax.text(x + 7, y + h / 2, label, ha="center", va="center",
            fontsize=10.5, color=PALETTE["muted"], weight="bold", rotation=90)


def _doc(ax, x, y, w, h, name, *, ec, fc):
    """Document box with a small tag indicating the artefact type."""
    box(ax, x, y, w, h, name, fc=fc, ec=ec, fontsize=9, weight="bold")


def _arrow(ax, p1, p2, **kw):
    kw.setdefault("color", PALETTE["muted"])
    kw.setdefault("lw", 1.0)
    arrow(ax, p1, p2, **kw)


# ---------------------------------------------------------------------------
# Main figure
# ---------------------------------------------------------------------------

def fig_end_to_end():
    # Wide landscape canvas. Aspect is non-equal so we can stretch
    # horizontally without making boxes square.
    fig, ax = new_canvas(17, 11, xlim=(0, 220), ylim=(0, 150),
                         equal_aspect=False)
    title(ax, "FinTrac — End-to-End System Flow", y=147)

    # ---- Lane geometry ----
    lane_x = 4
    lane_w = 214
    lanes = [
        ("Actors",        128, 14, "#eef2ff"),
        ("Onboarding",    110, 16, "#fefce8"),
        ("Master Data",    92, 14, "#ecfeff"),
        ("Sales",          72, 18, "#dbeafe"),
        ("Procurement",    52, 18, "#ccfbf1"),
        ("Settlement",     32, 18, "#fde68a"),
        ("Engine",         14, 16, "#fee2e2"),
        ("Reports",         0, 12, "#ede9fe"),
    ]

    for name, y, h, fc in lanes:
        _swim(ax, lane_x, y, lane_w, h, name, fc=fc)

    # ============================================================
    # Layer 1 — Actors
    # ============================================================
    stick_actor(ax, 38, 134, "SME User",  color=PALETTE["ink"])
    stick_actor(ax, 110, 134, "Admin",     color=PALETTE["ink"])
    box(ax, 178, 130, 30, 8, "Khalti",
        sub="Payment gateway",
        fc=PALETTE["danger_bg"], ec=PALETTE["danger"])

    # ============================================================
    # Layer 2 — Onboarding
    # ============================================================
    y = 114
    onboarding = [
        (22,  "Signup",           "name + email + password"),
        (54,  "Email OTP",        "6-digit code · 10 min TTL"),
        (86,  "Login",            "JWT issued, persisted"),
        (118, "KYC upload",       "Citizenship · PAN · Reg."),
        (150, "Admin review",     "Approve · Reject + reason"),
        (182, "Access granted",   "Sidebar + dashboard"),
    ]
    for x, name, sub in onboarding:
        box(ax, x, y, 28, 10, name, sub=sub,
            fc=PALETTE["warn_bg"], ec=PALETTE["warn"], fontsize=9)
    for i in range(len(onboarding) - 1):
        _arrow(ax, (onboarding[i][0] + 28, y + 5),
                   (onboarding[i + 1][0], y + 5))

    # User → Signup, Admin → KYC review
    _arrow(ax, (38, 130), (36, 124), curvature=0.0)
    _arrow(ax, (110, 130), (164, 124), curvature=-0.2)

    # ============================================================
    # Layer 3 — Master Data
    # ============================================================
    y = 96
    box(ax, 22, y, 56, 10, "Inventory master",
        sub="Items · Warehouses · Item-vendor",
        fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    box(ax, 86, y, 56, 10, "Relationships",
        sub="Customers · Vendors · Invitations",
        fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    box(ax, 150, y, 58, 10, "Chart of Accounts",
        sub="Codes · types · fiscal periods",
        fc=PALETTE["accent_bg"], ec=PALETTE["accent"])

    _arrow(ax, (50, 114), (50, 106))
    _arrow(ax, (114, 114), (114, 106))
    _arrow(ax, (178, 114), (178, 106))

    # ============================================================
    # Layer 4 — Sales chain
    # ============================================================
    y = 74
    sales_docs = [
        (22,  "Quote",          "draft → sent → accepted",  PALETTE["primary"]),
        (66,  "Sales Order",    "approved → fulfilled",     PALETTE["primary"]),
        (110, "Sales Invoice",  "draft → posted",           PALETTE["primary"]),
        (154, "Credit Note",    "post-document adjust",     PALETTE["primary"]),
    ]
    for x, name, sub, ec in sales_docs:
        box(ax, x, y, 40, 12, name, sub=sub,
            fc=PALETTE["primary_bg"], ec=ec, fontsize=9.5, weight="bold")
    sales_labels = ["convert", "issue", "if return"]
    for i in range(len(sales_docs) - 1):
        x0 = sales_docs[i][0] + 40
        x1 = sales_docs[i + 1][0]
        _arrow(ax, (x0, y + 6), (x1, y + 6))
        ax.text((x0 + x1) / 2, y + 13.4, sales_labels[i],
                ha="center", va="center", fontsize=8.5,
                color=PALETTE["muted"])

    # Master data flows into sales (customers, items)
    _arrow(ax, (50, 96),  (42, 86),  curvature=-0.2)
    _arrow(ax, (114, 96), (130, 86), curvature=0.2)

    # ============================================================
    # Layer 5 — Procurement chain
    # ============================================================
    y = 54
    proc_docs = [
        (22,  "Purchase Order",  "draft → approved → sent",  PALETTE["accent"]),
        (66,  "Goods Receipt",   "stock movement (in)",      PALETTE["accent"]),
        (110, "Purchase Bill",   "AP recognition · posted",  PALETTE["accent"]),
        (154, "Debit Note",      "vendor return adjust",     PALETTE["accent"]),
    ]
    for x, name, sub, ec in proc_docs:
        box(ax, x, y, 40, 12, name, sub=sub,
            fc=PALETTE["accent_bg"], ec=ec, fontsize=9.5, weight="bold")
    proc_labels = ["receive", "match", "if return"]
    for i in range(len(proc_docs) - 1):
        x0 = proc_docs[i][0] + 40
        x1 = proc_docs[i + 1][0]
        _arrow(ax, (x0, y + 6), (x1, y + 6))
        ax.text((x0 + x1) / 2, y + 13.4, proc_labels[i],
                ha="center", va="center", fontsize=8.5,
                color=PALETTE["muted"])

    _arrow(ax, (114, 96), (42, 66),  curvature=-0.25)
    _arrow(ax, (114, 96), (130, 66), curvature=0.0)

    # ============================================================
    # Layer 6 — Settlement
    # ============================================================
    y = 34
    box(ax, 22, y, 44, 12, "Customer Receipts",
        sub="Cash · Bank · Allocate to invoices",
        fc=PALETTE["warn_bg"], ec=PALETTE["warn"])
    box(ax, 76, y, 44, 12, "Vendor Payments",
        sub="Allocate to bills · advances",
        fc=PALETTE["warn_bg"], ec=PALETTE["warn"])
    box(ax, 130, y, 44, 12, "Khalti redirect",
        sub="pidx initiate → verify",
        fc=PALETTE["warn_bg"], ec=PALETTE["warn"])
    box(ax, 184, y, 24, 12, "Aging\n& Advances",
        fc=PALETTE["warn_bg"], ec=PALETTE["warn"], fontsize=9)

    # Khalti gateway → Khalti redirect step (only long arrow that survives)
    _arrow(ax, (193, 130), (152, 46), curvature=0.25)
    # Aging is a derived view of settlements/payments
    _arrow(ax, (174, 40), (184, 40))

    # ============================================================
    # Layer 7 — Accounting Engine
    # ============================================================
    y = 16
    box(ax, 22, y, 30, 12, "AccountingEngine",
        sub="BEGIN · validate · COMMIT",
        fc=PALETTE["danger_bg"], ec=PALETTE["danger"], weight="bold")
    box(ax, 60, y, 38, 12, "journal_entries + lines",
        sub="Σ debit = Σ credit  ·  immutable when posted",
        fc=PALETTE["danger_bg"], ec=PALETTE["danger"])
    box(ax, 106, y, 36, 12, "stock_movements",
        sub="Ledger-authoritative",
        fc=PALETTE["danger_bg"], ec=PALETTE["danger"])
    box(ax, 150, y, 26, 12, "audit_logs",
        sub="actor · before/after",
        fc=PALETTE["danger_bg"], ec=PALETTE["danger"])
    box(ax, 182, y, 26, 12, "Period guard",
        sub="open / closed",
        fc=PALETTE["danger_bg"], ec=PALETTE["danger"])

    # Each operational document (sales invoice, purchase bill, settlement)
    # triggers an atomic post. Show this as a single labelled "post bus" 
    # arrow pointing into the engine lane from above so we don't draw
    # multiple long arrows across lanes.
    ax.add_patch(FancyBboxPatch((10, 31), 200, 1.2,
                                boxstyle="round,pad=0.0,rounding_size=0.4",
                                fc=PALETTE["ink"], ec=PALETTE["ink"]))
    ax.text(110, 31.6, "post()  —  sales invoice • purchase bill • settlement → AccountingEngine",
            ha="center", va="center", color="white",
            fontsize=9, weight="bold")
    # Short feeder ticks from each source box into the bus
    for src_x, src_y, color in [
        (130, 74, PALETTE["primary"]),   # sales invoice
        (130, 54, PALETTE["accent"]),    # purchase bill
        (44,  34, PALETTE["warn"]),      # customer receipts
        (98,  34, PALETTE["warn"]),      # vendor payments
        (152, 34, PALETTE["warn"]),      # khalti redirect
    ]:
        _arrow(ax, (src_x, src_y), (src_x, 32.6), color=color, lw=1.2)

    # Engine writes (left-to-right inside the engine lane)
    _arrow(ax, (52, 22), (60, 22))
    _arrow(ax, (98, 22), (106, 22))
    _arrow(ax, (142, 22), (150, 22))
    _arrow(ax, (176, 22), (182, 22))
    # And the bus feeds the engine
    _arrow(ax, (37, 31), (37, 28), color=PALETTE["ink"], lw=1.4)

    # ============================================================
    # Layer 8 — Reports
    # ============================================================
    y = 2
    reports = [
        (22,  "Trial Balance"),
        (54,  "Profit & Loss"),
        (86,  "Balance Sheet"),
        (118, "AR / AP Aging"),
        (150, "Statements"),
        (178, "Reconciliation"),
    ]
    for x, name in reports:
        box(ax, x, y, 30, 8, name,
            fc=PALETTE["purple_bg"], ec=PALETTE["purple"],
            fontsize=9.5, weight="bold")

    # Engine → each report (single fan-out from journals)
    for x, _ in reports:
        _arrow(ax, (78, 16), (x + 15, 10), color=PALETTE["line"], lw=0.6,
               curvature=-0.05)

    # Legend strip
    legend_y = 142
    legend_items = [
        ("Onboarding",  PALETTE["warn"]),
        ("Master data", PALETTE["accent"]),
        ("Sales",       PALETTE["primary"]),
        ("Procurement", PALETTE["accent"]),
        ("Settlement",  PALETTE["warn"]),
        ("Engine",      PALETTE["danger"]),
        ("Reports",     PALETTE["purple"]),
    ]
    lx = 4
    for label, color in legend_items:
        ax.add_patch(Rectangle((lx, legend_y - 1), 4, 2.4, fc=color, ec=color))
        ax.text(lx + 5, legend_y + 0.2, label, fontsize=9,
                color=PALETTE["ink"], va="center")
        lx += 30

    return save(fig, "00_end_to_end_flow")


if __name__ == "__main__":
    print(fig_end_to_end())
