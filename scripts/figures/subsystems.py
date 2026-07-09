"""Per-subsystem UML diagrams and wireframes for FinTrac report.

Subsystems (matching report headings 5.3 – 5.9):
  auth        — Authentication, User Profile, KYC
  rel         — Business Relationships and Master Data
  inv         — Inventory and Stock Control
  sales       — Sales Documents and Receivables
  proc        — Procurement Documents and Payables
  settle      — Payments, Settlements and Allocation
  acct        — Accounting Engine and Financial Reporting

For each subsystem the script emits four PNGs into docs/figures:
  <key>_usecase.png   <key>_activity.png   <key>_sequence.png   <key>_wireframe.png
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, Ellipse, Polygon

from _draw import (
    PALETTE, arrow, box, header_strip, lifeline, msg, new_canvas, save,
    stick_actor, swimlane, title, use_case, boundary_box, decision, terminator,
)


# ---------------------------------------------------------------------------
# Generic helpers for this module
# ---------------------------------------------------------------------------

def _start_end(ax, x, y, label, *, fc=PALETTE["ink"]):
    ax.add_patch(Ellipse((x, y), 7, 3, fc=fc, ec=fc))
    ax.text(x, y, label, ha="center", va="center",
            color="white", fontsize=10, weight="bold")


def _activity_action(ax, x, y, w, h, label, *, fc=PALETTE["primary_bg"],
                     ec=PALETTE["primary"], fontsize=9.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.15,rounding_size=1.0",
                                fc=fc, ec=ec, lw=1.0))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            fontsize=fontsize, color=PALETTE["ink"])


def _connect(ax, p1, p2, *, label=None, color=PALETTE["muted"]):
    arrow(ax, p1, p2, color=color, lw=1.0, label=label, label_off=(1.5, 0))


# ---------------------------------------------------------------------------
# Wireframe helpers — produce a styled "browser shot" of the app screen
# ---------------------------------------------------------------------------

def _browser_frame(ax, title_text):
    # window
    ax.add_patch(FancyBboxPatch((1, 1), 138, 78,
                                boxstyle="round,pad=0.2,rounding_size=1.6",
                                fc="white", ec=PALETTE["line"], lw=1.0))
    # title bar
    ax.add_patch(Rectangle((1, 73), 138, 6, fc="#e2e8f0", ec=PALETTE["line"]))
    for i, c in enumerate(["#ef4444", "#f59e0b", "#10b981"]):
        ax.add_patch(Circle((4 + i * 2.6, 76), 0.9, fc=c, ec=c))
    ax.add_patch(FancyBboxPatch((14, 74.6), 80, 3.0,
                                boxstyle="round,pad=0.1,rounding_size=0.8",
                                fc="white", ec=PALETTE["line"]))
    ax.text(15, 76.1, "https://fintrac.app" + ("/" + title_text.lower().replace(" ", "-")),
            ha="left", va="center", fontsize=8.5, color=PALETTE["muted"])


def _app_chrome(ax, page_title):
    """Sidebar + top app header common to FinTrac pages."""
    # Sidebar
    ax.add_patch(Rectangle((1, 1), 24, 72, fc=PALETTE["ink"], ec=PALETTE["ink"]))
    ax.text(13, 68, "FinTrac", ha="center", va="center",
            color="white", fontsize=12, weight="bold")
    nav = ["Dashboard", "Quotes", "Orders", "Invoices", "Credit notes",
           "POs", "Receipts", "Bills", "Debit notes",
           "Inventory", "Settlements", "Relationships", "Reports", "Settings"]
    for i, item in enumerate(nav):
        y = 62 - i * 3.6
        if y < 4:
            break
        active = (item.lower() in page_title.lower())
        if active:
            ax.add_patch(FancyBboxPatch((3, y - 1.3), 20, 2.6,
                                        boxstyle="round,pad=0.05,rounding_size=0.6",
                                        fc="#1e293b", ec="#1e293b"))
        ax.text(5, y, item, ha="left", va="center",
                color="white" if active else "#cbd5e1", fontsize=8.5,
                weight="bold" if active else "normal")
    # Header bar
    ax.add_patch(Rectangle((25, 65), 114, 8, fc="white", ec=PALETTE["line"]))
    ax.text(28, 69, page_title, ha="left", va="center",
            fontsize=13, weight="bold", color=PALETTE["ink"])
    ax.add_patch(FancyBboxPatch((118, 67), 18, 4,
                                boxstyle="round,pad=0.1,rounding_size=1.0",
                                fc=PALETTE["primary"], ec=PALETTE["primary"]))
    ax.text(127, 69, "+ New", ha="center", va="center",
            color="white", fontsize=9, weight="bold")


def _table_mock(ax, x, y, w, h, headers, rows, *, header_color=PALETTE["primary"]):
    cols = len(headers)
    col_w = w / cols
    # header row
    ax.add_patch(Rectangle((x, y + h - 4), w, 4, fc=header_color, ec=header_color))
    for i, hdr in enumerate(headers):
        ax.text(x + col_w * i + col_w / 2, y + h - 2,
                hdr, ha="center", va="center",
                color="white", fontsize=8.5, weight="bold")
    # body rows
    row_h = (h - 4) / max(1, len(rows))
    for r, row in enumerate(rows):
        ry = y + h - 4 - (r + 1) * row_h
        if r % 2 == 0:
            ax.add_patch(Rectangle((x, ry), w, row_h, fc="#f8fafc", ec="none"))
        for c, cell in enumerate(row):
            ax.text(x + col_w * c + col_w / 2, ry + row_h / 2,
                    cell, ha="center", va="center", fontsize=8, color=PALETTE["ink"])
    # outer frame
    ax.add_patch(Rectangle((x, y), w, h, fc="none", ec=PALETTE["line"]))


def _kpi_row(ax, x, y, w, items):
    n = len(items)
    cw = (w - (n - 1) * 1.2) / n
    for i, (label, value, color) in enumerate(items):
        cx = x + i * (cw + 1.2)
        ax.add_patch(FancyBboxPatch((cx, y), cw, 7,
                                    boxstyle="round,pad=0.1,rounding_size=0.6",
                                    fc="white", ec=PALETTE["line"]))
        ax.text(cx + 1.5, y + 4.7, label, ha="left", va="center",
                fontsize=8.5, color=PALETTE["muted"])
        ax.text(cx + 1.5, y + 2, value, ha="left", va="center",
                fontsize=11.5, color=color, weight="bold")


# =============================================================================
# 5.3 Authentication, KYC
# =============================================================================

def auth_usecase():
    fig, ax = new_canvas(11, 7.5, xlim=(0, 110), ylim=(0, 75))
    title(ax, "Use Case — Authentication, User Profile and KYC", y=72)
    boundary_box(ax, 24, 6, 62, 60, "Authentication & KYC subsystem")

    cases = [
        (55, 58, "Register"),
        (55, 50, "Verify Email OTP"),
        (55, 42, "Login"),
        (55, 34, "Logout"),
        (55, 26, "Upload KYC documents"),
        (55, 18, "Review KYC submission"),
        (55, 10, "Approve / Reject KYC"),
    ]
    for cx, cy, label in cases:
        use_case(ax, cx, cy, label, w=34, h=4.2)

    stick_actor(ax, 12, 50, "SME User")
    stick_actor(ax, 98, 18, "Admin")

    for cx, cy, _ in cases[:5]:
        arrow(ax, (15, 50), (cx - 17, cy), color=PALETTE["muted"], lw=0.9, style="-")
    arrow(ax, (95, 18), (72, 18), color=PALETTE["muted"], lw=0.9, style="-")
    arrow(ax, (95, 18), (72, 10), color=PALETTE["muted"], lw=0.9, style="-")

    return save(fig, "auth_usecase")


def auth_activity():
    fig, ax = new_canvas(8, 11, xlim=(0, 80), ylim=(0, 120))
    title(ax, "Activity — Signup, OTP and KYC", y=117)

    _start_end(ax, 40, 110, "Start")
    arrow(ax, (40, 108.5), (40, 105), color=PALETTE["muted"])
    _activity_action(ax, 25, 100, 30, 5, "Enter name, email, password")
    arrow(ax, (40, 100), (40, 96), color=PALETTE["muted"])
    _activity_action(ax, 25, 90, 30, 5, "Send signup request (POST /auth/signup)",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    arrow(ax, (40, 90), (40, 86), color=PALETTE["muted"])
    _activity_action(ax, 25, 80, 30, 5, "Backend creates pending_signups + sends OTP",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"], fontsize=8.5)
    arrow(ax, (40, 80), (40, 76), color=PALETTE["muted"])
    _activity_action(ax, 25, 70, 30, 5, "User enters OTP within 10 min")
    arrow(ax, (40, 70), (40, 65), color=PALETTE["muted"])
    decision(ax, 33, 56, "OTP valid?", w=14, h=9)
    arrow(ax, (47, 60), (66, 60), color=PALETTE["muted"], label="No")
    _activity_action(ax, 60, 58, 18, 5, "Show error,\nretry / resend",
                     fc=PALETTE["danger_bg"], ec=PALETTE["danger"], fontsize=8.5)
    arrow(ax, (40, 56), (40, 52), color=PALETTE["muted"], label="Yes")
    _activity_action(ax, 25, 47, 30, 5, "Issue JWT, persist token + profile",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    arrow(ax, (40, 47), (40, 43), color=PALETTE["muted"])
    _activity_action(ax, 25, 37, 30, 5, "Upload KYC documents (multer)")
    arrow(ax, (40, 37), (40, 33), color=PALETTE["muted"])
    _activity_action(ax, 25, 27, 30, 5, "Admin reviews KYC",
                     fc=PALETTE["warn_bg"], ec=PALETTE["warn"])
    arrow(ax, (40, 27), (40, 23), color=PALETTE["muted"])
    decision(ax, 33, 14, "Approved?", w=14, h=9)
    arrow(ax, (47, 18), (66, 18), color=PALETTE["muted"], label="No")
    _activity_action(ax, 60, 16, 18, 5, "Show rejection\nreason",
                     fc=PALETTE["danger_bg"], ec=PALETTE["danger"], fontsize=8.5)
    arrow(ax, (40, 14), (40, 10), color=PALETTE["muted"], label="Yes")
    _start_end(ax, 40, 6, "End", fc=PALETTE["accent"])
    return save(fig, "auth_activity")


def auth_sequence():
    fig, ax = new_canvas(15, 8, xlim=(0, 160), ylim=(0, 70))
    title(ax, "Sequence — Signup with email OTP", y=67)
    actors = [
        (14,  "User\n(Browser)",          PALETTE["ink"]),
        (44,  "AuthPages\n(React)",       PALETTE["primary"]),
        (78,  "Express\n/auth/signup",    PALETTE["accent"]),
        (112, "SMTP\n(Gmail)",            PALETTE["warn"]),
        (146, "MySQL\npending_signups",   PALETTE["purple"]),
    ]
    for x, l, c in actors:
        lifeline(ax, x, 56, 8, l, color=c)

    msg(ax, 14, 44, 50, "submit form")
    msg(ax, 44, 78, 46, "POST /auth/signup")
    msg(ax, 78, 146, 42, "INSERT pending_signups + hash")
    msg(ax, 78, 112, 38, "send OTP email")
    msg(ax, 112, 14, 34, "OTP email", dashed=True)
    msg(ax, 78, 44, 30, "200 OK (otp pending)", dashed=True)
    msg(ax, 14, 44, 26, "submit OTP")
    msg(ax, 44, 78, 22, "POST /verify-signup-otp")
    msg(ax, 78, 146, 18, "validate OTP, materialise user")
    msg(ax, 78, 44, 14, "token + profile", dashed=True)
    msg(ax, 44, 14, 10, "store JWT, redirect", dashed=True)
    return save(fig, "auth_sequence")


def auth_wireframe():
    fig, ax = new_canvas(14, 8, xlim=(0, 140), ylim=(0, 80))
    title(ax, "Wireframe — Signup with email OTP", y=78)
    _browser_frame(ax, "Signup")
    # Center the signup card
    ax.add_patch(FancyBboxPatch((38, 14), 64, 56,
                                boxstyle="round,pad=0.2,rounding_size=1.6",
                                fc="white", ec=PALETTE["line"]))
    ax.text(70, 64, "Create your FinTrac account",
            ha="center", va="center", fontsize=13, weight="bold", color=PALETTE["ink"])
    ax.text(70, 60, "Track sales, inventory, and finance in one place",
            ha="center", va="center", fontsize=9, color=PALETTE["muted"])

    fields = [("Full name", "Asha Sharma"),
              ("Business email", "asha@finflow.local"),
              ("Password", "••••••••"),
              ("Confirm password", "••••••••")]
    fy = 54
    for label, placeholder in fields:
        ax.text(44, fy, label, ha="left", va="center",
                fontsize=9, color=PALETTE["muted"])
        ax.add_patch(FancyBboxPatch((44, fy - 4), 52, 3,
                                    boxstyle="round,pad=0.05,rounding_size=0.4",
                                    fc="#f8fafc", ec=PALETTE["line"]))
        ax.text(46, fy - 2.5, placeholder, ha="left", va="center",
                fontsize=8.5, color=PALETTE["muted"], style="italic")
        fy -= 8
    ax.add_patch(FancyBboxPatch((44, 20), 52, 4.5,
                                boxstyle="round,pad=0.1,rounding_size=1.0",
                                fc=PALETTE["primary"], ec=PALETTE["primary"]))
    ax.text(70, 22.2, "Create account and send OTP",
            ha="center", va="center", color="white", fontsize=10, weight="bold")
    ax.text(70, 16, "Already have an account?  Log in",
            ha="center", va="center", fontsize=9, color=PALETTE["primary"])

    return save(fig, "auth_wireframe")


# =============================================================================
# 5.4 Business Relationships
# =============================================================================

def rel_usecase():
    fig, ax = new_canvas(11, 7.5, xlim=(0, 110), ylim=(0, 75))
    title(ax, "Use Case — Business Relationships and Master Data", y=72)
    boundary_box(ax, 24, 6, 62, 60, "Relationships subsystem")

    cases = [
        (55, 58, "Invite registered company"),
        (55, 50, "Accept / reject invitation"),
        (55, 42, "Create legacy client"),
        (55, 34, "Create legacy vendor"),
        (55, 26, "Edit master record"),
        (55, 18, "View connected partners"),
        (55, 10, "Deactivate relationship"),
    ]
    for cx, cy, label in cases:
        use_case(ax, cx, cy, label, w=38, h=4.2)

    stick_actor(ax, 12, 40, "SME User")
    stick_actor(ax, 98, 24, "Partner")
    for cx, cy, _ in cases:
        arrow(ax, (15, 40), (cx - 19, cy), color=PALETTE["muted"], lw=0.8, style="-")
    arrow(ax, (95, 24), (74, 50), color=PALETTE["muted"], lw=0.9, style="-")
    return save(fig, "rel_usecase")


def rel_activity():
    fig, ax = new_canvas(8, 11, xlim=(0, 80), ylim=(0, 120))
    title(ax, "Activity — Inviting and connecting a partner", y=117)
    _start_end(ax, 40, 110, "Start")
    arrow(ax, (40, 108.5), (40, 104), color=PALETTE["muted"])
    _activity_action(ax, 23, 99, 34, 5, "Open Relationships → Invite partner")
    arrow(ax, (40, 99), (40, 95), color=PALETTE["muted"])
    decision(ax, 32, 86, "Partner has\naccount?", w=16, h=9)
    arrow(ax, (48, 90), (66, 90), color=PALETTE["muted"], label="No")
    _activity_action(ax, 58, 87.5, 20, 5, "Save as\nlegacy record",
                     fc=PALETTE["warn_bg"], ec=PALETTE["warn"], fontsize=8.5)
    arrow(ax, (40, 86), (40, 82), color=PALETTE["muted"], label="Yes")
    _activity_action(ax, 23, 77, 34, 5, "Send invitation request",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    arrow(ax, (40, 77), (40, 73), color=PALETTE["muted"])
    _activity_action(ax, 23, 68, 34, 5, "Partner receives invitation")
    arrow(ax, (40, 68), (40, 64), color=PALETTE["muted"])
    decision(ax, 32, 55, "Accepted?", w=16, h=9)
    arrow(ax, (48, 59), (66, 59), color=PALETTE["muted"], label="No")
    _activity_action(ax, 58, 56.5, 20, 5, "Mark relationship\nrejected",
                     fc=PALETTE["danger_bg"], ec=PALETTE["danger"], fontsize=8.5)
    arrow(ax, (40, 55), (40, 51), color=PALETTE["muted"], label="Yes")
    _activity_action(ax, 23, 46, 34, 5, "Create business_relationships record",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"], fontsize=8.5)
    arrow(ax, (40, 46), (40, 42), color=PALETTE["muted"])
    _activity_action(ax, 23, 37, 34, 5, "Sync buyer / seller roles")
    arrow(ax, (40, 37), (40, 33), color=PALETTE["muted"])
    _activity_action(ax, 23, 28, 34, 5, "Surface partner in document forms")
    arrow(ax, (40, 28), (40, 10), color=PALETTE["muted"])
    _start_end(ax, 40, 6, "End", fc=PALETTE["accent"])
    return save(fig, "rel_activity")


def rel_sequence():
    fig, ax = new_canvas(15, 8, xlim=(0, 160), ylim=(0, 70))
    title(ax, "Sequence — Invite, accept and link a partner", y=67)
    actors = [
        (14,  "User",                            PALETTE["ink"]),
        (46,  "RelationshipsPage",               PALETTE["primary"]),
        (80,  "/business-relationships API",     PALETTE["accent"]),
        (114, "MySQL\nbusiness_relationships",   PALETTE["purple"]),
        (146, "Partner\nuser",                   PALETTE["ink"]),
    ]
    for x, l, c in actors:
        lifeline(ax, x, 56, 8, l, color=c)
    msg(ax, 14, 46, 50, "click Invite")
    msg(ax, 46, 80, 46, "POST /relationships/invite")
    msg(ax, 80, 114, 42, "INSERT pending row")
    msg(ax, 80, 146, 38, "notify partner")
    msg(ax, 146, 80, 34, "GET /invitations", dashed=True)
    msg(ax, 146, 80, 30, "POST /accept")
    msg(ax, 80, 114, 26, "UPDATE status=active")
    msg(ax, 80, 46, 22, "204 No Content", dashed=True)
    msg(ax, 46, 14, 18, "show in list", dashed=True)
    return save(fig, "rel_sequence")


def rel_wireframe():
    fig, ax = new_canvas(14, 8, xlim=(0, 140), ylim=(0, 80))
    title(ax, "Wireframe — Relationships page", y=78)
    _browser_frame(ax, "Relationships")
    _app_chrome(ax, "Relationships")
    # tabs
    tabs = [("Connected", True), ("Pending", False), ("Legacy", False)]
    tx = 28
    for label, active in tabs:
        w = 22 if label != "Legacy" else 18
        color = PALETTE["primary"] if active else PALETTE["line"]
        ax.add_patch(FancyBboxPatch((tx, 58), w, 4.5,
                                    boxstyle="round,pad=0.05,rounding_size=0.6",
                                    fc=color if active else "white", ec=color))
        ax.text(tx + w / 2, 60.2, label, ha="center", va="center",
                fontsize=9.5, color="white" if active else PALETTE["muted"],
                weight="bold" if active else "normal")
        tx += w + 2

    _table_mock(ax, 28, 8, 108, 48,
                ["Partner", "Type", "Email", "Status", "Actions"],
                [
                    ["Corner Store Pokhara", "Customer", "orders@corner...", "Active", "View · Invite"],
                    ["Annapurna Supplies",   "Customer", "buy@annapurna...", "Active", "View · Invite"],
                    ["Lalitpur Retail Mart", "Customer", "purchase@lalit...", "Pending", "Resend"],
                    ["Kathmandu Trading",    "Vendor",   "sales@katmtra...", "Active", "View · Invite"],
                    ["Bhairahawa Imports",   "Vendor",   "info@bhairah...", "Active", "View · Invite"],
                    ["Pokhara Logistics",    "Vendor",   "ops@pokhara...",  "Inactive", "Reactivate"],
                ],
                header_color=PALETTE["primary"])
    return save(fig, "rel_wireframe")


# =============================================================================
# 5.5 Inventory and Stock Control
# =============================================================================

def inv_usecase():
    fig, ax = new_canvas(11, 7.5, xlim=(0, 110), ylim=(0, 75))
    title(ax, "Use Case — Inventory and Stock Control", y=72)
    boundary_box(ax, 24, 6, 62, 60, "Inventory subsystem")
    cases = [
        (55, 58, "Create item"),
        (55, 50, "Create warehouse"),
        (55, 42, "Adjust stock (gain/loss)"),
        (55, 34, "Transfer stock between warehouses"),
        (55, 26, "Link item to vendor"),
        (55, 18, "View stock balances"),
        (55, 10, "Inspect stock ledger"),
    ]
    for cx, cy, label in cases:
        use_case(ax, cx, cy, label, w=42, h=4.2)
    stick_actor(ax, 12, 50, "Inventory\nClerk")
    stick_actor(ax, 98, 18, "Accountant")
    for cx, cy, _ in cases[:5]:
        arrow(ax, (15, 50), (cx - 21, cy), color=PALETTE["muted"], lw=0.8, style="-")
    arrow(ax, (95, 18), (76, 18), color=PALETTE["muted"], lw=0.8, style="-")
    arrow(ax, (95, 18), (76, 10), color=PALETTE["muted"], lw=0.8, style="-")
    return save(fig, "inv_usecase")


def inv_activity():
    fig, ax = new_canvas(9, 10, xlim=(0, 90), ylim=(0, 100))
    title(ax, "Activity — Stock adjustment with ledger authority", y=97)
    _start_end(ax, 45, 92, "Start")
    arrow(ax, (45, 90.5), (45, 87), color=PALETTE["muted"])
    _activity_action(ax, 28, 82, 34, 5, "Open Inventory → Adjustments")
    arrow(ax, (45, 82), (45, 78), color=PALETTE["muted"])
    _activity_action(ax, 28, 73, 34, 5, "Select item, warehouse, quantity, reason")
    arrow(ax, (45, 73), (45, 69), color=PALETTE["muted"])
    decision(ax, 37, 60, "Posting\nperiod open?", w=16, h=9)
    arrow(ax, (53, 64), (74, 64), color=PALETTE["muted"], label="No")
    _activity_action(ax, 65, 61.5, 22, 5, "Block — reopen\nperiod first",
                     fc=PALETTE["danger_bg"], ec=PALETTE["danger"], fontsize=8.5)
    arrow(ax, (45, 60), (45, 56), color=PALETTE["muted"], label="Yes")
    _activity_action(ax, 28, 51, 34, 5, "Begin DB transaction",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    arrow(ax, (45, 51), (45, 47), color=PALETTE["muted"])
    _activity_action(ax, 28, 42, 34, 5, "Insert stock_movement (qty_signed)",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"], fontsize=8.5)
    arrow(ax, (45, 42), (45, 38), color=PALETTE["muted"])
    _activity_action(ax, 28, 33, 34, 5, "Post balanced journal (gain or loss)",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"], fontsize=8.5)
    arrow(ax, (45, 33), (45, 29), color=PALETTE["muted"])
    _activity_action(ax, 28, 24, 34, 5, "Commit transaction + audit log")
    arrow(ax, (45, 24), (45, 19), color=PALETTE["muted"])
    _activity_action(ax, 28, 14, 34, 5, "Refresh balances in UI")
    arrow(ax, (45, 14), (45, 9), color=PALETTE["muted"])
    _start_end(ax, 45, 5, "End", fc=PALETTE["accent"])
    return save(fig, "inv_activity")


def inv_sequence():
    fig, ax = new_canvas(15, 8, xlim=(0, 160), ylim=(0, 70))
    title(ax, "Sequence — Post a stock adjustment", y=67)
    actors = [
        (12,  "User",                                       PALETTE["ink"]),
        (40,  "InventoryPage",                              PALETTE["primary"]),
        (72,  "/inventory/adjustments",                     PALETTE["accent"]),
        (106, "InventoryService\n+ Engine",                 PALETTE["accent"]),
        (144, "MySQL\nstock_movements\n+ journal_lines",    PALETTE["purple"]),
    ]
    for x, l, c in actors:
        lifeline(ax, x, 56, 6, l, color=c)
    msg(ax, 12, 40, 50, "Save adjustment")
    msg(ax, 40, 72, 46, "POST /adjustments")
    msg(ax, 72, 106, 42, "validate, resolve company")
    msg(ax, 106, 144, 38, "BEGIN; INSERT stock_movement")
    msg(ax, 106, 144, 34, "INSERT journal_entry + lines")
    msg(ax, 106, 144, 30, "validate Σ debit == Σ credit")
    msg(ax, 106, 144, 26, "UPDATE journal status=posted; COMMIT")
    msg(ax, 106, 72, 22, "{movementId, journalId}", dashed=True)
    msg(ax, 72, 40, 18, "201 Created", dashed=True)
    msg(ax, 40, 12, 14, "show new balance", dashed=True)
    return save(fig, "inv_sequence")


def inv_wireframe():
    fig, ax = new_canvas(14, 8, xlim=(0, 140), ylim=(0, 80))
    title(ax, "Wireframe — Inventory · Stock Balances", y=78)
    _browser_frame(ax, "Inventory")
    _app_chrome(ax, "Inventory")
    # Tabs
    tabs = [("Items", False), ("Warehouses", False),
            ("Stock balances", True), ("Adjustments", False),
            ("Transfers", False), ("Item-vendor", False)]
    tx = 28
    for label, active in tabs:
        w = max(18, len(label) * 0.8 + 4)
        color = PALETTE["warn"] if active else PALETTE["line"]
        ax.add_patch(FancyBboxPatch((tx, 58), w, 4.5,
                                    boxstyle="round,pad=0.05,rounding_size=0.6",
                                    fc=color if active else "white", ec=color))
        ax.text(tx + w / 2, 60.2, label, ha="center", va="center",
                fontsize=9, color="white" if active else PALETTE["muted"],
                weight="bold" if active else "normal")
        tx += w + 2
    _kpi_row(ax, 28, 49, 108, [
        ("Items", "184", PALETTE["primary"]),
        ("Warehouses", "3", PALETTE["accent"]),
        ("Stock value", "NPR 1.2M", PALETTE["warn"]),
        ("Low-stock alerts", "7", PALETTE["danger"]),
    ])
    _table_mock(ax, 28, 8, 108, 38,
                ["SKU", "Item", "Warehouse", "On-hand", "Reserved", "Value (NPR)"],
                [
                    ["RICE-25", "Basmati 25 kg",  "Main",     "120", "10", "180,000"],
                    ["RICE-25", "Basmati 25 kg",  "Pokhara",  "45",  "0",  "67,500"],
                    ["SUGAR-5", "Sugar 5 kg",     "Main",     "320", "20", "96,000"],
                    ["OIL-1L",  "Sunflower 1 L",  "Main",     "210", "5",  "63,000"],
                    ["TEA-200", "CTC tea 200 g",  "Main",     "560", "0",  "84,000"],
                    ["FLOUR-25","Wheat flour 25kg","Pokhara", "80",  "8",  "60,000"],
                ],
                header_color=PALETTE["warn"])
    return save(fig, "inv_wireframe")


# =============================================================================
# 5.6 Sales Documents and Receivables
# =============================================================================

def sales_usecase():
    fig, ax = new_canvas(11, 7.5, xlim=(0, 110), ylim=(0, 75))
    title(ax, "Use Case — Sales Documents and Receivables", y=72)
    boundary_box(ax, 24, 6, 62, 60, "Sales subsystem")
    cases = [
        (55, 58, "Create sales quote"),
        (55, 50, "Convert quote → order"),
        (55, 42, "Create sales invoice"),
        (55, 34, "Submit & approve invoice"),
        (55, 26, "Post invoice (journal + COGS)"),
        (55, 18, "Issue credit note"),
        (55, 10, "View receivables aging"),
    ]
    for cx, cy, label in cases:
        use_case(ax, cx, cy, label, w=42, h=4.2)
    stick_actor(ax, 12, 50, "Sales\nUser")
    stick_actor(ax, 98, 30, "Accountant")
    for cx, cy, _ in cases[:4]:
        arrow(ax, (15, 50), (cx - 21, cy), color=PALETTE["muted"], lw=0.8, style="-")
    for cx, cy, _ in cases[3:]:
        arrow(ax, (95, 30), (76, cy), color=PALETTE["muted"], lw=0.8, style="-")
    return save(fig, "sales_usecase")


def _row_of_boxes(ax, xs_labels_colors, y, bw, bh, fontsize=8.5):
    """Render a horizontal row of activity boxes with arrows between them."""
    coords = []
    for i, (label, color) in enumerate(xs_labels_colors):
        x = xs_labels_colors[i][2]
        _activity_action(ax, x, y, bw, bh, label,
                         fc="white", ec=color, fontsize=fontsize)
        coords.append(x)
    for i in range(len(coords) - 1):
        arrow(ax, (coords[i] + bw, y + bh / 2),
              (coords[i + 1], y + bh / 2), color=PALETTE["muted"])
    return coords


def _flow_row(ax, items, y, bw, bh, fontsize=8.5):
    """items = list of (x, y_unused, label, color) — y_unused ignored."""
    for it in items:
        x = it[0]
        label = it[-2]
        color = it[-1]
        _activity_action(ax, x, y, bw, bh, label,
                         fc="white", ec=color, fontsize=fontsize)
    for i in range(len(items) - 1):
        x0 = items[i][0] + bw
        x1 = items[i + 1][0]
        arrow(ax, (x0, y + bh / 2), (x1, y + bh / 2), color=PALETTE["muted"])


def sales_activity():
    fig, ax = new_canvas(13, 8.5, xlim=(0, 130), ylim=(0, 85))
    title(ax, "Activity — Order-to-cash workflow", y=82)

    bw, bh = 18, 8
    gap = 2
    n = 6
    x0 = (130 - (n * bw + (n - 1) * gap)) / 2

    row1 = [
        (x0 + 0 * (bw + gap), 68, "Create quote (draft)",   PALETTE["primary"]),
        (x0 + 1 * (bw + gap), 68, "Send to customer",       PALETTE["primary"]),
        (x0 + 2 * (bw + gap), 68, "Accept quote",           PALETTE["accent"]),
        (x0 + 3 * (bw + gap), 68, "Create sales order",     PALETTE["accent"]),
        (x0 + 4 * (bw + gap), 68, "Approve order",          PALETTE["accent"]),
        (x0 + 5 * (bw + gap), 68, "Issue invoice (draft)",  PALETTE["primary"]),
    ]
    _flow_row(ax, row1, 68, bw, bh)

    row2 = [
        (x0 + 0 * (bw + gap), 48, "Submit for approval", PALETTE["warn"]),
        (x0 + 1 * (bw + gap), 48, "Approve invoice",     PALETTE["warn"]),
        (x0 + 2 * (bw + gap), 48, "Post invoice",        PALETTE["danger"]),
        (x0 + 3 * (bw + gap), 48, "Update AR balance",   PALETTE["danger"]),
        (x0 + 4 * (bw + gap), 48, "Record settlement",   PALETTE["purple"]),
        (x0 + 5 * (bw + gap), 48, "Allocate to AR",      PALETTE["purple"]),
    ]
    _flow_row(ax, row2, 48, bw, bh)
    arrow(ax, (row1[5][0] + bw / 2, 68),
          (row2[0][0] + bw / 2, 48 + bh), color=PALETTE["muted"], curvature=-0.3)

    _activity_action(ax, 50, 24, 30, 8, "Issue credit note\n(post-document adjustment)",
                     fc=PALETTE["danger_bg"], ec=PALETTE["danger"], fontsize=9)
    arrow(ax, (row2[3][0] + bw / 2, 48),
          (65, 32), color=PALETTE["muted"], dashed=True, label="if dispute",
          curvature=-0.2)
    _start_end(ax, 65, 10, "End", fc=PALETTE["accent"])
    arrow(ax, (65, 24), (65, 12), color=PALETTE["muted"])
    return save(fig, "sales_activity")


def sales_sequence():
    fig, ax = new_canvas(16, 8, xlim=(0, 180), ylim=(0, 70))
    title(ax, "Sequence — Post a sales invoice (stock item)", y=67)
    actors = [
        (12,  "User",                                                       PALETTE["ink"]),
        (42,  "SalesInvoicesPage",                                          PALETTE["primary"]),
        (84,  "/accounting/sales-invoices/:id/post",                        PALETTE["accent"]),
        (124, "SalesInvoiceService\n+ AccountingEngine\n+ Inventory",       PALETTE["accent"]),
        (162, "MySQL\nsales_invoices,\njournal_entries,\nstock_movements",  PALETTE["purple"]),
    ]
    for x, l, c in actors:
        lifeline(ax, x, 56, 6, l, color=c)
    msg(ax, 12, 42, 50, "click Post")
    msg(ax, 42, 84, 46, "POST /sales-invoices/:id/post")
    msg(ax, 84, 124, 42, "load invoice + lines")
    msg(ax, 124, 162, 38, "BEGIN; lock invoice draft")
    msg(ax, 124, 162, 34, "INSERT journal (AR + Revenue + Tax)")
    msg(ax, 124, 162, 30, "INSERT COGS + Inventory for stock items")
    msg(ax, 124, 162, 26, "INSERT stock_movement (out)")
    msg(ax, 124, 162, 22, "validate balanced; UPDATE status=posted; COMMIT")
    msg(ax, 124, 84, 18, "{invoiceId, journalId}", dashed=True)
    msg(ax, 84, 42, 14, "200 OK posted", dashed=True)
    msg(ax, 42, 12, 10, "show posted badge", dashed=True)
    return save(fig, "sales_sequence")


def sales_wireframe():
    fig, ax = new_canvas(14, 8, xlim=(0, 140), ylim=(0, 80))
    title(ax, "Wireframe — Sales · Invoices", y=78)
    _browser_frame(ax, "Sales Invoices")
    _app_chrome(ax, "Invoices")
    _kpi_row(ax, 28, 55, 108, [
        ("This month", "NPR 980,540", PALETTE["primary"]),
        ("Outstanding", "NPR 312,210", PALETTE["warn"]),
        ("Overdue", "NPR 64,800", PALETTE["danger"]),
        ("Drafts", "4", PALETTE["muted"]),
    ])
    _table_mock(ax, 28, 8, 108, 44,
                ["Doc no", "Customer", "Date", "Total", "Status", "Actions"],
                [
                    ["SI-0042", "Corner Store",       "2026-05-22", "98,400",  "Posted",    "View · PDF"],
                    ["SI-0041", "Hotel Annapurna",    "2026-05-21", "152,000", "Submitted", "Approve · Reject"],
                    ["SI-0040", "Lalitpur Retail",    "2026-05-20", "76,200",  "Posted",    "View · PDF"],
                    ["SI-0039", "Kathmandu Bazaar",   "2026-05-19", "48,900",  "Draft",     "Edit · Submit"],
                    ["SI-0038", "Pokhara Mart",       "2026-05-18", "120,300", "Overdue",   "Send reminder"],
                    ["SI-0037", "Patan Suppliers",    "2026-05-17", "32,100",  "Voided",    "View"],
                ],
                header_color=PALETTE["primary"])
    return save(fig, "sales_wireframe")


# =============================================================================
# 5.7 Procurement Documents and Payables
# =============================================================================

def proc_usecase():
    fig, ax = new_canvas(11, 7.5, xlim=(0, 110), ylim=(0, 75))
    title(ax, "Use Case — Procurement Documents and Payables", y=72)
    boundary_box(ax, 24, 6, 62, 60, "Procurement subsystem")
    cases = [
        (55, 58, "Create purchase order"),
        (55, 50, "Receive goods (goods receipt)"),
        (55, 42, "Match receipt to PO line"),
        (55, 34, "Enter purchase bill"),
        (55, 26, "Post bill (AP journal)"),
        (55, 18, "Issue debit note"),
        (55, 10, "View payables aging"),
    ]
    for cx, cy, label in cases:
        use_case(ax, cx, cy, label, w=42, h=4.2)
    stick_actor(ax, 12, 50, "Procurement\nOfficer")
    stick_actor(ax, 98, 28, "Warehouse\nSupervisor")
    for cx, cy, _ in cases[:1] + cases[2:5]:
        arrow(ax, (15, 50), (cx - 21, cy), color=PALETTE["muted"], lw=0.8, style="-")
    arrow(ax, (95, 28), (76, 50), color=PALETTE["muted"], lw=0.9, style="-")
    return save(fig, "proc_usecase")


def proc_activity():
    fig, ax = new_canvas(13, 8.5, xlim=(0, 130), ylim=(0, 85))
    title(ax, "Activity — Procure-to-pay workflow", y=82)
    bw, bh = 18, 8
    gap = 2
    n = 6
    x0 = (130 - (n * bw + (n - 1) * gap)) / 2

    row1 = [
        (x0 + 0 * (bw + gap), 68, "Create PO (draft)",   PALETTE["primary"]),
        (x0 + 1 * (bw + gap), 68, "Approve PO",          PALETTE["primary"]),
        (x0 + 2 * (bw + gap), 68, "Send to vendor",      PALETTE["primary"]),
        (x0 + 3 * (bw + gap), 68, "Receive goods",       PALETTE["accent"]),
        (x0 + 4 * (bw + gap), 68, "Post goods receipt",  PALETTE["accent"]),
        (x0 + 5 * (bw + gap), 68, "Stock movement (in)", PALETTE["accent"]),
    ]
    _flow_row(ax, row1, 68, bw, bh)
    row2 = [
        (x0 + 0 * (bw + gap), 48, "Vendor bill received", PALETTE["warn"]),
        (x0 + 1 * (bw + gap), 48, "Enter purchase bill",  PALETTE["warn"]),
        (x0 + 2 * (bw + gap), 48, "Link to PO + GRN",     PALETTE["warn"]),
        (x0 + 3 * (bw + gap), 48, "Submit + approve",     PALETTE["warn"]),
        (x0 + 4 * (bw + gap), 48, "Post bill (AP)",       PALETTE["danger"]),
        (x0 + 5 * (bw + gap), 48, "Update AP balance",    PALETTE["danger"]),
    ]
    _flow_row(ax, row2, 48, bw, bh)
    arrow(ax, (row1[5][0] + bw / 2, 68),
          (row2[0][0] + bw / 2, 48 + bh), color=PALETTE["muted"], curvature=-0.3)
    _activity_action(ax, 50, 24, 30, 8, "Issue debit note\n(vendor return adjustment)",
                     fc=PALETTE["danger_bg"], ec=PALETTE["danger"], fontsize=9)
    arrow(ax, (row2[3][0] + bw / 2, 48), (65, 32),
          color=PALETTE["muted"], dashed=True, label="if return", curvature=-0.2)
    _start_end(ax, 65, 10, "End", fc=PALETTE["accent"])
    arrow(ax, (65, 24), (65, 12), color=PALETTE["muted"])
    return save(fig, "proc_activity")


def proc_sequence():
    fig, ax = new_canvas(16, 8, xlim=(0, 180), ylim=(0, 70))
    title(ax, "Sequence — Goods receipt + matched purchase bill", y=67)
    actors = [
        (12,  "User",                                                              PALETTE["ink"]),
        (42,  "GoodsReceiptsPage",                                                 PALETTE["primary"]),
        (80,  "/goods-receipts/:id/post",                                          PALETTE["accent"]),
        (120, "GoodsReceiptService\nPurchaseBillService\nAccountingEngine",        PALETTE["accent"]),
        (162, "MySQL\nstock_movements,\npurchase_bills,\njournal_entries",         PALETTE["purple"]),
    ]
    for x, l, c in actors:
        lifeline(ax, x, 56, 6, l, color=c)
    msg(ax, 12, 42, 50, "Post receipt")
    msg(ax, 42, 80, 46, "POST /goods-receipts/:id/post")
    msg(ax, 80, 120, 42, "validate PO link, period open")
    msg(ax, 120, 162, 38, "BEGIN; INSERT stock_movement (in)")
    msg(ax, 120, 162, 34, "UPDATE GRN status=posted; COMMIT")
    msg(ax, 120, 80, 30, "ok", dashed=True)
    msg(ax, 12, 42, 24, "Now post matching bill")
    msg(ax, 42, 80, 20, "POST /purchase-bills/:id/post")
    msg(ax, 120, 162, 16, "INSERT journal (AP + Inventory + Tax)")
    msg(ax, 120, 162, 12, "skip stock on GRN-linked lines (no double-receipt)")
    msg(ax, 120, 42, 8, "200 OK posted", dashed=True)
    return save(fig, "proc_sequence")


def proc_wireframe():
    fig, ax = new_canvas(14, 8, xlim=(0, 140), ylim=(0, 80))
    title(ax, "Wireframe — Procurement · Purchase Bills", y=78)
    _browser_frame(ax, "Purchase Bills")
    _app_chrome(ax, "Bills")
    _kpi_row(ax, 28, 55, 108, [
        ("Open POs", "12", PALETTE["primary"]),
        ("Receipts pending", "5", PALETTE["accent"]),
        ("Bills due in 7d", "NPR 184,300", PALETTE["warn"]),
        ("Bills overdue", "NPR 92,000", PALETTE["danger"]),
    ])
    _table_mock(ax, 28, 8, 108, 44,
                ["Bill no", "Vendor", "PO ref", "Date", "Total", "Status"],
                [
                    ["PB-0026", "Bhairahawa Imports", "PO-0042", "2026-05-21", "184,500", "Approved"],
                    ["PB-0025", "Kathmandu Trading",  "PO-0040", "2026-05-19", "96,200",  "Posted"],
                    ["PB-0024", "Hetauda Mills",      "PO-0039", "2026-05-18", "320,000", "Posted"],
                    ["PB-0023", "Pokhara Logistics",  "PO-0038", "2026-05-16", "22,100",  "Draft"],
                    ["PB-0022", "Nepal Wholesale",    "PO-0037", "2026-05-15", "78,800",  "Posted"],
                    ["PB-0021", "Birgunj Suppliers",  "—",       "2026-05-12", "44,400",  "Submitted"],
                ],
                header_color=PALETTE["accent"])
    return save(fig, "proc_wireframe")


# =============================================================================
# 5.8 Payments, Settlements and Allocation
# =============================================================================

def settle_usecase():
    fig, ax = new_canvas(11, 7.5, xlim=(0, 110), ylim=(0, 75))
    title(ax, "Use Case — Payments and Settlement Allocation", y=72)
    boundary_box(ax, 24, 6, 62, 60, "Settlements subsystem")
    cases = [
        (55, 58, "Record customer receipt"),
        (55, 50, "Allocate receipt to invoices"),
        (55, 42, "Record vendor payment"),
        (55, 34, "Allocate payment to bills"),
        (55, 26, "Pay vendor via Khalti"),
        (55, 18, "Track customer advance"),
        (55, 10, "View aging reports"),
    ]
    for cx, cy, label in cases:
        use_case(ax, cx, cy, label, w=44, h=4.2)
    stick_actor(ax, 12, 50, "Accountant")
    stick_actor(ax, 98, 30, "Khalti\nGateway")
    for cx, cy, _ in cases[:5] + [cases[5], cases[6]]:
        arrow(ax, (15, 50), (cx - 22, cy), color=PALETTE["muted"], lw=0.8, style="-")
    arrow(ax, (95, 30), (76, 26), color=PALETTE["muted"], lw=0.9, style="-")
    return save(fig, "settle_usecase")


def settle_activity():
    fig, ax = new_canvas(10, 10, xlim=(0, 100), ylim=(0, 100))
    title(ax, "Activity — Settle a vendor payment via Khalti", y=97)
    _start_end(ax, 50, 92, "Start")
    arrow(ax, (50, 90.5), (50, 86), color=PALETTE["muted"])
    _activity_action(ax, 30, 81, 40, 5, "Select unpaid purchase bill(s)")
    arrow(ax, (50, 81), (50, 77), color=PALETTE["muted"])
    _activity_action(ax, 30, 72, 40, 5, "Choose method = Khalti")
    arrow(ax, (50, 72), (50, 68), color=PALETTE["muted"])
    _activity_action(ax, 30, 63, 40, 5, "Initiate payment (pidx + payment_url)",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"], fontsize=9)
    arrow(ax, (50, 63), (50, 59), color=PALETTE["muted"])
    _activity_action(ax, 30, 54, 40, 5, "Redirect user to Khalti hosted page",
                     fc=PALETTE["warn_bg"], ec=PALETTE["warn"], fontsize=9)
    arrow(ax, (50, 54), (50, 50), color=PALETTE["muted"])
    decision(ax, 42, 41, "Payment\nsuccess?", w=16, h=9)
    arrow(ax, (58, 45), (78, 45), color=PALETTE["muted"], label="No")
    _activity_action(ax, 70, 42.5, 28, 5, "Mark payment failed,\nshow retry",
                     fc=PALETTE["danger_bg"], ec=PALETTE["danger"], fontsize=8.5)
    arrow(ax, (50, 41), (50, 37), color=PALETTE["muted"], label="Yes")
    _activity_action(ax, 30, 32, 40, 5, "Verify pidx with Khalti API",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"], fontsize=9)
    arrow(ax, (50, 32), (50, 28), color=PALETTE["muted"])
    _activity_action(ax, 30, 23, 40, 5, "INSERT payment + allocations",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"], fontsize=9)
    arrow(ax, (50, 23), (50, 19), color=PALETTE["muted"])
    _activity_action(ax, 30, 14, 40, 5, "Post AP settlement journal",
                     fc=PALETTE["danger_bg"], ec=PALETTE["danger"], fontsize=9)
    arrow(ax, (50, 14), (50, 9), color=PALETTE["muted"])
    _start_end(ax, 50, 5, "End", fc=PALETTE["accent"])
    return save(fig, "settle_activity")


def settle_sequence():
    fig, ax = new_canvas(16, 8, xlim=(0, 180), ylim=(0, 70))
    title(ax, "Sequence — Khalti vendor payment + allocation", y=67)
    actors = [
        (12,  "User",                          PALETTE["ink"]),
        (40,  "SettlementView",                PALETTE["primary"]),
        (74,  "/payments/khalti/initiate",     PALETTE["accent"]),
        (114, "KhaltiVendorPaymentService",    PALETTE["warn"]),
        (146, "Khalti API",                    PALETTE["danger"]),
        (172, "MySQL",                         PALETTE["purple"]),
    ]
    for x, l, c in actors:
        lifeline(ax, x, 56, 6, l, color=c)
    msg(ax, 12, 40, 50, "Pay vendor")
    msg(ax, 40, 74, 46, "POST /khalti/initiate")
    msg(ax, 74, 114, 42, "build epayment payload")
    msg(ax, 114, 146, 38, "POST /epayment/initiate")
    msg(ax, 146, 114, 34, "{pidx, payment_url}", dashed=True)
    msg(ax, 114, 74, 30, "{payment_url}", dashed=True)
    msg(ax, 74, 40, 26, "redirect", dashed=True)
    msg(ax, 40, 146, 22, "user completes payment")
    msg(ax, 146, 74, 18, "callback /verify (pidx)")
    msg(ax, 74, 114, 14, "verify pidx")
    msg(ax, 114, 172, 10, "INSERT payment + allocations + journal")
    msg(ax, 74, 40, 6, "200 OK", dashed=True)
    return save(fig, "settle_sequence")


def settle_wireframe():
    fig, ax = new_canvas(14, 8, xlim=(0, 140), ylim=(0, 80))
    title(ax, "Wireframe — Settlements page", y=78)
    _browser_frame(ax, "Settlements")
    _app_chrome(ax, "Settlements")
    # tabs
    tabs = [("Receivables", True), ("Payables", False), ("Advances", False)]
    tx = 28
    for label, active in tabs:
        w = 22
        color = PALETTE["purple"] if active else PALETTE["line"]
        ax.add_patch(FancyBboxPatch((tx, 58), w, 4.5,
                                    boxstyle="round,pad=0.05,rounding_size=0.6",
                                    fc=color if active else "white", ec=color))
        ax.text(tx + w / 2, 60.2, label, ha="center", va="center",
                fontsize=9.5, color="white" if active else PALETTE["muted"],
                weight="bold" if active else "normal")
        tx += w + 2
    _kpi_row(ax, 28, 49, 108, [
        ("Open AR", "NPR 312,210", PALETTE["primary"]),
        ("Open AP", "NPR 184,300", PALETTE["accent"]),
        ("Customer advances", "NPR 32,000", PALETTE["warn"]),
        ("Vendor prepayments", "NPR 14,500", PALETTE["danger"]),
    ])
    _table_mock(ax, 28, 8, 108, 38,
                ["Customer", "Doc", "Due", "Outstanding", "Aging", "Action"],
                [
                    ["Corner Store",     "SI-0042", "2026-06-05", "98,400",  "Current",   "Receive"],
                    ["Hotel Annapurna",  "SI-0041", "2026-06-04", "152,000", "Current",   "Receive"],
                    ["Lalitpur Retail",  "SI-0040", "2026-05-30", "76,200",  "1-30 days", "Receive"],
                    ["Pokhara Mart",     "SI-0038", "2026-05-12", "120,300", "31-60",     "Reminder"],
                    ["Patan Suppliers",  "SI-0035", "2026-04-22", "44,500",  "61-90",     "Escalate"],
                    ["Birgunj Wholesale","SI-0032", "2026-03-29", "68,000",  "90+",       "Escalate"],
                ],
                header_color=PALETTE["purple"])
    return save(fig, "settle_wireframe")


# =============================================================================
# 5.9 Accounting Engine and Financial Reporting
# =============================================================================

def acct_usecase():
    fig, ax = new_canvas(11, 7.5, xlim=(0, 110), ylim=(0, 75))
    title(ax, "Use Case — Accounting Engine and Financial Reporting", y=72)
    boundary_box(ax, 24, 6, 62, 60, "Accounting & Reports subsystem")
    cases = [
        (55, 58, "View trial balance"),
        (55, 50, "View profit and loss"),
        (55, 42, "View balance sheet"),
        (55, 34, "View AR / AP aging"),
        (55, 26, "Drill into reconciliation"),
        (55, 18, "Maintain chart of accounts"),
        (55, 10, "Close fiscal period"),
    ]
    for cx, cy, label in cases:
        use_case(ax, cx, cy, label, w=44, h=4.2)
    stick_actor(ax, 12, 40, "Accountant")
    stick_actor(ax, 98, 18, "Auditor")
    for cx, cy, _ in cases[:6]:
        arrow(ax, (15, 40), (cx - 22, cy), color=PALETTE["muted"], lw=0.8, style="-")
    for cx, cy, _ in cases:
        arrow(ax, (95, 18), (76, cy), color=PALETTE["muted"], lw=0.8, style="-")
    return save(fig, "acct_usecase")


def acct_activity():
    fig, ax = new_canvas(10, 10, xlim=(0, 100), ylim=(0, 100))
    title(ax, "Activity — Atomic posting and reporting flow", y=97)
    _start_end(ax, 50, 93, "Start")
    arrow(ax, (50, 91.5), (50, 89), color=PALETTE["muted"])
    _activity_action(ax, 25, 87, 50, 4, "Source document (invoice / bill / payment) submitted",
                     fc=PALETTE["primary_bg"], ec=PALETTE["primary"], fontsize=9)
    arrow(ax, (50, 87), (50, 84), color=PALETTE["muted"])
    _activity_action(ax, 25, 78, 50, 4, "Validate posting period is open",
                     fc=PALETTE["warn_bg"], ec=PALETTE["warn"])
    arrow(ax, (50, 78), (50, 75), color=PALETTE["muted"])
    _activity_action(ax, 25, 71, 50, 4, "Open DB transaction",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    arrow(ax, (50, 71), (50, 68), color=PALETTE["muted"])
    _activity_action(ax, 25, 64, 50, 4, "Build journal entry (draft)",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"])
    arrow(ax, (50, 64), (50, 61), color=PALETTE["muted"])
    _activity_action(ax, 25, 57, 50, 4, "Insert balanced journal_lines (debit + credit)",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"], fontsize=8.5)
    arrow(ax, (50, 57), (50, 54), color=PALETTE["muted"])
    decision(ax, 42, 45, "Σ debit\n== Σ credit?", w=16, h=9)
    arrow(ax, (58, 49), (80, 49), color=PALETTE["muted"], label="No")
    _activity_action(ax, 70, 46.5, 26, 5, "ROLLBACK,\nreturn error",
                     fc=PALETTE["danger_bg"], ec=PALETTE["danger"], fontsize=8.5)
    arrow(ax, (50, 45), (50, 41), color=PALETTE["muted"], label="Yes")
    _activity_action(ax, 25, 36, 50, 4, "UPDATE status = posted; write audit_log",
                     fc=PALETTE["accent_bg"], ec=PALETTE["accent"], fontsize=8.5)
    arrow(ax, (50, 36), (50, 33), color=PALETTE["muted"])
    _activity_action(ax, 25, 29, 50, 4, "COMMIT")
    arrow(ax, (50, 29), (50, 26), color=PALETTE["muted"])
    _activity_action(ax, 25, 22, 50, 4, "Reports recompute (TB / P&L / BS / aging)",
                     fc=PALETTE["primary_bg"], ec=PALETTE["primary"], fontsize=8.5)
    arrow(ax, (50, 22), (50, 18), color=PALETTE["muted"])
    _start_end(ax, 50, 14, "End", fc=PALETTE["accent"])
    return save(fig, "acct_activity")


def acct_sequence():
    fig, ax = new_canvas(15, 8, xlim=(0, 160), ylim=(0, 70))
    title(ax, "Sequence — Generating the trial balance report", y=67)
    actors = [
        (10,  "User",                                                PALETTE["ink"]),
        (36,  "ReportsPage",                                         PALETTE["primary"]),
        (66,  "/reports/trial-balance",                              PALETTE["accent"]),
        (98,  "AccountingReportsService",                            PALETTE["accent"]),
        (138, "MySQL\n(journal_entries,\njournal_lines, COA)",       PALETTE["purple"]),
    ]
    for x, l, c in actors:
        lifeline(ax, x, 56, 6, l, color=c)
    msg(ax, 10, 36, 50, "select date range")
    msg(ax, 36, 66, 46, "GET /reports/trial-balance?from=..&to=..")
    msg(ax, 66, 98, 42, "authenticate, resolve company")
    msg(ax, 98, 138, 38, "SELECT posted journal lines in range")
    msg(ax, 98, 138, 34, "aggregate debits/credits by account")
    msg(ax, 138, 98, 30, "rows", dashed=True)
    msg(ax, 98, 66, 26, "{accounts, totals}", dashed=True)
    msg(ax, 66, 36, 22, "200 OK", dashed=True)
    msg(ax, 36, 10, 18, "render TB, export to CSV", dashed=True)
    return save(fig, "acct_sequence")


def acct_wireframe():
    fig, ax = new_canvas(14, 8, xlim=(0, 140), ylim=(0, 80))
    title(ax, "Wireframe — Reports · Trial Balance", y=78)
    _browser_frame(ax, "Reports")
    _app_chrome(ax, "Reports")
    # nav strip for reports
    tabs = [("Trial balance", True), ("P&L", False), ("Balance sheet", False),
            ("AR aging", False), ("AP aging", False), ("Reconciliation", False)]
    tx = 28
    for label, active in tabs:
        w = max(18, len(label) * 0.8 + 4)
        color = PALETTE["danger"] if active else PALETTE["line"]
        ax.add_patch(FancyBboxPatch((tx, 58), w, 4.5,
                                    boxstyle="round,pad=0.05,rounding_size=0.6",
                                    fc=color if active else "white", ec=color))
        ax.text(tx + w / 2, 60.2, label, ha="center", va="center",
                fontsize=9, color="white" if active else PALETTE["muted"],
                weight="bold" if active else "normal")
        tx += w + 2
    # Date controls
    ax.add_patch(FancyBboxPatch((28, 50), 108, 5,
                                boxstyle="round,pad=0.1,rounding_size=0.6",
                                fc="white", ec=PALETTE["line"]))
    ax.text(30, 52.5, "Period:", ha="left", va="center", fontsize=9, color=PALETTE["muted"])
    ax.text(42, 52.5, "01 May 2026  →  26 May 2026", ha="left", va="center",
            fontsize=9.5, color=PALETTE["ink"], weight="bold")
    ax.text(120, 52.5, "Export CSV", ha="left", va="center",
            fontsize=9.5, color=PALETTE["primary"], weight="bold")

    _table_mock(ax, 28, 8, 108, 40,
                ["Code", "Account", "Type", "Debit (NPR)", "Credit (NPR)"],
                [
                    ["1000", "Cash & Bank",            "Asset",     "412,500",  ""],
                    ["1200", "Accounts Receivable",    "Asset",     "312,210",  ""],
                    ["1300", "Inventory",              "Asset",     "1,204,800", ""],
                    ["2000", "Accounts Payable",       "Liability", "",        "184,300"],
                    ["3000", "Owner's Equity",         "Equity",    "",        "1,500,000"],
                    ["4000", "Sales Revenue",          "Income",    "",        "980,540"],
                    ["5000", "Cost of Goods Sold",     "COGS",      "612,330", ""],
                    ["TOTAL", "Σ debits = Σ credits",  "—",         "2,541,840", "2,541,840"],
                ],
                header_color=PALETTE["danger"])
    return save(fig, "acct_wireframe")


# =============================================================================
# Main
# =============================================================================

ALL_FIGS = [
    auth_usecase, auth_activity, auth_sequence, auth_wireframe,
    rel_usecase, rel_activity, rel_sequence, rel_wireframe,
    inv_usecase, inv_activity, inv_sequence, inv_wireframe,
    sales_usecase, sales_activity, sales_sequence, sales_wireframe,
    proc_usecase, proc_activity, proc_sequence, proc_wireframe,
    settle_usecase, settle_activity, settle_sequence, settle_wireframe,
    acct_usecase, acct_activity, acct_sequence, acct_wireframe,
]

if __name__ == "__main__":
    for fn in ALL_FIGS:
        print(fn())
