"""Top-level overview figures: architecture, ERD, functional decomposition,
technology stack, iterative delivery, similar systems comparison, Gantt."""

from __future__ import annotations

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from _draw import (
    PALETTE, arrow, box, caption, header_strip, new_canvas,
    save, swimlane, title, stick_actor, terminator, decision,
)
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
import matplotlib.patches as mpatches


# ---------------------------------------------------------------------------
# 01 — System Architecture
# ---------------------------------------------------------------------------

def fig_architecture():
    fig, ax = new_canvas(11, 8.2, xlim=(0, 110), ylim=(0, 82))
    title(ax, "FinTrac — Three-Layer System Architecture", y=80)

    # Client / Frontend layer
    header_strip(ax, 6, 68, 98, "Client Layer — React 18 + TypeScript + Vite + Tailwind",
                 fc=PALETTE["primary"])
    box(ax, 9, 55, 18, 11,  "Pages",
        sub="Sales, Procurement,\nInventory, Reports",
        fc=PALETTE["primary_bg"], ec=PALETTE["primary"])
    box(ax, 30, 55, 18, 11, "Document Editor",
        sub="Reusable workflow\ncomponents",
        fc=PALETTE["primary_bg"], ec=PALETTE["primary"])
    box(ax, 51, 55, 18, 11, "Hooks + TanStack",
        sub="Caching &\nmutations",
        fc=PALETTE["primary_bg"], ec=PALETTE["primary"])
    box(ax, 72, 55, 14, 11, "Auth Context",
        sub="JWT in\nlocalStorage",
        fc=PALETTE["primary_bg"], ec=PALETTE["primary"])
    box(ax, 88, 55, 14, 11, "api.ts Client",
        sub="fetch wrapper,\ntimeouts",
        fc=PALETTE["primary_bg"], ec=PALETTE["primary"])

    # Network
    box(ax, 30, 47, 50, 5, "HTTPS  /  Vite Dev-Proxy   →   /api  •  /uploads",
        fc="white", ec=PALETTE["muted"], fontsize=10, weight="bold")

    # Backend
    header_strip(ax, 6, 38, 98, "Server Layer — Express 5 (Node.js, port 5000)",
                 fc=PALETTE["accent"])
    box(ax, 9, 25, 16, 11, "Routes",
        sub="Auth, KYC,\nDocuments, Reports",
        fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    box(ax, 28, 25, 16, 11, "Controllers",
        sub="Request\nhandlers",
        fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    box(ax, 47, 25, 18, 11, "Services & Engine",
        sub="AccountingEngine,\nJournal, Inventory…",
        fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    box(ax, 68, 25, 16, 11, "Validators / MW",
        sub="Auth, audit,\nposting period",
        fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    box(ax, 87, 25, 15, 11, "Models / Repos",
        sub="mysql2/promise\ntransactions",
        fc=PALETTE["accent_bg"], ec=PALETTE["accent"])

    # External services
    box(ax, 9, 14, 22, 8, "SMTP (Gmail)",
        sub="Signup OTP",
        fc=PALETTE["warn_bg"], ec=PALETTE["warn"])
    box(ax, 34, 14, 22, 8, "Khalti Gateway",
        sub="Vendor payments",
        fc=PALETTE["warn_bg"], ec=PALETTE["warn"])
    box(ax, 59, 14, 22, 8, "Local /uploads",
        sub="KYC documents",
        fc=PALETTE["warn_bg"], ec=PALETTE["warn"])

    # Database
    header_strip(ax, 6, 7, 98, "Data Layer — MySQL 8 / MariaDB (multi-tenant by company_id)",
                 fc=PALETTE["purple"])
    box(ax, 8, 1, 96, 5,
        "companies • users • chart_of_accounts • items • warehouses • "
        "sales_invoices • purchase_bills • payments • journal_entries • audit_logs",
        fc=PALETTE["purple_bg"], ec=PALETTE["purple"], fontsize=9)

    # Arrows
    arrow(ax, (55, 55), (55, 52), color=PALETTE["muted"], lw=1.0)
    arrow(ax, (55, 47), (55, 40), color=PALETTE["muted"], lw=1.0)
    arrow(ax, (55, 25), (55, 12), color=PALETTE["muted"], lw=1.0)
    arrow(ax, (55, 12), (55, 7), color=PALETTE["muted"], lw=1.0)

    return save(fig, "01_architecture")


# ---------------------------------------------------------------------------
# 02 — ERD (key tables)
# ---------------------------------------------------------------------------

def _entity(ax, x, y, w, h, name, fields, *, fc=PALETTE["primary_bg"], ec=PALETTE["primary"]):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1,rounding_size=0.6",
                                fc=fc, ec=ec, lw=1.0))
    name_lines = name.count("\n") + 1
    header_h = 1.6 + 1.4 * name_lines
    ax.add_patch(Rectangle((x, y + h - header_h), w, header_h, fc=ec, ec=ec))
    ax.text(x + w / 2, y + h - header_h / 2, name, ha="center", va="center",
            color="white", weight="bold", fontsize=10)
    fy = y + h - header_h - 1.6
    for f in fields:
        marker = ""
        if f.startswith("*"):
            marker, f = "PK ", f[1:]
        elif f.startswith("#"):
            marker, f = "FK ", f[1:]
        ax.text(x + 0.8, fy, marker, fontsize=7.5, color=PALETTE["muted"], weight="bold")
        ax.text(x + 3.4, fy, f, fontsize=8.4, color=PALETTE["ink"])
        fy -= 1.6


def fig_erd():
    fig, ax = new_canvas(13.5, 9, xlim=(0, 135), ylim=(0, 90))
    title(ax, "FinTrac — Entity Relationship Diagram (core tables)", y=88)

    # row 1
    _entity(ax, 2, 64, 22, 20, "companies", [
        "*id", "legal_name", "base_currency", "fiscal_year_start"
    ], fc=PALETTE["purple_bg"], ec=PALETTE["purple"])
    _entity(ax, 30, 64, 24, 20, "users", [
        "*id", "#company_id", "email", "password_hash", "role"
    ], fc=PALETTE["purple_bg"], ec=PALETTE["purple"])
    _entity(ax, 60, 64, 24, 20, "chart_of_accounts", [
        "*id", "#company_id", "account_code", "account_type", "normal_balance"
    ], fc=PALETTE["purple_bg"], ec=PALETTE["purple"])
    _entity(ax, 90, 64, 24, 20, "fiscal_periods", [
        "*id", "#company_id", "period_name", "start_date", "end_date", "status"
    ], fc=PALETTE["purple_bg"], ec=PALETTE["purple"])

    # row 2 — relationships & items
    _entity(ax, 2, 36, 24, 22, "business_relationships", [
        "*id", "#company_id", "#counterparty_id", "role (buyer/seller)", "status"
    ], fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    _entity(ax, 30, 36, 22, 22, "items", [
        "*id", "#company_id", "sku", "name", "tracks_stock"
    ], fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    _entity(ax, 56, 36, 22, 22, "warehouses", [
        "*id", "#company_id", "code", "name"
    ], fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    _entity(ax, 82, 36, 32, 22, "stock_movements", [
        "*id", "#company_id", "#item_id", "#warehouse_id",
        "qty_signed", "source_doc_type", "#source_doc_id"
    ], fc=PALETTE["accent_bg"], ec=PALETTE["accent"])

    # row 3 — documents & journals
    _entity(ax, 2, 6, 24, 26, "sales_invoices", [
        "*id", "#company_id", "#customer_id", "doc_no",
        "status", "subtotal", "tax_total", "grand_total", "due_date"
    ], fc=PALETTE["primary_bg"], ec=PALETTE["primary"])
    _entity(ax, 30, 6, 22, 26, "purchase_bills", [
        "*id", "#company_id", "#vendor_id", "doc_no",
        "status", "subtotal", "tax_total", "grand_total"
    ], fc=PALETTE["primary_bg"], ec=PALETTE["primary"])
    _entity(ax, 56, 6, 24, 26, "payments &\npayment_allocations", [
        "*id", "#company_id", "direction (in/out)",
        "method", "amount", "#document_id", "applied_amount"
    ], fc=PALETTE["warn_bg"], ec=PALETTE["warn"])
    _entity(ax, 84, 6, 30, 26, "journal_entries +\njournal_lines", [
        "*id", "#company_id", "#fiscal_period_id",
        "status (draft/posted/void)", "source_doc",
        "lines.account_id", "lines.debit / credit"
    ], fc=PALETTE["danger_bg"], ec=PALETTE["danger"])

    # Relationships (1:N indicated via crowsfeet symbol substitute)
    def rel(p1, p2, label=None):
        arrow(ax, p1, p2, color=PALETTE["muted"], lw=1.0, style="-", label=label,
              label_off=(0, 0.2))

    rel((24, 74), (30, 74), "1..N")
    rel((24, 70), (60, 70), "1..N")
    rel((24, 66), (90, 66), "1..N")
    rel((14, 64), (14, 58), "1..N")
    rel((14, 36), (14, 32), "1..N")
    rel((14, 58), (30, 47))
    rel((52, 47), (56, 47))
    rel((52, 47), (82, 47))
    rel((41, 36), (41, 32), "stock items")
    rel((26, 19), (84, 19), "GL")
    rel((52, 19), (84, 19), "GL")
    rel((68, 19), (84, 19), "GL")

    return save(fig, "02_erd")


# ---------------------------------------------------------------------------
# 03 — Functional Decomposition
# ---------------------------------------------------------------------------

def fig_funcdecomp():
    fig, ax = new_canvas(13, 8, xlim=(0, 130), ylim=(0, 70))
    title(ax, "FinTrac — Functional Decomposition", y=68)

    # root
    box(ax, 55, 56, 20, 7, "FinTrac SME\nPlatform",
        fc=PALETTE["ink"], ec=PALETTE["ink"], text_color="white", weight="bold")

    # level 1
    subsystems = [
        ("Auth &\nKYC",              PALETTE["primary"]),
        ("Business\nRelationships",  PALETTE["accent"]),
        ("Inventory &\nWarehouses",  PALETTE["warn"]),
        ("Sales &\nReceivables",     PALETTE["primary"]),
        ("Procurement &\nPayables",  PALETTE["accent"]),
        ("Settlements\n& Payments",  PALETTE["purple"]),
        ("Accounting &\nReports",    PALETTE["danger"]),
    ]

    width = 16
    gap = 2
    total = len(subsystems) * width + (len(subsystems) - 1) * gap
    x0 = (130 - total) / 2

    centers = []
    for i, (name, color) in enumerate(subsystems):
        x = x0 + i * (width + gap)
        box(ax, x, 38, width, 8, name, fc="white", ec=color, weight="bold")
        centers.append((x + width / 2, 46))
        arrow(ax, (65, 56), (x + width / 2, 46), color=PALETTE["muted"], lw=0.8)

    # level 2 detail under each
    details = [
        ["Signup OTP", "Login JWT", "KYC upload", "Admin review"],
        ["Invitations", "Buyer / seller", "Legacy compat", "Master data"],
        ["Items", "Warehouses", "Movements", "Adjustments", "Transfers"],
        ["Quotes", "Orders", "Invoices", "Credit notes"],
        ["POs", "Goods receipts", "Bills", "Debit notes"],
        ["Incoming", "Outgoing", "Allocations", "Advances", "Khalti"],
        ["Engine", "Journals", "Trial bal.", "P&L", "Balance Sheet", "Aging", "Reconciliation"],
    ]

    for (cx, _), items, (_, color) in zip(centers, details, subsystems):
        y = 32
        for item in items:
            box(ax, cx - 8, y, 16, 3, item, fc="white", ec=color, fontsize=8.5)
            y -= 4

    return save(fig, "03_func_decomp")


# ---------------------------------------------------------------------------
# 04 — Technology Stack
# ---------------------------------------------------------------------------

def fig_tech_stack():
    fig, ax = new_canvas(13, 7.5, xlim=(0, 140), ylim=(0, 60))
    title(ax, "Technology Stack and Tooling", y=58)

    layers = [
        ("Frontend",   ["React 18", "TypeScript", "Vite", "Tailwind CSS",
                        "shadcn/ui", "TanStack Query", "React Router", "Recharts"],
         PALETTE["primary"], PALETTE["primary_bg"]),
        ("Backend",    ["Express 5", "Node.js", "JWT", "bcryptjs",
                        "multer", "nodemailer"],
         PALETTE["accent"], PALETTE["accent_bg"]),
        ("Data",       ["MySQL 8", "mysql2/promise",
                        "SQL Migrations", "Transactional posting"],
         PALETTE["purple"], PALETTE["purple_bg"]),
        ("Tooling",    ["npm / bun", "ESLint", "Node test runner",
                        "Git / GitHub", "VS Code", "Puppeteer"],
         PALETTE["warn"], PALETTE["warn_bg"]),
        ("External",   ["Gmail SMTP", "Khalti gateway",
                        "Local /uploads"],
         PALETTE["danger"], PALETTE["danger_bg"]),
    ]

    y = 50
    # Available width for items per row = 140 - 22 - 2 = 116
    avail = 116
    for label, items, ec, fc in layers:
        box(ax, 2, y, 18, 7, label, fc=ec, ec=ec, text_color="white", weight="bold")
        # divide items equally so they never overlap
        item_w = avail / len(items) - 1.4
        x = 22
        for it in items:
            box(ax, x, y, item_w, 6, it, fc=fc, ec=ec, fontsize=9)
            x += item_w + 1.4
        y -= 9

    return save(fig, "04_tech_stack")


# ---------------------------------------------------------------------------
# 05 — Iterative Delivery Strategy
# ---------------------------------------------------------------------------

def fig_iterative_delivery():
    fig, ax = new_canvas(14, 6, xlim=(0, 140), ylim=(0, 55))
    title(ax, "Iterative Delivery Strategy — Sprint Themes", y=52)

    sprints = [
        ("Sprint 1\nFoundation",        "Auth, KYC,\nproject setup",            PALETTE["primary"]),
        ("Sprint 2\nMaster Data",       "Items, warehouses,\nrelationships",    PALETTE["accent"]),
        ("Sprint 3\nSales Workflow",    "Quotes → Orders\n→ Invoices",          PALETTE["primary"]),
        ("Sprint 4\nProcure-to-Pay",    "POs → Receipts\n→ Bills",              PALETTE["accent"]),
        ("Sprint 5\nAccounting Engine", "Journals, tax,\nCOGS",                 PALETTE["danger"]),
        ("Sprint 6\nSettlements",       "Payments, allocations,\nKhalti",       PALETTE["purple"]),
        ("Sprint 7\nReports & Harden",  "Trial Bal, P&L, BS,\nreconciliation",  PALETTE["warn"]),
    ]

    n = len(sprints)
    w = 18
    gap = 1.4
    x = (140 - (n * w + (n - 1) * gap)) / 2

    centers = []
    for i, (title_t, desc, color) in enumerate(sprints):
        box(ax, x, 30, w, 12, title_t, fc="white", ec=color, weight="bold", fontsize=10)
        ax.text(x + w / 2, 23, desc, ha="center", va="center",
                fontsize=8.5, color=PALETTE["muted"])
        centers.append((x + w / 2, 30))
        x += w + gap

    # Continuous bar at bottom
    ax.add_patch(FancyBboxPatch((6, 8), 128, 6,
                                boxstyle="round,pad=0.1,rounding_size=1.6",
                                fc=PALETTE["ink"], ec=PALETTE["ink"]))
    ax.text(70, 11, "Continuous: tests • code review • refactors • documentation",
            ha="center", va="center", color="white", fontsize=10, weight="bold")

    # arrows between sprints
    for i in range(n - 1):
        x1 = centers[i][0] + w / 2
        x2 = centers[i + 1][0] - w / 2
        arrow(ax, (x1, 36), (x2, 36), color=PALETTE["muted"], lw=1.0)

    return save(fig, "05_iterative_delivery")


# ---------------------------------------------------------------------------
# 06 — Gantt chart (project management evidence)
# ---------------------------------------------------------------------------

def fig_gantt():
    fig, ax = plt.subplots(figsize=(12, 6))
    tasks = [
        ("Project planning & literature review",   0,   3, PALETTE["muted"]),
        ("System design & wireframes",             2,   3, PALETTE["primary"]),
        ("Sprint 1 — Auth, KYC, scaffolding",      3,   3, PALETTE["primary"]),
        ("Sprint 2 — Master data & relationships", 5,   3, PALETTE["accent"]),
        ("Sprint 3 — Sales workflow",              7,   4, PALETTE["primary"]),
        ("Sprint 4 — Procurement workflow",        10,  4, PALETTE["accent"]),
        ("Sprint 5 — Accounting engine",           13,  5, PALETTE["danger"]),
        ("Sprint 6 — Settlements & Khalti",        17,  4, PALETTE["purple"]),
        ("Sprint 7 — Reports & reconciliation",    20,  4, PALETTE["warn"]),
        ("Testing (automated + manual)",           6,   18, PALETTE["accent"]),
        ("Report writing",                         12,  14, PALETTE["muted"]),
        ("Final hardening & submission",           24,  4, PALETTE["ink"]),
    ]
    # Plot top -> bottom
    tasks_rev = list(reversed(tasks))
    yticks = []
    ylabels = []
    for i, (name, start, dur, color) in enumerate(tasks_rev):
        ax.barh(i, dur, left=start, height=0.55, color=color, alpha=0.85, edgecolor="white")
        ax.text(start + dur / 2, i, f"{dur}w", ha="center", va="center",
                color="white", fontsize=8.5, weight="bold")
        yticks.append(i)
        ylabels.append(name)

    ax.set_yticks(yticks)
    ax.set_yticklabels(ylabels, fontsize=9)
    ax.set_xlabel("Week of project (relative)")
    ax.set_xlim(0, 30)
    ax.set_xticks(range(0, 31, 2))
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("FinTrac — Indicative Gantt Chart", fontsize=13, weight="bold",
                 color=PALETTE["ink"], pad=12)

    fig.tight_layout()
    return save(fig, "06_gantt")


if __name__ == "__main__":
    for fn in (fig_architecture, fig_erd, fig_funcdecomp, fig_tech_stack,
               fig_iterative_delivery, fig_gantt):
        print(fn())
