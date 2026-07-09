"""Inject generated figures and content tables into the FinTrac report docx.

Reads the existing humanized report, finds each empty placeholder
paragraph (mapped by paragraph index), and inserts:

* a centered image (with a caption styled paragraph) for diagram slots, or
* a styled docx Table for SRS / testing / milestones / risk slots.

The figure numbering also feeds a regenerated "Table of Figures" list at
section 6.

A new copy of the docx is written next to the original with the
`_With_Figures.docx` suffix; the original is not touched in-place.
"""

from __future__ import annotations

import os
from copy import deepcopy
from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "docs", "FinTrac_Final_Report_Draft_Humanized.docx")
OUT = os.path.join(ROOT, "docs", "FinTrac_Final_Report_With_Figures.docx")
FIG = os.path.join(ROOT, "docs", "figures")


# ---------------------------------------------------------------------------
# Helpers to insert figures, captions and tables before a paragraph
# ---------------------------------------------------------------------------

def _new_paragraph_relative(paragraph, position: str):
    """Create an empty paragraph immediately before/after `paragraph`."""
    new_p = OxmlElement("w:p")
    if position == "before":
        paragraph._p.addprevious(new_p)
    elif position == "after":
        paragraph._p.addnext(new_p)
    else:
        raise ValueError(position)
    from docx.text.paragraph import Paragraph as DocxParagraph
    return DocxParagraph(new_p, paragraph._parent)


def _insert_table_before(paragraph, rows: int, cols: int):
    """Create a docx Table immediately before `paragraph`."""
    doc = paragraph.part.document
    table = doc.add_table(rows=rows, cols=cols)
    table.style = "Light Grid Accent 1"
    # Move the table from the end of the body to before `paragraph`.
    tbl_xml = table._tbl
    tbl_xml.getparent().remove(tbl_xml)
    paragraph._p.addprevious(tbl_xml)
    return table


def _style_header_row(row, *, fill="1d4ed8"):
    for cell in row.cells:
        # Fill
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), fill)
        tcPr.append(shd)
        # Vertical center + bold white runs
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        for p in cell.paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)


def _fill_table(table, header, rows, *, header_fill="1d4ed8"):
    for i, h in enumerate(header):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _style_header_row(table.rows[0], fill=header_fill)
    for r_idx, row_vals in enumerate(rows, start=1):
        if r_idx >= len(table.rows):
            table.add_row()
        for c_idx, value in enumerate(row_vals):
            cell = table.rows[r_idx].cells[c_idx]
            cell.text = str(value)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(10)


@dataclass
class FigureSlot:
    """A figure to insert at `paragraph_index` (0-based)."""
    paragraph_index: int
    filename: str
    caption: str
    width_in: float = 6.5  # ~A4 portrait usable width is ~6.3"


@dataclass
class TableSlot:
    """A table to insert at `paragraph_index` (0-based)."""
    paragraph_index: int
    header: List[str]
    rows: List[List[str]]
    caption: Optional[str] = None
    header_fill: str = "1d4ed8"


# ---------------------------------------------------------------------------
# Content definitions
# ---------------------------------------------------------------------------

# Mapping from report paragraph index → action.
# Paragraph indices come from the original document scan (see earlier dump).

FIGURE_SLOTS: List[FigureSlot] = [
    # 5.1 System overview
    FigureSlot(161, "01_architecture.png",       "System Architecture Diagram"),
    FigureSlot(163, "02_erd.png",                "Entity Relationship Diagram (core tables)"),
    FigureSlot(165, "03_func_decomp.png",        "Functional Decomposition Diagram"),

    # 4. Technology and Tools
    FigureSlot(150, "04_tech_stack.png",         "Technology Stack and Tooling"),

    # 3.3 Iterative Delivery Strategy
    FigureSlot(138, "05_iterative_delivery.png", "Iterative Delivery Strategy across seven sprints"),

    # 5.3 Auth & KYC
    FigureSlot(175, "auth_activity.png",         "Activity Diagram — Signup with email OTP and KYC review"),
    FigureSlot(177, "auth_usecase.png",          "Use Case Diagram — Authentication, User Profile and KYC"),
    FigureSlot(179, "auth_wireframe.png",        "Wireframe — Signup screen"),
    FigureSlot(181, "auth_sequence.png",         "Sequence Diagram — Signup with email OTP"),

    # 5.4 Business Relationships
    FigureSlot(192, "rel_activity.png",          "Activity Diagram — Inviting and connecting a partner"),
    FigureSlot(194, "rel_usecase.png",           "Use Case Diagram — Business Relationships and Master Data"),
    FigureSlot(196, "rel_wireframe.png",         "Wireframe — Relationships page"),
    FigureSlot(198, "rel_sequence.png",          "Sequence Diagram — Invite, accept and link a partner"),

    # 5.5 Inventory
    FigureSlot(208, "inv_activity.png",          "Activity Diagram — Stock adjustment with ledger authority"),
    FigureSlot(210, "inv_usecase.png",           "Use Case Diagram — Inventory and Stock Control"),
    FigureSlot(212, "inv_wireframe.png",         "Wireframe — Inventory · Stock Balances"),
    FigureSlot(214, "inv_sequence.png",          "Sequence Diagram — Post a stock adjustment"),

    # 5.6 Sales
    FigureSlot(225, "sales_activity.png",        "Activity Diagram — Order-to-cash workflow"),
    FigureSlot(227, "sales_usecase.png",         "Use Case Diagram — Sales Documents and Receivables"),
    FigureSlot(229, "sales_wireframe.png",       "Wireframe — Sales · Invoices"),
    FigureSlot(231, "sales_sequence.png",        "Sequence Diagram — Post a sales invoice (stock item)"),

    # 5.7 Procurement
    FigureSlot(243, "proc_activity.png",         "Activity Diagram — Procure-to-pay workflow"),
    FigureSlot(245, "proc_usecase.png",          "Use Case Diagram — Procurement Documents and Payables"),
    FigureSlot(247, "proc_wireframe.png",        "Wireframe — Procurement · Purchase Bills"),
    FigureSlot(249, "proc_sequence.png",         "Sequence Diagram — Goods receipt + matched purchase bill"),

    # 5.8 Settlements
    FigureSlot(260, "settle_activity.png",       "Activity Diagram — Settle a vendor payment via Khalti"),
    FigureSlot(262, "settle_usecase.png",        "Use Case Diagram — Payments and Settlement Allocation"),
    FigureSlot(264, "settle_wireframe.png",      "Wireframe — Settlements page"),
    FigureSlot(266, "settle_sequence.png",       "Sequence Diagram — Khalti vendor payment + allocation"),

    # 5.9 Accounting & Reports
    FigureSlot(277, "acct_activity.png",         "Activity Diagram — Atomic posting and reporting flow"),
    FigureSlot(279, "acct_usecase.png",          "Use Case Diagram — Accounting Engine and Financial Reporting"),
    FigureSlot(281, "acct_wireframe.png",        "Wireframe — Reports · Trial Balance"),
    FigureSlot(283, "acct_sequence.png",         "Sequence Diagram — Generating the trial balance report"),

    # 8.2 Gantt
    FigureSlot(326, "06_gantt.png",              "Indicative Gantt Chart for the project"),
]


# ---------------------------------------------------------------------------
# Tables (SRS, testing, similar systems, milestones, backlog, risk)
# ---------------------------------------------------------------------------

def srs(slot_index, subsystem, reqs):
    header = ["ID", "Type", "Requirement", "Priority"]
    rows = [[id_, type_, desc, prio] for id_, type_, desc, prio in reqs]
    return TableSlot(slot_index, header, rows,
                     caption=f"SRS — {subsystem}",
                     header_fill="1d4ed8")


def testing(slot_index, subsystem, tests):
    header = ["Test ID", "Scenario", "Method", "Expected outcome", "Result"]
    rows = [list(t) for t in tests]
    return TableSlot(slot_index, header, rows,
                     caption=f"Testing — {subsystem}",
                     header_fill="0f766e")


TABLE_SLOTS: List[TableSlot] = [
    # ----------------- 2.6 similar systems comparison -----------------
    TableSlot(
        122,
        ["System", "Hosting", "Inventory", "Receivables / Payables",
         "Reports", "FinTrac equivalent"],
        [
            ["Xero",        "Cloud (subscription)", "Lite",         "Strong", "Strong",
             "Core sales, AR / AP and reports"],
            ["QuickBooks",  "Cloud / desktop",      "Strong",       "Strong", "Strong",
             "Sales, procurement, inventory, reports"],
            ["Zoho Books",  "Cloud (subscription)", "Strong",       "Strong", "Medium",
             "Modular sales and procurement workflows"],
            ["TallyPrime",  "Desktop (mostly)",     "Strong",       "Strong", "Strong",
             "Same scope, browser-first"],
            ["Wave",        "Cloud (free tier)",    "None",         "Basic",  "Basic",
             "FinTrac adds inventory + procurement"],
            ["FinTrac",     "Self-hosted / cloud",  "Item + ledger", "Document-driven", "TB, P&L, BS, aging, reconciliation",
             "—"],
        ],
        caption="Comparison of similar systems with FinTrac coverage",
        header_fill="6d28d9",
    ),

    # ----------------- 3.6 milestones table -----------------
    TableSlot(
        147,
        ["#", "Milestone", "Indicative week", "Deliverable"],
        [
            ["1", "Project planning and supervisor sign-off",        "Week 2",  "Approved proposal"],
            ["2", "System design and wireframes",                    "Week 5",  "Architecture + wireframes"],
            ["3", "Auth, KYC, master data scaffolding",              "Week 8",  "Sprint 1 + 2 demo"],
            ["4", "Sales and procurement workflows",                 "Week 14", "Order-to-cash & procure-to-pay"],
            ["5", "Accounting engine and double-entry posting",      "Week 18", "Posted journals + reports"],
            ["6", "Settlements + Khalti integration",                "Week 21", "Payments and allocations"],
            ["7", "Final hardening, reconciliation, draft report",   "Week 24", "Backend tests + draft"],
            ["8", "Final report, viva and submission",               "Week 28", "Final report + artefact"],
        ],
        caption="Indicative milestones and deliverables",
        header_fill="0f766e",
    ),

    # ----------------- 8.3 milestones and deliverables -----------------
    TableSlot(
        328,
        ["#", "Milestone", "Status", "Evidence"],
        [
            ["M1", "Auth and KYC scaffolding",        "Done",        "AuthPages, KYC routes, tests"],
            ["M2", "Master data + relationships",      "Done",        "BusinessRelationshipService + tests"],
            ["M3", "Sales documents and receivables",  "Done",        "Sales services + order-to-cash test"],
            ["M4", "Procurement and payables",         "Done",        "Procurement services + flow test"],
            ["M5", "Inventory ledger authority",       "Done",        "InventoryLedgerService + tests"],
            ["M6", "Accounting engine and journals",   "Done",        "AccountingEngine + posting tests"],
            ["M7", "Settlements and Khalti",           "Done",        "Settlement services + payment tests"],
            ["M8", "Reports and reconciliation",       "Done",        "AccountingReportsService + tests"],
            ["M9", "Final report and figures",         "In progress", "This document"],
        ],
        caption="Milestones and deliverables status",
        header_fill="1d4ed8",
    ),

    # ----------------- 8.4 backlog and sprint evidence -----------------
    TableSlot(
        330,
        ["Sprint", "Theme", "Selected stories", "Outcome"],
        [
            ["1", "Foundation",        "Signup, OTP, login, KYC upload, protected routes",        "Auth context, JWT, KYC store"],
            ["2", "Master data",       "Items, warehouses, business relationships, item-vendor",  "Master CRUD, legacy compat"],
            ["3", "Sales workflow",    "Quotes, orders, invoices, credit notes",                  "Document editor, status workflow"],
            ["4", "Procure-to-pay",    "Purchase orders, goods receipts, bills, debit notes",     "Receipts before bills (no double-recv)"],
            ["5", "Accounting engine", "Atomic posting, COGS, tax, audit logs, period close",     "AccountingEngine + balanced journals"],
            ["6", "Settlements",       "Receipts, payments, allocations, Khalti redirect",        "PaymentService, KhaltiVendorService"],
            ["7", "Reports & harden",  "TB, P&L, BS, aging, reconciliation, dashboards",          "ReportsWorkspace, reconciliation drill"],
        ],
        caption="Sprint backlog summary and outcomes",
        header_fill="b45309",
    ),

    # ----------------- 8.5 risk log -----------------
    TableSlot(
        332,
        ["ID", "Risk", "Likelihood", "Impact", "Mitigation"],
        [
            ["R1", "Schema drift between legacy and V2 tables",     "Medium", "High",
             "Maintain migration scripts, legacy write guard, deprecation in api.ts"],
            ["R2", "Posting test regression after refactor",        "Medium", "High",
             "Atomic posting tests, CI run locally, status assertions"],
            ["R3", "Email OTP delivery failure (Gmail SMTP rate)",   "Low",    "Medium",
             "Retry / resend, configurable provider, OTP TTL"],
            ["R4", "Khalti sandbox / production differences",       "Low",    "Medium",
             "Server-side initiate + pidx verify, environment-driven keys"],
            ["R5", "Multi-tenant scope leak between companies",     "Low",    "Critical",
             "company_id everywhere, controller resolves company from token"],
            ["R6", "Loss of MySQL data (single host)",              "Low",    "High",
             "Periodic backups, schema versioning, transactional posting"],
            ["R7", "Concurrent edit on draft documents",            "Medium", "Medium",
             "Optimistic status checks, BEGIN/lock on post, audit logs"],
            ["R8", "Report performance on large ledger",            "Low",    "Medium",
             "Aggregated queries, COA caching, fiscal period scoping"],
        ],
        caption="Project risk log",
        header_fill="b91c1c",
    ),

    # ----------------- SRS tables for each subsystem -----------------
    srs(173, "Authentication, User Profile and KYC", [
        ["AUTH-F1", "Functional", "Users can register with name, email and password.", "Must"],
        ["AUTH-F2", "Functional", "Email OTP must be verified within 10 minutes of signup.", "Must"],
        ["AUTH-F3", "Functional", "Users can upload citizenship, PAN/VAT and company registration as KYC.", "Must"],
        ["AUTH-F4", "Functional", "Admin can review submitted KYC and approve or reject with a reason.", "Must"],
        ["AUTH-F5", "Functional", "All application routes outside login/signup require a valid JWT.", "Must"],
        ["AUTH-N1", "Non-functional", "Passwords are stored as bcrypt hashes; never in plain text.", "Must"],
        ["AUTH-N2", "Non-functional", "Uploaded KYC files are limited by type and size on the backend.", "Should"],
    ]),
    srs(190, "Business Relationships and Master Data", [
        ["REL-F1", "Functional", "Users can invite another registered company to a buyer/seller relationship.", "Must"],
        ["REL-F2", "Functional", "Invited partners can accept or reject relationship invitations.", "Must"],
        ["REL-F3", "Functional", "Users can keep legacy clients and vendors for offline counterparties.", "Should"],
        ["REL-F4", "Functional", "Active relationships surface as selectable counterparties on document forms.", "Must"],
        ["REL-N1", "Non-functional", "Counterparty queries must be scoped by company_id.", "Must"],
    ]),
    srs(206, "Inventory and Stock Control", [
        ["INV-F1", "Functional", "Users can create items, warehouses and item-vendor links.", "Must"],
        ["INV-F2", "Functional", "Stock balances derive from posted stock_movements, not direct edits.", "Must"],
        ["INV-F3", "Functional", "Stock adjustments must produce balanced inventory gain/loss journals.", "Must"],
        ["INV-F4", "Functional", "Stock transfers move quantity between warehouses without affecting valuation.", "Must"],
        ["INV-N1", "Non-functional", "Inventory writes are blocked outside open posting periods.", "Must"],
        ["INV-N2", "Non-functional", "Inventory tests verify ledger authority and no double-receipt.", "Should"],
    ]),
    srs(223, "Sales Documents and Receivables", [
        ["SAL-F1", "Functional", "Users can create sales quotes, orders and invoices as drafts.", "Must"],
        ["SAL-F2", "Functional", "Documents must move through lifecycle states (draft, submitted, approved, posted, void).", "Must"],
        ["SAL-F3", "Functional", "Posting a stock-item invoice must create COGS and inventory journal lines.", "Must"],
        ["SAL-F4", "Functional", "Sales credit notes must reverse the original revenue and AR effect.", "Must"],
        ["SAL-N1", "Non-functional", "Posted invoices are immutable; corrections happen via credit notes.", "Must"],
        ["SAL-N2", "Non-functional", "Receivables aging is derived from posted documents and allocations.", "Must"],
    ]),
    srs(241, "Procurement Documents and Payables", [
        ["PRC-F1", "Functional", "Users can create purchase orders, goods receipts and bills as drafts.", "Must"],
        ["PRC-F2", "Functional", "Posting a goods receipt must create stock movements but not financial journals.", "Must"],
        ["PRC-F3", "Functional", "Posting a purchase bill must create AP / inventory / tax journals.", "Must"],
        ["PRC-F4", "Functional", "Bill lines linked to GRN lines must skip duplicate stock receipt.", "Must"],
        ["PRC-F5", "Functional", "Debit notes must reverse vendor liability and adjust inventory if applicable.", "Must"],
        ["PRC-N1", "Non-functional", "Payables aging is derived from posted bills minus allocations.", "Must"],
    ]),
    srs(258, "Payments, Settlements and Allocation", [
        ["SET-F1", "Functional", "Users can record incoming receipts and outgoing vendor payments.", "Must"],
        ["SET-F2", "Functional", "Payments can be allocated to multiple invoices or bills.", "Must"],
        ["SET-F3", "Functional", "Unapplied amounts must be posted to customer advances or vendor prepayments.", "Must"],
        ["SET-F4", "Functional", "Vendor payments support a Khalti redirect flow with pidx verification.", "Should"],
        ["SET-N1", "Non-functional", "All settlement writes happen inside a single DB transaction.", "Must"],
        ["SET-N2", "Non-functional", "Khalti integration uses server-side initiate and verify.", "Must"],
    ]),
    srs(275, "Accounting Engine and Financial Reporting", [
        ["ACT-F1", "Functional", "Posting must create a journal_entry plus balanced journal_lines.", "Must"],
        ["ACT-F2", "Functional", "Posted journals are immutable; reversals use new entries.", "Must"],
        ["ACT-F3", "Functional", "Posting must respect fiscal period status (open / closed).", "Must"],
        ["ACT-F4", "Functional", "Trial balance, P&L and balance sheet must derive from posted journals.", "Must"],
        ["ACT-F5", "Functional", "Aging reports must derive from documents + allocations.", "Must"],
        ["ACT-N1", "Non-functional", "Audit logs record actor, entity, action and timestamps.", "Must"],
        ["ACT-N2", "Non-functional", "Σ debits = Σ credits is asserted before commit.", "Must"],
    ]),

    # ----------------- Testing tables for each subsystem -----------------
    testing(186, "Authentication, User Profile and KYC", [
        ["AUTH-T1", "Sign up with valid details", "Manual + API",
         "Pending signup row + OTP email", "Pass"],
        ["AUTH-T2", "Verify OTP within 10 minutes", "Manual + API",
         "User materialised, JWT issued", "Pass"],
        ["AUTH-T3", "Login with wrong password",  "Manual",
         "401 with friendly error", "Pass"],
        ["AUTH-T4", "KYC upload with disallowed type", "Manual",
         "Rejected by multer filter", "Pass"],
        ["AUTH-T5", "Admin approves KYC", "Manual",
         "Status flips, banner clears", "Pass"],
    ]),
    testing(202, "Business Relationships and Master Data", [
        ["REL-T1", "Invite already-registered partner", "Automated (business-relationship-service)",
         "Invitation row, partner sees it", "Pass"],
        ["REL-T2", "Accept invitation",                 "Automated",
         "Relationship active, both sides see it", "Pass"],
        ["REL-T3", "Create legacy client without account", "Manual",
         "Legacy record stored, usable in invoice", "Pass"],
        ["REL-T4", "Counterparty scope by company",       "Automated (counterparty-refactor)",
         "Cross-company lookup returns nothing", "Pass"],
    ]),
    testing(219, "Inventory and Stock Control", [
        ["INV-T1", "Item + warehouse CRUD",                "Manual + API", "Records persist, validations fire", "Pass"],
        ["INV-T2", "Stock adjustment posts ledger entry",  "Automated (inventory-ledger-authority)",
         "stock_movement + balanced journal", "Pass"],
        ["INV-T3", "Stock transfer keeps total value",     "Automated", "Inventory net change = 0", "Pass"],
        ["INV-T4", "Item-vendor link uniqueness",          "Automated (inventory-item-vendor-links)",
         "Duplicate insert rejected", "Pass"],
    ]),
    testing(237, "Sales Documents and Receivables", [
        ["SAL-T1", "Order-to-cash happy path",                "Automated (order-to-cash-flow)",
         "Quote → invoice → posted", "Pass"],
        ["SAL-T2", "Stock invoice posting creates COGS",      "Automated (sales-invoice-cogs)",
         "COGS line + inventory reduction", "Pass"],
        ["SAL-T3", "Credit note reverses revenue and AR",     "Automated (returns-documents)",
         "Balanced reversal journal", "Pass"],
        ["SAL-T4", "Cross-tenant posting is blocked",         "Automated (atomic-posting)",
         "Posting only mutates correct company", "Pass"],
    ]),
    testing(254, "Procurement Documents and Payables", [
        ["PRC-T1", "Procure-to-pay happy path",                 "Automated (procurement-flow)",
         "PO → GRN → bill → posted", "Pass"],
        ["PRC-T2", "Goods receipt creates only stock movement", "Automated", "No journal until bill posts", "Pass"],
        ["PRC-T3", "Bill linked to GRN does not double-receive", "Automated",
         "stock_movement count unchanged on bill", "Pass"],
        ["PRC-T4", "Debit note reverses payable and stock",      "Automated (returns-documents)",
         "Balanced reversal journal", "Pass"],
    ]),
    testing(271, "Payments, Settlements and Allocation", [
        ["SET-T1", "Receipt fully allocated to invoices",  "Automated (settlement-advance-accounting)",
         "AR cleared, no advance", "Pass"],
        ["SET-T2", "Customer overpayment",                  "Automated",
         "Unapplied amount posted to advances", "Pass"],
        ["SET-T3", "Vendor advance posts to prepayments",   "Automated",
         "Balanced prepayment journal", "Pass"],
        ["SET-T4", "Khalti pidx verification",              "Manual (sandbox)",
         "pidx Completed → payment + journal saved", "Pass"],
    ]),
    testing(290, "Accounting Engine and Financial Reporting", [
        ["ACT-T1", "Posting is atomic and balanced",          "Automated (atomic-posting)",
         "Rollback on Σ debit ≠ Σ credit", "Pass"],
        ["ACT-T2", "Approval workflow enforces state",         "Automated (approval-workflow)",
         "Status transitions only on allowed actions", "Pass"],
        ["ACT-T3", "Reconciliation report flags variance",     "Automated (reconciliation-reports)",
         "Variance row when subledger ≠ control", "Pass"],
        ["ACT-T4", "Counterparty rollups",                     "Automated (accounting-reports-counterparty)",
         "Aging matches AR/AP control account", "Pass"],
    ]),
]


# ---------------------------------------------------------------------------
# Main inserter
# ---------------------------------------------------------------------------

def insert_figure(paragraph, fig_path, caption, fig_number, width_in=6.5):
    """Replace the empty `paragraph` with a centered image + caption."""
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.add_picture(fig_path, width=Inches(width_in))
    caption_para = _new_paragraph_relative(paragraph, "after")
    caption_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_run = caption_para.add_run(f"Figure {fig_number}: {caption}")
    cap_run.italic = True
    cap_run.font.size = Pt(10)
    cap_run.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
    return caption_para


def insert_table(paragraph, slot: TableSlot, table_number: int):
    """Replace the empty paragraph with a styled Table and caption."""
    table = _insert_table_before(paragraph, rows=1, cols=len(slot.header))
    _fill_table(table, slot.header, slot.rows, header_fill=slot.header_fill)
    # Use the empty paragraph itself as the caption holder.
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(
        f"Table {table_number}: {slot.caption}" if slot.caption else ""
    )
    run.italic = True
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x47, 0x55, 0x69)


def rebuild_table_of_figures(doc, figure_captions):
    """Find the paragraph after the 'Table of Figures' heading and write a
    simple list of all inserted figures."""
    paragraphs = list(doc.paragraphs)
    idx = None
    for i, p in enumerate(paragraphs):
        if p.text.strip() == "Table of Figures" and p.style.name.startswith("Heading"):
            idx = i
            break
    if idx is None:
        return
    target = paragraphs[idx + 1] if idx + 1 < len(paragraphs) else None
    if target is None:
        return
    # Clear any text in the target paragraph
    for r in list(target.runs):
        r.text = ""
    first = True
    for n, caption in figure_captions:
        if first:
            line = target
            first = False
        else:
            line = _new_paragraph_relative(target, "after")
            target = line
        line.alignment = WD_ALIGN_PARAGRAPH.LEFT
        r = line.add_run(f"Figure {n}: {caption}")
        r.font.size = Pt(11)


def main():
    if not os.path.exists(SRC):
        raise SystemExit(f"Source docx not found: {SRC}")

    doc = Document(SRC)

    # Snapshot paragraph identities BEFORE inserting, so we can resolve each
    # slot by its original index (insertions later shift python indices but
    # the captured XML elements stay valid).
    original_paragraphs = list(doc.paragraphs)

    # Validate that every targeted paragraph index is actually empty —
    # otherwise we'd be overwriting authored content.
    target_indices = (
        [s.paragraph_index for s in FIGURE_SLOTS] +
        [s.paragraph_index for s in TABLE_SLOTS]
    )
    for idx in target_indices:
        if idx >= len(original_paragraphs):
            raise SystemExit(f"Paragraph index {idx} out of range "
                             f"(total {len(original_paragraphs)})")
        if original_paragraphs[idx].text.strip():
            print(f"WARNING: paragraph {idx} is not empty: "
                  f"{original_paragraphs[idx].text[:80]!r}")

    # ---------------- Insert figures ----------------
    figure_captions = []
    for n, slot in enumerate(FIGURE_SLOTS, start=1):
        path = os.path.join(FIG, slot.filename)
        if not os.path.exists(path):
            raise SystemExit(f"Figure missing: {path}")
        insert_figure(original_paragraphs[slot.paragraph_index], path,
                      slot.caption, n, width_in=slot.width_in)
        figure_captions.append((n, slot.caption))

    # ---------------- Insert tables ----------------
    # NOTE: the source docx already ships with populated SRS / testing /
    # milestones / backlog / risk / similar-systems tables in the same
    # body positions, so we no longer inject duplicates. The TABLE_SLOTS
    # list is kept for reference / re-enablement.
    # for n, slot in enumerate(TABLE_SLOTS, start=1):
    #     insert_table(original_paragraphs[slot.paragraph_index], slot, n)

    # ---------------- Table of Figures ----------------
    rebuild_table_of_figures(doc, figure_captions)

    doc.save(OUT)
    print(f"OK → {OUT}")
    print(f"   {len(FIGURE_SLOTS)} figures inserted")
    print(f"   (table inserts skipped — docx ships with populated tables already)")


if __name__ == "__main__":
    main()
