from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = Path(__file__).resolve().parents[1] / "docs" / "FinTrac_Final_Report_Draft.docx"

BLUE = RGBColor(0x2E, 0x74, 0xB5)
DARK_BLUE = RGBColor(0x1F, 0x4D, 0x78)
INK = RGBColor(0x00, 0x00, 0x00)
MUTED = RGBColor(0x55, 0x55, 0x55)
LIGHT_FILL = "F2F4F7"


def set_run_font(run, name="Calibri", size=None, color=None, bold=None, italic=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def setup_document(doc):
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)
    section.different_first_page_header_footer = True

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.333
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 18, 10),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    return doc


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def set_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("FinTrac Final Year Project Report | Page ")
    set_run_font(r, size=9, color=MUTED)
    add_page_number(p)


def add_toc_field(doc):
    p = doc.add_paragraph()
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = r'TOC \o "1-3" \h \z \u'
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "Update this field in Word to generate the table of contents."
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(text)
    run._r.append(fld_end)


def heading(doc, text, level=1):
    return doc.add_heading(text, level=level)


def para(doc, text="", style=None):
    p = doc.add_paragraph(style=style)
    if text:
        r = p.add_run(text)
        set_run_font(r)
    return p


def centered_para(doc, text, size=11, bold=False, color=INK, after=8):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold, color=color)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(item)
        set_run_font(r)


def add_numbers(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(item)
        set_run_font(r)


def cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, bottom=80, start=120, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in [("top", top), ("bottom", bottom), ("start", start), ("end", end)]:
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_cell_width(cell, width_dxa):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_table_width(table, width_dxa=9360, indent_dxa=120):
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(width_dxa))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), str(indent_dxa))
    tbl_ind.set(qn("w:type"), "dxa")


def set_table_grid(table, widths):
    tbl_grid = table._tbl.tblGrid
    for child in list(tbl_grid):
        tbl_grid.remove(child)
    for width in widths:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        tbl_grid.append(grid_col)


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_table_width(table)
    if widths is None:
        widths = [9360 // len(headers)] * len(headers)
    set_table_grid(table, widths)
    hdr = table.rows[0].cells
    for i, text in enumerate(headers):
        hdr[i].text = ""
        set_cell_width(hdr[i], widths[i])
        set_cell_margins(hdr[i])
        cell_shading(hdr[i], LIGHT_FILL)
        hdr[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = hdr[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        set_run_font(r, size=10, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cells[i].text = ""
            set_cell_width(cells[i], widths[i])
            set_cell_margins(cells[i])
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(text))
            set_run_font(r, size=9.5)
    para(doc)
    return table


def add_empty_figure_slot(doc, title):
    heading(doc, title, 3)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(96)


def add_reference(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.first_line_indent = Inches(-0.35)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_run_font(r)


def add_cover(doc):
    for _ in range(3):
        para(doc)
    centered_para(doc, "Project and Professionalism (6CS007)", size=14, bold=True, color=DARK_BLUE, after=14)
    centered_para(doc, "Final Year Project", size=16, bold=True, color=DARK_BLUE, after=26)
    centered_para(doc, "FinTrac", size=28, bold=True, color=BLUE, after=8)
    centered_para(
        doc,
        "Design and Development of a Cloud-Based Accounting and Business Management System for Small and Medium-Sized Enterprises (SMEs)",
        size=16,
        bold=True,
        color=INK,
        after=32,
    )
    metadata = [
        ("Student Name", "Rhys Maharjan"),
        ("University ID", "2408970"),
        ("Course", "BSc (Hons) Computer Science"),
        ("Supervisor", "Mr. Santosh Sapkota"),
        ("Reader", "Mr. Raj Pradhan"),
        ("Institution", "Herald College Kathmandu / University of Wolverhampton"),
        ("Date of Submission", "25 May 2026"),
    ]
    table = doc.add_table(rows=len(metadata), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_width(table, width_dxa=7200, indent_dxa=0)
    set_table_grid(table, [2400, 4800])
    for row, (label, value) in zip(table.rows, metadata):
        row.cells[0].text = ""
        row.cells[1].text = ""
        set_cell_width(row.cells[0], 2400)
        set_cell_width(row.cells[1], 4800)
        for cell in row.cells:
            set_cell_margins(cell, top=60, bottom=60)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = row.cells[0].paragraphs[0]
        r = p.add_run(label)
        set_run_font(r, bold=True)
        p = row.cells[1].paragraphs[0]
        r = p.add_run(value)
        set_run_font(r)
    doc.add_page_break()


def add_front_matter(doc):
    heading(doc, "Title and Declaration Sheet", 1)
    para(
        doc,
        "Project title: FinTrac: Design and Development of a Cloud-Based Accounting and Business Management System for Small and Medium-Sized Enterprises (SMEs).",
    )
    para(
        doc,
        "I declare that this final year project report is my own work except where references have been made to the work of others. The software artefact, written report, and supporting materials have been prepared for the Project and Professionalism module and have not been submitted elsewhere for another award.",
    )
    para(doc, "Student name: Rhys Maharjan")
    para(doc, "University ID: 2408970")
    para(doc, "Signature: ______________________________")
    para(doc, "Date: 25 May 2026")
    doc.add_page_break()

    heading(doc, "Abstract", 1)
    para(
        doc,
        "Small and medium-sized enterprises in Nepal often manage stock, sales, purchase records, customer balances, supplier obligations, and financial reports through disconnected spreadsheets, paper records, or basic bookkeeping tools. This creates duplicate entry, limited visibility, weak audit trails, and difficulty producing reliable accounting information when business activity grows. FinTrac was developed as a web-based accounting and business management system to explore how a focused digital platform can improve financial visibility and operational control for SME users.",
    )
    para(
        doc,
        "The artefact integrates user authentication, email OTP signup, KYC document upload, inventory management, sales quotations, sales orders, sales invoices, sales credit notes, purchase orders, goods receipts, purchase bills, purchase debit notes, payments, settlements, and financial reporting. The system uses a React and TypeScript single-page frontend with Tailwind CSS and shadcn-style components, supported by an Express and Node.js backend connected to a MySQL database. The backend uses route, controller, service, model, repository, and validator layers to separate user interface actions from accounting and inventory logic. JWT authentication, bcrypt password hashing, CORS configuration, Multer file upload, Nodemailer email support, audit logging, and validation middleware are used to support security and maintainability.",
    )
    para(
        doc,
        "A major design feature of FinTrac is the movement from simple CRUD finance records toward document lifecycles and authoritative accounting boundaries. Sales and purchase documents move through draft, submission, approval, posting, and voiding states. Receivables and payables are treated as derived balances rather than manually edited ledgers. Inventory stock is derived from stock movements rather than product quantity fields. The reporting module provides trial balance, profit and loss, balance sheet, AR aging, AP aging, stock summary, stock ledger, customer and vendor statements, and reconciliation reports.",
    )
    para(
        doc,
        "The project was developed iteratively using an Agile approach because the system grew from a simple SME dashboard into a modular accounting workflow application. Testing evidence includes backend unit tests for order-to-cash, procure-to-pay, inventory authority, settlement accounting, returns, reconciliation, approvals, counterparty resolution, and atomic posting rollback. The latest local run passed 61 of 63 backend tests, with two open test expectation mismatches around sales invoice posting status. Overall, the project demonstrates that an affordable, integrated SME finance platform can improve operational traceability, reporting consistency, and decision-making while exposing realistic limitations around compliance depth, deployment hardening, and user validation.",
    )
    doc.add_page_break()

    heading(doc, "Contents", 1)
    add_toc_field(doc)
    doc.add_page_break()
    heading(doc, "Table of Figures", 1)
    para(doc)
    doc.add_page_break()


def add_introduction(doc):
    heading(doc, "1. Introduction", 1)
    para(
        doc,
        "Financial information systems are important artefacts because they translate everyday business transactions into reliable records that owners, accountants, and managers can use for decisions. For many SMEs, this work is still performed across paper files, spreadsheets, messaging records, and bank statements. These methods may be flexible at a small scale, but they become fragile when sales, purchases, stock movement, receivables, payables, and tax information must agree with each other.",
    )
    para(
        doc,
        "FinTrac addresses this problem through a browser-based accounting and operations platform designed around the practical workflow of small businesses. The project focuses on the Nepali SME context, where affordability, ease of use, local currency handling, and simple deployment are important. Instead of attempting to build a large enterprise resource planning product, FinTrac demonstrates a focused system that connects common trading documents with inventory, settlements, and management reports.",
    )
    para(
        doc,
        "The project repository shows a full-stack implementation. The frontend is a React and TypeScript application with protected routes, a sidebar-based application shell, dashboard cards, document workspaces, KYC upload screens, inventory tabs, settlement screens, relationship management, reporting, and settings. The backend is an Express application with MySQL persistence, authentication, KYC file upload, payment logic, accounting services, inventory ledger services, report services, approval workflows, and validation. This report explains the problem domain, academic context, development approach, design decisions, implementation, testing, evaluation, and remaining limitations of that artefact.",
    )

    heading(doc, "1.1 Project Briefing", 2)
    para(
        doc,
        "FinTrac is a web-based accounting and business management system for SMEs. Its main purpose is to centralize financial operations that are frequently fragmented in small businesses: customer records, supplier records, quotations, orders, invoices, bills, stock, payments, receivables, payables, and reports. The system is intended for SME owners, finance staff, administrators, and operational staff who need a clearer picture of business activity without adopting a full enterprise ERP suite.",
    )
    para(
        doc,
        "The application is organized around the way a business actually trades. On the sales side, a user can create a sales quote, convert it into a sales order, and then convert or create a sales invoice. On the procurement side, a user can raise a purchase order, record a goods receipt when stock arrives, and then create a purchase bill. These workflows help preserve commercial traceability, making it easier to understand why a financial document exists and which earlier operational document it came from.",
    )
    para(
        doc,
        "The system also provides authentication and KYC. New users sign up with email verification and submit required KYC documents such as citizenship, PAN/VAT, and company registration documents. Uploaded files are processed through the backend using Multer, stored in an upload directory, and reviewed through administrative screens. This gives the project a compliance-style onboarding layer, which is useful in a financial application where businesses and users should not be treated as anonymous records.",
    )
    para(
        doc,
        "The backend evolved beyond the early CRUD model. It now contains authoritative document tables, canonical counterparties, business relationships, item and warehouse master data, stock movements, payment allocations, journal entries, tax transactions, approval workflow records, and audit logs. The project therefore demonstrates both a user-facing SME application and a backend design concerned with accounting integrity.",
    )

    heading(doc, "1.2 Background", 2)
    para(
        doc,
        "SMEs operate with limited time, limited finance staff, and limited technology budgets. A small business may record stock in one spreadsheet, customer invoices in another, supplier bills in a notebook, and payments through bank statements or wallet messages. When these records are separated, owners struggle to answer basic questions such as which invoices are overdue, how much is owed to suppliers, what stock is available, whether a sale affected inventory, and whether reported profit agrees with underlying documents.",
    )
    para(
        doc,
        "Cloud accounting and web-based business systems can reduce these problems by providing shared data, accessible dashboards, and structured workflows. However, many available products are either too broad, too expensive, or too distant from the realities of local SMEs. FinTrac therefore takes a prototype approach: it builds the core modules that matter most to an SME and connects them using a disciplined accounting model.",
    )
    para(
        doc,
        "The codebase shows that the project moved through a transitional architecture. Earlier legacy tables such as inventory, invoices, purchases, receivables, and payables remain for compatibility, while newer services treat sales invoices, purchase bills, payments, journals, stock movements, and reports as the authoritative model. This makes the project realistic because many business systems evolve through migration rather than perfect greenfield design.",
    )

    heading(doc, "1.3 Aims", 2)
    para(
        doc,
        "The aim of this project is to design, develop, and evaluate a web-based financial management system that helps SMEs manage inventory, billing, receivables, payables, settlements, and financial reporting through an integrated and user-friendly platform.",
    )
    para(
        doc,
        "The aim is intentionally broad. The project is not only concerned with creating screens, but with demonstrating how operational documents and accounting outputs can be connected so that business users gain better visibility and more trustworthy records.",
    )

    heading(doc, "1.4 Objectives", 2)
    add_bullets(
        doc,
        [
            "To investigate financial management challenges faced by SMEs and identify gaps in disconnected spreadsheet-based or manual approaches.",
            "To design a modular system architecture for authentication, KYC verification, inventory, sales, procurement, settlements, relationships, accounting, and reporting.",
            "To implement a responsive web application using React, TypeScript, Vite, Tailwind CSS, and reusable UI components.",
            "To implement an Express and MySQL backend with route, controller, service, repository, model, validation, and middleware layers.",
            "To support sales quotes, sales orders, sales invoices, sales credit notes, purchase orders, goods receipts, purchase bills, and purchase debit notes.",
            "To support stock balances through item, warehouse, and stock movement records rather than only direct product quantity editing.",
            "To support receivables, payables, payments, allocations, customer balances, vendor balances, and vendor payment initiation through Khalti.",
            "To generate accounting outputs including trial balance, profit and loss, balance sheet, aging reports, statements, stock reports, and reconciliation summaries.",
            "To evaluate the artefact through automated backend tests, manual workflow review, and critical reflection on scope, correctness, usability, and limitations.",
        ],
    )

    heading(doc, "1.5 Artefact", 2)
    heading(doc, "1.5.1 Introduction", 3)
    para(
        doc,
        "The artefact is a full-stack web application named FinTrac. It is intended to run as a single-page React frontend communicating with an Express REST API. The backend stores records in MySQL and exposes endpoints under /api and /api/accounting. The application is protected by JWT authentication and uses local browser storage to maintain authenticated sessions on the client.",
    )
    para(
        doc,
        "The artefact is modular. Sales, procurement, inventory, settlements, reports, settings, KYC, and administration are treated as separate but connected areas. This makes the system easier to understand and easier to extend because each major business capability can be mapped to routes, services, screens, tests, and tables.",
    )

    heading(doc, "1.5.2 Features of System", 3)
    add_bullets(
        doc,
        [
            "User registration, login, email OTP verification, logout, and protected application routes.",
            "KYC document upload for citizenship, PAN/VAT, company registration, and optional supporting documents.",
            "Administrator login and KYC review actions for approval and rejection.",
            "Business relationship management for buyer and seller roles, with legacy client and vendor compatibility records.",
            "Inventory item master, warehouse setup, stock balances, stock adjustments, stock transfers, and item-vendor links.",
            "Sales quote, sales order, sales invoice, and sales credit note workflows with status-controlled actions.",
            "Purchase order, goods receipt, purchase bill, and purchase debit note workflows with source document traceability.",
            "Receivable and payable aging, customer and vendor balances, settlement recording, and payment allocations.",
            "Khalti vendor payment redirect and verification flow for payable settlement.",
            "Accounting reports including trial balance, profit and loss, balance sheet, AR/AP aging, customer/vendor statements, stock summary, stock ledger, and reconciliation reports.",
            "Dashboard widgets that summarize sales, stock value, receivables, payables, workflow counts, and reconciliation status.",
        ],
    )

    heading(doc, "1.6 Academic Question", 2)
    para(
        doc,
        "The academic question addressed by this project is: How can a web-based integrated financial management system improve the efficiency, visibility, and accuracy of inventory, billing, receivables, payables, settlements, and financial reporting processes for SMEs while remaining cost-effective and user-friendly?",
    )
    para(
        doc,
        "This question is both practical and academic. Practically, it asks whether the system can reduce the operational friction caused by disconnected records. Academically, it explores the relationship between system integration, accounting traceability, usability, and SME digital adoption. The report answers the question through literature review, system design, implementation evidence, testing, and critical evaluation.",
    )

    heading(doc, "1.7 Problem Statement", 2)
    para(
        doc,
        "The main problem is that many SMEs lack an integrated, affordable, and understandable way to manage business transactions from operational documents through to accounting reports. Manual processes and disconnected tools make it difficult to maintain consistent records. Stock may not agree with invoices, payments may not be properly allocated, receivables and payables may be edited as standalone lists, and financial reports may be delayed or inaccurate.",
    )
    para(
        doc,
        "A second problem is trust. Financial applications require authentication, business identity, auditability, and clear workflow restrictions. If every record can be edited freely after posting, or if balances are manually changed without document evidence, the system becomes unreliable. FinTrac therefore treats status control, posting, journal linkage, audit logs, and derived balances as important design concerns.",
    )

    heading(doc, "1.8 Project as a Solution", 2)
    para(
        doc,
        "FinTrac proposes a centralized solution where the same application manages trading documents, inventory effects, settlements, and reporting. Sales invoices and purchase bills become more than simple saved forms because they are linked to accounting and stock behavior. Payments are applied against outstanding documents rather than directly editing balances. Reports are generated from posted documents, journals, allocations, and stock movements.",
    )
    para(
        doc,
        "This solution does not attempt to replace a professional accountant or claim full statutory compliance. Instead, it provides a working proof of concept showing that an SME-focused platform can improve visibility and discipline while remaining understandable to non-enterprise users.",
    )

    heading(doc, "1.9 Scope", 2)
    add_bullets(
        doc,
        [
            "Browser-based platform for SME financial operations.",
            "Authentication, email verification, KYC upload, and admin KYC review.",
            "Customer, vendor, counterparty, and business relationship management.",
            "Inventory item master, warehouses, item-vendor links, stock movements, adjustments, and transfers.",
            "Sales quote to sales order to sales invoice workflow.",
            "Purchase order to goods receipt to purchase bill workflow.",
            "Sales credit notes and purchase debit notes for post-document adjustments.",
            "Receivable and payable tracking through derived balances and aging reports.",
            "Incoming and outgoing payments with allocation to invoices and bills.",
            "Core accounting reports, stock reports, statements, and reconciliation views.",
        ],
    )

    heading(doc, "1.10 Limitation", 2)
    add_bullets(
        doc,
        [
            "The system is a web application and does not include a native mobile application.",
            "The project is a prototype and may not satisfy every statutory accounting, audit, tax, or regulatory requirement for all businesses.",
            "The backend is in a transitional state where modern authoritative modules coexist with legacy compatibility tables.",
            "The latest automated test run passed 61 of 63 tests, so there are still open test expectation issues to resolve.",
            "The evaluation relies mainly on repository evidence, automated tests, and manual scenario review rather than large-scale live SME deployment.",
            "The system depends on accurate user data entry, correct document status use, and stable server/database configuration.",
            "Role-based access control is present only in limited form and would need expansion before production use.",
            "Screenshots, diagrams, supervisor log scans, and final project management evidence still need to be inserted before final submission.",
        ],
    )

    heading(doc, "1.11 Report Structure", 2)
    para(
        doc,
        "Section 1 introduces the project, problem domain, aim, objectives, artefact, academic question, scope, and limitations. Section 2 presents the literature review and positions FinTrac against related research and existing systems. Section 3 explains the project methodology and why an Agile, iterative approach was selected. Section 4 justifies the technologies and tools used. Section 5 presents artefact design through subsystem-based SRS, implementation summaries, and testing evidence. Section 6 concludes the report by returning to the aim, objectives, and academic question. Section 7 critically evaluates the project, process, system, sources, and personal learning. Section 8 records project management evidence. Section 9 lists references, and Section 10 provides appendices for user guidance, setup, testing, and supporting material.",
    )


def add_literature_review(doc):
    heading(doc, "2. Literature Review", 1)
    para(
        doc,
        "The literature review investigates research and industry discussion relevant to cloud accounting adoption, inventory and accounting integration, receivables management, security, usability, onboarding, and comparable accounting systems. The purpose is not to prove the academic question directly, but to build the foundation for answering it through the artefact.",
    )

    heading(doc, "2.1 Cloud Accounting Adoption in SMEs", 2)
    para(
        doc,
        "Research on SME technology adoption commonly identifies perceived usefulness, cost, ease of access, trust, and organizational readiness as major adoption factors. Alshamaila, Papagiannidis and Li (2013) argue that SMEs are attracted to cloud services when they perceive practical value and reduced infrastructure burden. OECD (2022) similarly connects digital transformation with productivity and transparency, while also recognizing that smaller firms often struggle with skills, finance, and change management.",
    )
    para(
        doc,
        "For FinTrac, this means the system should not be judged only by the number of modules it contains. It must also reduce adoption friction. A browser-based application, familiar dashboard layout, local currency formatting, and clear document workflows are therefore important design decisions. A system that is technically powerful but confusing would not answer the SME problem.",
    )

    heading(doc, "2.2 Inventory and Accounting Integration", 2)
    para(
        doc,
        "Inventory affects sales, cost of goods sold, purchase planning, tax, and profitability. Romney and Steinbart (2017) emphasize that accounting information systems should connect transaction processing with reporting. Liang and Wu (2019) also highlight the value of integrating inventory and accounting records because stock movements can influence financial accuracy and operational decisions.",
    )
    para(
        doc,
        "This literature influenced FinTrac directly. The project does not treat inventory simply as a product table with a quantity field. The newer design uses items, warehouses, and stock movements as the authoritative stock source. Goods receipts, sales issues, credit note returns, purchase debit note returns, adjustments, and transfers are the events that should shape stock. This decision supports the academic question because integrated stock and accounting records are more reliable than disconnected spreadsheets.",
    )

    heading(doc, "2.3 Receivables and Cash-Flow Management", 2)
    para(
        doc,
        "Cash-flow pressure is a recurring SME problem. Late payment, weak monitoring of due dates, and poor visibility of outstanding customer balances can prevent an otherwise profitable business from meeting day-to-day obligations. Atradius (2023) and Rawashdeh (2023) both support the view that cloud accounting and receivable visibility can improve financial monitoring.",
    )
    para(
        doc,
        "FinTrac therefore includes receivable aging, payable aging, customer balances, vendor balances, and settlement screens. A key design decision is that receivables and payables are derived from posted documents and allocations rather than manually entered as separate ledgers. This reduces the chance that reported outstanding amounts will drift away from invoices, bills, and payments.",
    )

    heading(doc, "2.4 Security, Privacy and Regulatory Compliance", 2)
    para(
        doc,
        "Security and trust are major adoption barriers for financial systems. Nagahawatta (2021) and Chen and Zhu (2020) discuss how perceived security risk can discourage SMEs from moving to cloud platforms. Bhimani et al. (2018) also note that digital accounting systems must treat cybersecurity and data governance as part of accounting practice, not as an external afterthought.",
    )
    para(
        doc,
        "FinTrac responds to this through JWT-based authentication, bcrypt password hashing, OTP-based signup, KYC uploads, CORS origin configuration, file type and size restrictions, audit logging, and protected routes. These mechanisms are not a complete production security program, but they show that trust and access control were considered during development.",
    )

    heading(doc, "2.5 Usability and Onboarding for SMEs", 2)
    para(
        doc,
        "Usability is a central issue in SME software adoption. Square (2022) and other industry discussions indicate that businesses often abandon tools when migration and daily usage are difficult. Many SMEs already hold data in spreadsheet form, so onboarding must acknowledge existing habits rather than assume a clean digital starting point.",
    )
    para(
        doc,
        "The current FinTrac repo includes a bulk upload dialog component for inventory and a UI design that uses familiar tables, tabs, forms, status badges, and dashboard cards. These choices are practical because SME users often need to scan lists, compare document statuses, and perform repeated actions efficiently. A polished visual interface alone would not solve the problem; the interface must make common accounting tasks less confusing.",
    )

    heading(doc, "2.6 Similar Systems", 2)
    para(
        doc,
        "The market already contains mature accounting and business management products such as Xero, QuickBooks, Zoho Books, TallyPrime, Wave, and other regional tools. These systems demonstrate that cloud accounting, invoicing, reporting, and integrations are valuable. However, they can be too broad, costly, or complex for a student-scale prototype and for some local SME contexts. FinTrac is not positioned as a direct replacement for those products; it is an academic artefact that explores core workflow integration in a smaller and more controllable system.",
    )
    para(
        doc,
        "A comparison with existing systems is useful because it prevents the project from being evaluated in isolation. Xero and QuickBooks show the value of cloud-based ledgers, invoice tracking, bank-oriented workflows, and reporting dashboards. Zoho Books demonstrates how a wider business suite can connect sales, purchases, inventory, and customer communication. TallyPrime is known in South Asian business contexts because it supports accounting habits familiar to many small firms. These systems are stronger than FinTrac in maturity, compliance coverage, deployment support, documentation, integrations, and long-term reliability. However, their strength also shows why the FinTrac problem is valid: SMEs can be overwhelmed by feature breadth, subscription decisions, setup complexity, or tools that do not directly match their immediate workflow.",
    )
    para(
        doc,
        "FinTrac therefore focuses on a smaller but academically useful gap. It asks whether the core path from business document to accounting report can be demonstrated through a clear web architecture. Instead of trying to reproduce every feature of commercial accounting packages, it concentrates on the relationship between order-to-cash, procure-to-pay, stock movement, payment allocation, and reporting. This narrower scope is important for an FYP artefact because it allows the system to be inspected at code level. The evaluator can see how user actions pass from React screens to Express routes, from controllers to services, from services to MySQL tables, and finally into reports or tests. This transparency is harder to achieve when only comparing packaged commercial systems.",
    )
    add_table(
        doc,
        ["System type", "Typical strengths", "Typical gaps for this project context", "FinTrac response"],
        [
            [
                "Cloud accounting suites",
                "Invoicing, bank feeds, reporting, collaboration, and integrations.",
                "May be costly, broad, or less tailored to the specific FYP scope and local prototype needs.",
                "Focuses on essential SME workflows with a transparent student-built backend.",
            ],
            [
                "Inventory-first systems",
                "Strong stock control, purchasing, item tracking, and warehouse operations.",
                "Accounting and reporting may require external integration or additional configuration.",
                "Connects stock movements to sales, procurement, and financial reports.",
            ],
            [
                "Spreadsheet/manual processes",
                "Flexible, familiar, low immediate cost, and easy to start.",
                "Weak audit trail, duplicate data entry, poor reporting consistency, and higher error risk.",
                "Uses structured documents, statuses, derived balances, and reports.",
            ],
            [
                "Enterprise ERP systems",
                "Broad process coverage, roles, controls, and strong scalability.",
                "Too complex and expensive for many small businesses and for FYP-scale delivery.",
                "Implements a focused subset of ERP-style discipline for SMEs.",
            ],
        ],
        widths=[1800, 2500, 2700, 2360],
    )

    heading(doc, "2.7 Research Gap", 2)
    para(
        doc,
        "The literature shows that SMEs benefit from digital accounting, integrated inventory, and better cash-flow visibility. However, a gap remains in showing how a small, understandable web system can connect operational documents, stock movements, settlements, and accounting reports without the scale and complexity of a full ERP. FinTrac addresses this gap by implementing an integrated prototype with modern web technologies and explicit accounting boundaries.",
    )
    para(
        doc,
        "Another gap is the relationship between usability and accounting discipline. Many simple business applications make data entry easy by allowing direct editing of invoices, receivables, payables, stock, and reports. That approach may feel convenient at first, but it weakens reliability because the same business event can be changed in multiple places. More formal accounting systems solve this with posting, reversals, locked periods, audit logs, and derived reports, but these controls can feel intimidating to non-specialist SME users. FinTrac sits between these two extremes. It keeps a familiar interface of forms, tables, tabs, and dashboard cards, but behind the interface it introduces document lifecycles, controlled posting, derived balances, and reconciliation thinking. This is a useful academic position because the project is not only about digitising records; it is about finding a practical balance between usability and financial integrity.",
    )
    para(
        doc,
        "The final gap concerns local proof of concept. Global literature can explain why cloud accounting matters, but the actual design choices for a Nepalese-style SME prototype must consider local currency, small-team workflows, KYC expectations, informal supplier and customer relationships, and the likelihood that businesses already use spreadsheets. FinTrac cannot fully validate those local assumptions without wider user research, but the artefact provides a working base for such evaluation. Future work could involve SME interviews, usability tests, accountant review sessions, and comparison against manual spreadsheet workflows.",
    )

    heading(doc, "2.8 Chapter Conclusion", 2)
    para(
        doc,
        "The literature supports the need for FinTrac. Cloud systems can improve accessibility, integrated inventory can improve accounting accuracy, receivable visibility can improve cash-flow management, and security affects trust. These findings shaped the artefact by encouraging a modular, browser-based system with authentication, KYC, document workflows, inventory-ledger logic, settlement allocation, and report generation.",
    )


def add_methodology(doc):
    heading(doc, "3. Project Methodology", 1)
    para(
        doc,
        "An Agile and iterative methodology was selected because the project required progressive discovery. The system began as an SME finance dashboard and expanded into a more complete accounting and operations platform. A strict Waterfall approach would have been difficult because later implementation revealed new requirements around stock authority, payment allocation, counterparty resolution, approval workflows, and reconciliation reports.",
    )

    heading(doc, "3.1 Methodology Selection and Justification", 2)
    para(
        doc,
        "Agile suited this project because each module could be developed, tested, reviewed, and improved independently. Authentication and KYC could be implemented before core finance modules. Inventory could then evolve from a compatibility product list into item, warehouse, and stock movement records. Sales and procurement documents could then be layered on top, followed by settlements and reports.",
    )
    para(
        doc,
        "The main reason for selecting Agile was not simply that it is popular. It matched the uncertainty of the project. Accounting systems have many hidden rules, and the best design often becomes clearer when concrete documents, tables, and reports are implemented. Iteration allowed the project to respond to those discoveries.",
    )

    heading(doc, "3.2 Why Agile Was Preferred Over Waterfall", 2)
    para(
        doc,
        "Waterfall would require most requirements and designs to be fixed before implementation. That would be risky for FinTrac because the final system includes several technical decisions that emerged during development: blocking legacy finance writes, using derived receivables and payables, adding approval workflow support, resolving counterparties through canonical services, and treating stock movements as the authority. These choices were easier to make after working software exposed weaknesses in simpler models.",
    )
    para(
        doc,
        "Agile also supported frequent testing. Backend unit tests were added around accounting invariants such as atomic posting, rollback, inventory authority, payment allocation, and reconciliation. This helped reduce the risk of changing one module while breaking another.",
    )

    heading(doc, "3.3 Iterative Delivery Strategy", 2)
    add_table(
        doc,
        ["Iteration", "Main focus", "Output", "Reason"],
        [
            ["1", "Project setup and UI shell", "React/Vite frontend, routing, sidebar, dashboard structure", "Create visible application foundation."],
            ["2", "Authentication and KYC", "Signup, login, OTP, KYC upload, admin review", "Establish identity and compliance-style onboarding."],
            ["3", "Basic finance modules", "Inventory, invoices, clients, vendors, settings", "Deliver early working SME operations."],
            ["4", "Accounting refactor", "Modern document tables, journals, taxes, stock movements", "Improve correctness beyond CRUD records."],
            ["5", "Workflow expansion", "Quotes, orders, purchase orders, goods receipts, returns", "Model real order-to-cash and procure-to-pay flows."],
            ["6", "Settlements and reports", "Payment allocation, aging, statements, trial balance, P&L, balance sheet", "Close the loop from documents to decisions."],
            ["7", "Testing and hardening", "Unit tests, validation, audit logging, legacy write guards", "Improve reliability and record project evidence."],
        ],
        widths=[900, 2200, 3300, 2960],
    )

    heading(doc, "3.4 Risk Reduction Through Incremental Development", 2)
    para(
        doc,
        "Incremental development reduced risk in several ways. First, each document type could be tested before being connected to related modules. Second, stock logic could be separated from legacy product quantity fields. Third, payment allocation could be introduced without allowing manual edits to receivable and payable balances. Fourth, reports could be improved as the underlying accounting tables became more reliable.",
    )
    para(
        doc,
        "The process also exposed limitations. The backend is still transitional and contains compatibility layers. Some tests currently fail because expected status behavior no longer matches actual service behavior. These issues are valuable findings because they show where the system requires final cleanup before a stronger production claim can be made.",
    )

    heading(doc, "3.5 Testing Methodology", 2)
    para(
        doc,
        "Testing was treated as a project activity rather than only a final checklist. The backend contains service-level tests using the Node test runner. These tests are especially useful because many important behaviours in FinTrac are not purely visual. For example, a user may only see that an invoice has moved to posted status, but the backend must also make sure that journal lines, inventory movements, allocations, and reports remain consistent. Testing therefore focused on business rules and accounting invariants rather than only button clicks.",
    )
    para(
        doc,
        "The automated tests use fake pools and service stubs in several places so that behaviour can be checked without requiring a full live database for every scenario. This style made it possible to test complex cases such as rollback when inventory posting fails, supplier advances, customer overpayments, reconciliation variance, canonical counterparty grouping, and document conversion chains. These tests support the academic question because they demonstrate that the system is attempting to improve accuracy, not simply provide a nicer user interface.",
    )
    para(
        doc,
        "Manual testing was also necessary because the frontend workflow depends on user interaction. Manual scenarios included registering or logging in, submitting KYC documents, creating items and warehouses, creating sales and purchase documents, moving documents through status changes, recording settlements, and viewing reports. Manual testing is weaker than automated end-to-end browser tests because it is less repeatable, but it was appropriate within the project time available and helped identify whether the screens made practical sense.",
    )

    heading(doc, "3.6 Milestones", 2)
    add_table(
        doc,
        ["Milestone", "Deliverable", "Evidence in repository"],
        [
            ["Proposal and problem definition", "SME accounting system scope", "FINAL_REPORT_MASTER_PLAN.md and poster materials"],
            ["Literature review", "Thematic review of cloud accounting and SME needs", "docs/Literature_Review.html"],
            ["Frontend application shell", "Protected routes and main navigation", "src/App.tsx, src/components/Layout/Sidebar.tsx"],
            ["Backend and database", "Express API and MySQL schema", "finflow-backend/index.js, mysql-import-schema.sql"],
            ["Accounting modules", "Documents, journals, taxes, payments, reports", "finflow-backend/services and routes"],
            ["Testing", "Backend unit tests", "finflow-backend/tests"],
            ["Poster and final report", "FYP poster and report draft", "docs/FinTrac_FYP_Poster.html and this report"],
        ],
        widths=[2300, 3200, 3860],
    )


def add_tools(doc):
    heading(doc, "4. Different Technology and Tools used for the project", 1)
    para(
        doc,
        "The project uses technologies that support a responsive frontend, structured backend, relational data storage, secure authentication, file upload, reporting, and maintainable development. The following discussion focuses on why the tools were chosen for this project rather than only defining them.",
    )

    tool_rows = [
        [
            "React",
            "Frontend UI library",
            "React was appropriate because FinTrac uses repeated interface patterns such as document workspaces, tables, forms, tabs, dashboard cards, and status badges. Component reuse helped keep the UI consistent across sales, procurement, settlements, inventory, and reports.",
        ],
        [
            "TypeScript",
            "Frontend language layer",
            "TypeScript improved maintainability by making props, API responses, form states, and reusable document editor structures easier to reason about.",
        ],
        [
            "Vite",
            "Frontend build tool",
            "Vite supported fast local development and a simple build setup, which suited iterative FYP development.",
        ],
        [
            "Tailwind CSS and shadcn-style UI",
            "Interface styling and components",
            "These tools made it practical to create a clean, consistent, dashboard-oriented interface without designing every control from scratch.",
        ],
        [
            "React Query",
            "Client data fetching",
            "React Query helped manage server state, loading behavior, caching, refresh intervals, and refetching for dashboard and report views.",
        ],
        [
            "Recharts",
            "Dashboard/report visualization",
            "Recharts fitted the React component model and supported chart-oriented financial summaries.",
        ],
        [
            "Express and Node.js",
            "Backend API",
            "Express provided a lightweight REST API foundation and allowed the backend to be organized around routes, controllers, services, models, and middleware.",
        ],
        [
            "MySQL",
            "Database",
            "A relational database suited accounting records because invoices, bills, journals, payments, allocations, counterparties, and stock movements require clear relationships and queryable integrity.",
        ],
        [
            "JWT and bcryptjs",
            "Authentication and password security",
            "JWT supported protected API requests, while bcryptjs prevented plain-text password storage.",
        ],
        [
            "Multer",
            "File upload",
            "Multer was used for KYC documents because the project needed PDF and image upload handling with file type and size restrictions.",
        ],
        [
            "Nodemailer",
            "Email delivery",
            "Nodemailer supported signup OTP email delivery, making onboarding more realistic than a direct account creation flow.",
        ],
        [
            "Node test runner",
            "Backend tests",
            "The built-in test runner allowed focused service-level tests without adding a heavy testing framework.",
        ],
        [
            "Git, npm, ESLint",
            "Development workflow",
            "These tools supported dependency management, code quality checks, and versioned project work.",
        ],
    ]
    add_table(doc, ["Tool", "Used for", "Justification"], tool_rows, widths=[1700, 2100, 5560])

    heading(doc, "4.1 Development Environment", 2)
    para(
        doc,
        "The frontend is started through npm scripts such as npm run dev and built through npm run build. The backend lives in finflow-backend and uses its own package file with npm start and npm test scripts. MySQL schema files and migration files in the repository document how the database evolved from basic tables to richer accounting, inventory, settlement, and approval structures.",
    )

    heading(doc, "4.2 Package and Dependency Management", 2)
    para(
        doc,
        "npm is the main package manager visible in the repository through package.json and package-lock.json files. The repository also contains bun lock files, suggesting some dependency operations may have been performed with Bun. For final documentation, npm remains the clearest reproducible path because it is directly represented in the scripts used by both frontend and backend package files.",
    )


def srs_table(doc, rows):
    add_table(doc, ["ID", "Requirement", "Type", "Priority"], rows, widths=[850, 6100, 1300, 1110])


def test_table(doc, rows):
    add_table(doc, ["Test ID", "Scenario", "Expected result", "Current result"], rows, widths=[950, 3000, 2800, 2610])


def diagram_headings(doc, names):
    for name in names:
        add_empty_figure_slot(doc, name)


def add_artefact_design(doc):
    heading(doc, "5. Artefact Designs", 1)
    para(
        doc,
        "This section explains the design of FinTrac as a set of subsystems. The structure follows the guideline expectation that artefact design should include SRS, modelling diagrams, and testing. Diagram and figure areas are left empty at this stage as requested, while the written design, requirements, implementation evidence, and testing tables are included.",
    )

    heading(doc, "5.1 System Overview", 2)
    para(
        doc,
        "FinTrac can be understood as three connected layers. The frontend layer provides the user experience through React pages, reusable document editor components, hooks, and API clients. The backend layer exposes authenticated REST endpoints and delegates business behavior to services. The database layer stores profiles, KYC status, documents, counterparties, relationships, stock movements, journals, payments, allocations, tax records, audit logs, and settings.",
    )
    para(
        doc,
        "The important design principle is that user actions should not directly mutate financial truth in an uncontrolled way. Instead, documents move through lifecycle states and posted outputs are derived through controlled services. For example, receivables are derived from posted sales invoices and incoming allocations. Payables are derived from purchase bills and outgoing allocations. Stock balances come from movements rather than from a manually edited product quantity.",
    )

    add_empty_figure_slot(doc, "System Architecture Diagram")
    add_empty_figure_slot(doc, "Entity Relationship Diagram")
    add_empty_figure_slot(doc, "Functional Decomposition Diagram")

    heading(doc, "5.2 Functional Decomposition Explanation", 2)
    para(
        doc,
        "The system decomposes into user and authentication management, KYC verification, business relationship management, inventory management, sales management, procurement management, settlement management, accounting and financial reporting, settings, administration, audit support, and compatibility layers. This decomposition helped development because each subsystem could be built and tested with a clear purpose.",
    )
    para(
        doc,
        "A second reason for functional decomposition was to control complexity. Accounting systems become risky when one module secretly changes the data owned by another module. For example, a payment screen should not directly rewrite invoice totals, and an inventory screen should not manually edit accounting reports. FinTrac tries to reduce this risk by assigning responsibility to specific services. SalesInvoiceService manages invoice behaviour, PurchaseBillService manages bill behaviour, InventoryLedgerService manages stock movements, SettlementService manages payments and allocations, and AccountingReportsService prepares reports from the available subledgers. This is not a perfect final architecture, but it creates clearer boundaries than a single large route file handling all logic.",
    )
    para(
        doc,
        "The subsystem design also reflects a migration story. Some older screens and tables remain because the project developed over time, but newer modules identify authoritative sources. The documentation files in the repo explicitly warn against adding new business logic to legacy finance tables. This is important because it shows design learning: the project moved from simple persistence toward more controlled accounting behaviour. The report therefore evaluates the artefact as an evolving system, not as a perfectly finished commercial product.",
    )

    heading(doc, "5.3 Sub System 1: Authentication, User Profile and KYC Verification", 2)
    para(
        doc,
        "The authentication and KYC subsystem controls access to the application and creates a trust boundary for business users. It includes signup, email OTP verification, login, protected routes, KYC upload, KYC status display, and administrative review.",
    )
    heading(doc, "5.3.1 SRS", 3)
    srs_table(
        doc,
        [
            ["AUTH-F1", "The system shall allow a user to sign up with name, email, password, and business name.", "Functional", "High"],
            ["AUTH-F2", "The system shall send and verify an OTP before completing signup.", "Functional", "High"],
            ["AUTH-F3", "The system shall hash passwords before storing them.", "Non-functional", "High"],
            ["AUTH-F4", "The system shall issue a JWT token after successful login or signup verification.", "Functional", "High"],
            ["KYC-F1", "The system shall require citizenship, PAN/VAT, and company registration documents during onboarding.", "Functional", "High"],
            ["KYC-F2", "The system shall accept only JPEG, PNG, and PDF KYC files within the configured size limit.", "Constraint", "High"],
            ["KYC-F3", "The admin shall be able to approve or reject submitted KYC documents.", "Functional", "High"],
            ["KYC-N1", "Protected application routes shall not be available to unauthenticated users.", "Non-functional", "High"],
        ],
    )
    diagram_headings(doc, ["Activity Diagram", "Use Case Diagram", "Wireframe", "Sequence Diagram"])
    heading(doc, "5.3.2 Implementation Summary", 3)
    para(
        doc,
        "The frontend authentication context reads and writes auth_token and auth_user values in local storage. The AuthPages file implements login and signup screens, and the signup process validates password confirmation, required KYC files, business name, and OTP state. The backend implements /api/auth/signup, /api/auth/verify-signup-otp, /api/auth/login, /api/kyc/upload, /api/kyc/status, /api/kyc/documents, and admin KYC endpoints. Multer enforces file type and size constraints, while bcryptjs and JWT are used for password and session handling.",
    )
    para(
        doc,
        "The KYC implementation is important because it gives the financial application a stronger onboarding narrative. A normal demo application might allow any user to create an account and immediately use all features. FinTrac instead asks the user to provide business identity evidence. The administrator can then review documents and approve or reject them. This does not make the system legally complete, but it reflects the real expectation that accounting and payment-related platforms should know which business is using the service. It also creates a useful distinction between normal SME users and administrative reviewers.",
    )
    heading(doc, "5.3.3 Testing", 3)
    test_table(
        doc,
        [
            ["AUTH-T1", "Login with correct email and password.", "JWT token and user profile returned.", "Manual/API scenario supported by backend routes."],
            ["AUTH-T2", "Login with incorrect password.", "Request rejected with an error message.", "Manual/API scenario supported by backend route handling."],
            ["AUTH-T3", "Submit signup without required KYC documents.", "Frontend prevents submission.", "Implemented in AuthPages validation."],
            ["KYC-T1", "Upload allowed PDF/image KYC file.", "File stored and document row created.", "Implemented through /api/kyc/upload and Multer."],
            ["KYC-T2", "Upload unsupported file extension.", "Upload rejected.", "Implemented by Multer fileFilter."],
            ["KYC-T3", "Admin rejects KYC with reason.", "User status stores rejection reason.", "Implemented through admin reject endpoints."],
        ],
    )

    heading(doc, "5.4 Sub System 2: Business Relationships and Master Data", 2)
    para(
        doc,
        "This subsystem manages counterparties and trading relationships. It supports connected buyer/seller relationships while preserving legacy client and vendor compatibility records for older flows.",
    )
    heading(doc, "5.4.1 SRS", 3)
    srs_table(
        doc,
        [
            ["REL-F1", "The system shall allow a user to invite another registered account as buyer or seller.", "Functional", "High"],
            ["REL-F2", "The system shall allow the invited party to accept a relationship invitation.", "Functional", "High"],
            ["REL-F3", "The system shall distinguish active relationships from pending invites.", "Functional", "Medium"],
            ["REL-F4", "The system shall support legacy manual clients and vendors where the other party is not registered.", "Functional", "Medium"],
            ["REL-N1", "Accounting documents shall prefer canonical counterparty identifiers over display names.", "Non-functional", "High"],
            ["REL-C1", "Historical document snapshots shall preserve display values even if master data changes later.", "Constraint", "High"],
        ],
    )
    diagram_headings(doc, ["Activity Diagram", "Use Case Diagram", "Wireframe", "Sequence Diagram"])
    heading(doc, "5.4.2 Implementation Summary", 3)
    para(
        doc,
        "The relationship page allows users to invite registered accounts, view active relationships, accept pending invites, and manage legacy sales clients or purchase vendors. Backend support is provided through businessRelationshipRoutes, BusinessRelationshipController, BusinessRelationshipService, CounterpartyService, and related schema tables. The master-data model documentation explains that counterparties answer who the accounting party is, while business relationships answer whether two businesses have an accepted buyer/seller relationship.",
    )
    heading(doc, "5.4.3 Testing", 3)
    test_table(
        doc,
        [
            ["REL-T1", "Create a buyer/seller invite.", "Relationship row created with invited status.", "Covered by business-relationship-service.test.js."],
            ["REL-T2", "Accept an invite as the invited party.", "Relationship becomes active.", "Covered by business-relationship-service.test.js."],
            ["REL-T3", "Inviter tries to accept own invite.", "Action rejected.", "Covered by business-relationship-service.test.js."],
            ["REL-T4", "Resolve customer/vendor through modern and legacy paths.", "Canonical counterparty returned where possible.", "Covered by counterparty-refactor.test.js."],
        ],
    )

    heading(doc, "5.5 Sub System 3: Inventory Management and Stock Control", 2)
    para(
        doc,
        "The inventory subsystem manages item master data, warehouses, item-vendor links, stock balances, adjustments, transfers, and compatibility inventory. Its core design decision is that stock should be derived from stock movement records.",
    )
    heading(doc, "5.5.1 SRS", 3)
    srs_table(
        doc,
        [
            ["INV-F1", "The system shall allow creation of internal item master records.", "Functional", "High"],
            ["INV-F2", "The system shall allow creation of warehouse records.", "Functional", "High"],
            ["INV-F3", "The system shall calculate stock balances from stock movements.", "Functional", "High"],
            ["INV-F4", "The system shall allow stock adjustments with quantity delta and unit cost.", "Functional", "High"],
            ["INV-F5", "The system shall allow stock transfers between warehouses.", "Functional", "High"],
            ["INV-F6", "The system shall link internal items to vendor records and mark a preferred vendor.", "Functional", "Medium"],
            ["INV-N1", "Creating an item shall not imply stock on hand.", "Non-functional", "High"],
            ["INV-C1", "Legacy inventory records shall be treated as compatibility data, not stock authority.", "Constraint", "High"],
        ],
    )
    diagram_headings(doc, ["Activity Diagram", "Use Case Diagram", "Wireframe", "Sequence Diagram"])
    heading(doc, "5.5.2 Implementation Summary", 3)
    para(
        doc,
        "The InventoryPage contains tabs for Item Master, Warehouses, Stock Balances, Adjustments and Transfers, and Item-Vendor Links. The backend exposes inventory routes for items, warehouses, balances, adjustments, transfers, vendor products, and item-vendor mappings. InventoryLedgerService is the main service for movement-based stock logic, while InventoryService and InventoryRepository preserve compatibility with legacy product-style records.",
    )
    para(
        doc,
        "This subsystem is one of the clearest examples of design improvement in the repository. A beginner inventory module often stores a product name and a stock quantity in one row. That is easy to build but does not preserve the reason why the quantity changed. FinTrac's newer stock ledger approach records events such as purchases, sales issues, returns, adjustments, and transfers. This gives the system a better audit trail and makes stock reporting more credible. It also means stock value can be linked to costing logic and financial reports instead of being a number typed directly by the user.",
    )
    heading(doc, "5.5.3 Testing", 3)
    test_table(
        doc,
        [
            ["INV-T1", "Create item without stock quantity.", "Item exists but stock remains zero.", "Covered by inventory-ledger-authority.test.js."],
            ["INV-T2", "Create stock adjustment.", "Ledger-derived balance changes.", "Covered by inventory-ledger-authority.test.js."],
            ["INV-T3", "Create stock transfer.", "Total stock preserved across warehouses.", "Covered by inventory-ledger-authority.test.js."],
            ["INV-T4", "Link multiple vendors to one item.", "Mappings are stored separately from item master.", "Covered by inventory-item-vendor-links.test.js."],
            ["INV-T5", "Sales posting with stock item.", "COGS and inventory journal lines created.", "Covered by sales-invoice-cogs.test.js."],
        ],
    )

    heading(doc, "5.6 Sub System 4: Sales Documents and Receivables Management", 2)
    para(
        doc,
        "The sales subsystem covers order-to-cash. It includes sales quotes, sales orders, sales invoices, sales credit notes, customer balances, receivable aging, and customer statements.",
    )
    heading(doc, "5.6.1 SRS", 3)
    srs_table(
        doc,
        [
            ["SAL-F1", "The system shall create sales quotes with customer, date, validity, notes, and lines.", "Functional", "High"],
            ["SAL-F2", "The system shall convert accepted quotes into sales orders.", "Functional", "High"],
            ["SAL-F3", "The system shall convert accepted sales orders into sales invoices.", "Functional", "High"],
            ["SAL-F4", "The system shall allow sales invoices to move through draft, submit, approve, post, and void actions.", "Functional", "High"],
            ["SAL-F5", "The system shall support sales credit notes for customer-side reversals.", "Functional", "Medium"],
            ["SAL-F6", "The system shall derive receivables from invoices and allocations.", "Functional", "High"],
            ["SAL-N1", "Posted invoices should be controlled and not treated as ordinary editable drafts.", "Non-functional", "High"],
        ],
    )
    diagram_headings(doc, ["Activity Diagram", "Use Case Diagram", "Wireframe", "Sequence Diagram"])
    heading(doc, "5.6.2 Implementation Summary", 3)
    para(
        doc,
        "The sales pages use a reusable DocumentWorkflowPage and document editor components. SalesQuotesPage supports send, accept, convert, and void actions. SalesOrdersPage supports accept, convert to invoice, and void. SalesInvoicesPage supports submit, approve, reject, resubmit, post, and void. SalesCreditNotesPage supports approval, posting, and voiding. Backend services preserve document links through fields such as sales_quote_id, sales_order_id, sales_quote_line_id, and sales_order_line_id.",
    )
    para(
        doc,
        "The reusable document workflow pattern is significant because it reduces duplication across the sales module. Quotes, orders, invoices, and credit notes have different business meanings, but they share common interface needs: a list view, create form, detail view, status badge, line editor, totals display, and action buttons. By centralizing these behaviours in reusable components, the frontend can remain consistent while still allowing each document type to define its own fields and actions. This supports maintainability and makes the system easier for users to learn.",
    )
    para(
        doc,
        "From an accounting perspective, the sales module shows why lifecycle states matter. A draft invoice is still editable and does not yet represent final accounting truth. An approved invoice is ready to post. A posted invoice affects receivables, revenue, tax, and possibly inventory and cost of goods sold. A credit note reverses or adjusts a previous sale. These distinctions are important because they prevent every saved form from being treated as a final financial event. This approach is more realistic than simply storing invoices and marking them paid manually.",
    )
    heading(doc, "5.6.3 Testing", 3)
    test_table(
        doc,
        [
            ["SAL-T1", "Create quote.", "Quote saved as draft.", "Covered by order-to-cash-flow.test.js."],
            ["SAL-T2", "Convert quote to order.", "Order preserves quote linkage.", "Covered by order-to-cash-flow.test.js."],
            ["SAL-T3", "Convert order to invoice.", "Invoice preserves commercial origin.", "Covered by order-to-cash-flow.test.js."],
            ["SAL-T4", "Submit, approve, and post invoice.", "Approval trail recorded and posting gated.", "Covered by approval-workflow.test.js."],
            ["SAL-T5", "Post sales credit note.", "Balanced reversal lines created.", "Covered by returns-documents.test.js."],
            ["SAL-T6", "Run latest backend tests.", "Sales posting tests should pass.", "Two atomic posting tests currently fail due status expectation mismatch."],
        ],
    )

    heading(doc, "5.7 Sub System 5: Procurement Documents and Payables Management", 2)
    para(
        doc,
        "The procurement subsystem covers procure-to-pay. It includes purchase orders, goods receipts, purchase bills, purchase debit notes, vendor balances, payable aging, and vendor statements.",
    )
    heading(doc, "5.7.1 SRS", 3)
    srs_table(
        doc,
        [
            ["PRO-F1", "The system shall create purchase orders with vendor, date, expected date, notes, and lines.", "Functional", "High"],
            ["PRO-F2", "The system shall post goods receipts against purchase orders and update stock movement records.", "Functional", "High"],
            ["PRO-F3", "The system shall create purchase bills either directly or against goods receipts.", "Functional", "High"],
            ["PRO-F4", "The system shall prevent duplicate stock receipt when a bill is linked to an already posted goods receipt.", "Functional", "High"],
            ["PRO-F5", "The system shall support purchase debit notes for supplier-side reversals.", "Functional", "Medium"],
            ["PRO-F6", "The system shall derive payables from purchase bills and outgoing allocations.", "Functional", "High"],
            ["PRO-N1", "The system shall maintain traceability from purchase order to goods receipt to purchase bill where links exist.", "Non-functional", "High"],
        ],
    )
    diagram_headings(doc, ["Activity Diagram", "Use Case Diagram", "Wireframe", "Sequence Diagram"])
    heading(doc, "5.7.2 Implementation Summary", 3)
    para(
        doc,
        "PurchaseOrdersPage supports draft creation, editing, approval, and voiding. GoodsReceiptsPage supports draft creation, updating, posting, and voiding; posting creates stock movement behavior. PurchaseBillsPage supports direct bills and goods-receipt-linked bills with approval and posting states. PurchaseDebitNotesPage supports debit note adjustment workflows. The backend services include PurchaseOrderService, GoodsReceiptService, PurchaseBillService, and PurchaseDebitNoteService.",
    )
    para(
        doc,
        "The procurement flow is more complex than a simple purchase entry because the physical movement of goods and the financial bill from the supplier may not happen at the same time. FinTrac models this by separating purchase orders, goods receipts, and purchase bills. A purchase order records intent, a goods receipt records received stock, and a purchase bill records financial liability. This distinction is valuable because it allows partial receipt and partial billing scenarios to be represented more honestly. It also exposes future accounting work around GRNI, where received-not-invoiced goods should be tracked until the supplier bill arrives.",
    )
    heading(doc, "5.7.3 Testing", 3)
    test_table(
        doc,
        [
            ["PRO-T1", "Create purchase order.", "Operational quantities stored without stock side effects.", "Covered by procurement-flow.test.js."],
            ["PRO-T2", "Post partial goods receipt.", "Stock and PO quantities remain coherent.", "Covered by procurement-flow.test.js."],
            ["PRO-T3", "Create bill against receipt.", "Stock is not double-received.", "Covered by procurement-flow.test.js."],
            ["PRO-T4", "Post direct inventory bill without receipt.", "Inventory debit behavior occurs.", "Covered by procurement-flow.test.js."],
            ["PRO-T5", "Post service bill.", "Expense accounting used, not inventory/GRNI.", "Covered by procurement-flow.test.js."],
            ["PRO-T6", "Post purchase debit note.", "Balanced payable and purchase reversal created.", "Covered by returns-documents.test.js."],
        ],
    )

    heading(doc, "5.8 Sub System 6: Payments, Settlements and Allocation Engine", 2)
    para(
        doc,
        "The settlement subsystem records money received from customers and money paid to vendors. It also manages allocations, outstanding calculations, aging, advances, and a Khalti vendor payment flow.",
    )
    heading(doc, "5.8.1 SRS", 3)
    srs_table(
        doc,
        [
            ["PAY-F1", "The system shall list outstanding receivables and payables.", "Functional", "High"],
            ["PAY-F2", "The system shall record incoming customer receipts and allocate them to sales invoices.", "Functional", "High"],
            ["PAY-F3", "The system shall record outgoing vendor payments and allocate them to purchase bills.", "Functional", "High"],
            ["PAY-F4", "The system shall route overpayments or prepayments to advance accounts.", "Functional", "Medium"],
            ["PAY-F5", "The system shall block direct writes to derived receivable and payable endpoints.", "Functional", "High"],
            ["PAY-F6", "The system shall initiate and verify Khalti vendor payment sessions where configured.", "Functional", "Medium"],
            ["PAY-N1", "Settlement posting shall occur transactionally so partial posting does not corrupt balances.", "Non-functional", "High"],
        ],
    )
    diagram_headings(doc, ["Activity Diagram", "Use Case Diagram", "Wireframe", "Sequence Diagram"])
    heading(doc, "5.8.2 Implementation Summary", 3)
    para(
        doc,
        "SettlementView displays receivables and payables in separate tabs. It allows a user to record receipts or payments against outstanding documents. Incoming payments can use methods such as cash, bank transfer, cheque, card, wallet, or other. Outgoing vendor payments can use cash or Khalti wallet. The backend uses PaymentService, PaymentModel, SettlementService, PaymentController, payment routes, and KhaltiVendorPaymentService.",
    )
    para(
        doc,
        "The settlement subsystem helps answer the academic question because many SME financial problems are not caused only by missing invoices; they are caused by poor visibility of whether invoices and bills have been settled. In FinTrac, payments are not isolated records. They are allocated to specific sales invoices or purchase bills, which allows outstanding balances to be calculated. If the amount paid is greater than the allocated document amount, the system can treat the difference as an advance rather than forcing the user to distort the invoice or bill balance. This is a more reliable representation of real cash movement.",
    )
    heading(doc, "5.8.3 Testing", 3)
    test_table(
        doc,
        [
            ["PAY-T1", "Fully allocate customer receipt.", "Accounts receivable cleared only for allocated invoice.", "Covered by settlement-advance-accounting.test.js."],
            ["PAY-T2", "Record customer overpayment.", "Unapplied amount posted to customer advances liability.", "Covered by settlement-advance-accounting.test.js."],
            ["PAY-T3", "Fully allocate vendor payment.", "Accounts payable cleared only for allocated bill.", "Covered by settlement-advance-accounting.test.js."],
            ["PAY-T4", "Record supplier advance.", "Unapplied outgoing amount posted to vendor prepayment asset.", "Covered by settlement-advance-accounting.test.js."],
            ["PAY-T5", "Attempt direct receivable/payable write.", "Write blocked because balances are derived.", "Implemented in payment routes and controller."],
        ],
    )

    heading(doc, "5.9 Sub System 7: Accounting Engine and Financial Reporting", 2)
    para(
        doc,
        "The accounting and reporting subsystem converts operational activity into journals, tax records, financial statements, aging reports, stock reports, and reconciliations. It is the core of the academic question because it determines whether the system improves accuracy and visibility rather than only storing forms.",
    )
    heading(doc, "5.9.1 SRS", 3)
    srs_table(
        doc,
        [
            ["ACC-F1", "The system shall post balanced journal entries for relevant financial events.", "Functional", "High"],
            ["ACC-F2", "The system shall validate posting periods and document status before posting.", "Functional", "High"],
            ["ACC-F3", "The system shall record tax transactions for taxable sales and purchases.", "Functional", "Medium"],
            ["ACC-F4", "The system shall generate trial balance, profit and loss, and balance sheet reports.", "Functional", "High"],
            ["ACC-F5", "The system shall generate AR aging, AP aging, customer statements, and vendor statements.", "Functional", "High"],
            ["ACC-F6", "The system shall generate stock summary, stock ledger, and reconciliation reports.", "Functional", "High"],
            ["ACC-N1", "Journal entries should be balanced and posted through controlled services.", "Non-functional", "High"],
            ["ACC-N2", "Reports should be based on authoritative documents, journals, allocations, and stock movements where available.", "Non-functional", "High"],
        ],
    )
    diagram_headings(doc, ["Activity Diagram", "Use Case Diagram", "Wireframe", "Sequence Diagram"])
    heading(doc, "5.9.2 Implementation Summary", 3)
    para(
        doc,
        "Accounting behavior is implemented through services such as AccountingEngine, JournalService, AccountingControlService, TaxService, ChartOfAccountsService, AccountingReportsService, InventoryLedgerService, and document-specific services. ReportsWorkspace provides frontend access to trial balance, profit and loss, balance sheet, AR aging, AP aging, customer statements, vendor statements, stock summary, stock ledger, and reconciliation summaries.",
    )
    para(
        doc,
        "The codebase also contains production-hardening and accounting refactor materials. These show design attention to audit logs, prevention of destructive deletion, integrity indexes, legacy write guardrails, chart of accounts seeding, and migration away from legacy finance tables.",
    )
    para(
        doc,
        "The reporting subsystem is designed around decision usefulness. Trial balance, profit and loss, and balance sheet reports support accounting review. Aging reports support collection and payment planning. Customer and vendor statements support relationship-level communication. Stock summary and stock ledger reports support operational control. Reconciliation reports compare subledger values with control accounts so that differences can be identified. Together, these reports turn the artefact from a transaction-entry system into a visibility tool for SME decision-making.",
    )
    para(
        doc,
        "A limitation is that the report logic still contains transitional heuristics in some places. The repository documentation notes that reporting should continue moving toward posted journals, document subledgers, allocations, and stock movements as the sole sources of truth. This is an honest and useful limitation. It shows that reliable accounting reporting depends not only on the report screen, but also on the quality and consistency of all upstream posting logic.",
    )
    heading(doc, "5.9.3 Testing", 3)
    test_table(
        doc,
        [
            ["ACC-T1", "Generate customer statement with similar display names.", "Canonical IDs prevent merging.", "Covered by accounting-reports-counterparty.test.js."],
            ["ACC-T2", "Run AR reconciliation.", "AR aging compared to control account.", "Covered by reconciliation-reports.test.js."],
            ["ACC-T3", "Run AP reconciliation.", "Variance exposed if AP control and subledger differ.", "Covered by reconciliation-reports.test.js."],
            ["ACC-T4", "Run inventory reconciliation.", "Stock valuation compared with inventory asset account.", "Covered by reconciliation-reports.test.js."],
            ["ACC-T5", "Run tax reconciliation.", "Tax transactions compared to control accounts.", "Covered by reconciliation-reports.test.js."],
            ["ACC-T6", "Run backend test suite.", "All accounting invariants should pass.", "Latest run: 61 passed, 2 failed, 63 total."],
        ],
    )

    heading(doc, "5.10 AI-Specific Requirements", 2)
    para(
        doc,
        "This project does not implement artificial intelligence, machine learning, computer vision, natural language processing, robotics, pathfinding, or agent-based behavior. Therefore the AI-specific sections in the guideline are outside the scope of this report.",
    )


def add_conclusion(doc):
    heading(doc, "6. Conclusion", 1)
    para(
        doc,
        "This project set out to design, develop, and evaluate a web-based financial management system for SMEs. The completed artefact, FinTrac, demonstrates that a single browser-based system can connect inventory, sales, procurement, receivables, payables, settlements, and financial reporting in a way that improves visibility and reduces dependence on disconnected records.",
    )
    para(
        doc,
        "The aim was addressed through a working full-stack implementation. The frontend provides a practical interface for SME users through dashboards, tables, forms, document workflows, tabs, and status indicators. The backend provides authentication, KYC upload, relationship management, inventory services, sales and purchase document services, payment allocation, accounting services, reporting, audit support, validation, and tests. This shows that the project moved beyond a surface-level dashboard and became an integrated financial operations prototype.",
    )
    para(
        doc,
        "The objectives were also addressed. The project investigated SME accounting challenges through literature review and project planning. It designed a modular architecture and implemented it using React, TypeScript, Express, and MySQL. It supports sales invoices, purchase bills, payments, allocation, inventory, reports, and related workflows. It evaluates the system through backend tests and critical review. The remaining limitations are mainly around production hardening, full compliance coverage, role-based access depth, real-world deployment testing, and final visual evidence.",
    )
    para(
        doc,
        "The academic question asked how an integrated web system can improve efficiency, visibility, and accuracy for SME finance processes while remaining cost-effective and user-friendly. FinTrac answers this by showing that document lifecycles, derived balances, stock movements, payment allocations, and accounting reports can be combined in a focused application. It improves efficiency by keeping related processes in one system, visibility through dashboards and reports, and accuracy by deriving balances from controlled records. The project is not complete enough to claim production readiness, but it does demonstrate the educational and practical value of an integrated SME finance platform.",
    )
    para(
        doc,
        "In conclusion, FinTrac provides a strong proof of concept for an affordable SME accounting and operations system. It shows how modern web technologies can be used to create a system that is understandable at the user interface level while still respecting accounting discipline in the backend.",
    )


def add_evaluation(doc):
    heading(doc, "7. Critical Evaluation of Project", 1)
    para(
        doc,
        "The project was successful in delivering a substantial working artefact, but it also revealed several limitations and tradeoffs. This critical evaluation considers the report, findings, process, technology choices, planning, system quality, and self-reflection.",
    )

    heading(doc, "7.1 Evaluation of the Final Report", 2)
    para(
        doc,
        "The report follows the required final project structure by including front matter, introduction, literature review, methodology, tools, artefact design, conclusion, critical evaluation, project management evidence, references, and appendices. It is aligned with the implemented repository rather than only the original proposal. The main remaining weakness is that diagrams, figures, screenshots, scanned log sheets, and final Gantt evidence still need to be inserted.",
    )

    heading(doc, "7.2 Evaluation of Findings and Process", 2)
    para(
        doc,
        "The key finding is that accounting-oriented SME software becomes complex once it moves beyond CRUD screens. Invoices, bills, stock, payments, and reports must agree with each other. The process showed that early simple tables were useful for quick progress, but the project needed a more disciplined backend to handle real financial behavior. This led to accounting refactor notes, authoritative boundaries, service layers, derived balances, and automated tests.",
    )
    para(
        doc,
        "The Agile process was suitable because each iteration exposed new requirements. The project also showed the cost of migration: compatibility code remained necessary while modern modules were introduced. This is realistic, but it increases maintenance complexity.",
    )

    heading(doc, "7.3 Evaluation of Tools and Technology", 2)
    para(
        doc,
        "React and TypeScript were effective for building reusable workflow screens and consistent UI patterns. Express was suitable for a student project because it gave control over routes and service organization without imposing a heavy framework. MySQL was appropriate because accounting data is relational and benefits from structured tables and joins. React Query improved frontend data handling, while Tailwind CSS helped create a clean interface.",
    )
    para(
        doc,
        "The main technical weakness is that the backend carries both legacy and modern models. This was manageable for development, but a production version should reduce compatibility paths and formalize tenancy, roles, and migrations more strongly.",
    )

    heading(doc, "7.4 Evaluation of Project Planning, Management and Quality of Sources Found", 2)
    para(
        doc,
        "Planning was realistic at the high level but the final technical scope became larger than a basic SME accounting dashboard. The project benefited from maintaining planning documents, literature review materials, poster evidence, schema files, migration notes, and tests. The quality of sources was strongest where the literature connected directly to the artefact: cloud accounting adoption, inventory-accounting integration, cash-flow visibility, security, and usability.",
    )
    para(
        doc,
        "The project management evidence still needs final supervisor log scans and an updated final Gantt chart. Those should be inserted before submission because they prove continuity of work and not only the final product.",
    )

    heading(doc, "7.5 Evaluation of System", 2)
    para(
        doc,
        "The system is strongest in its modular backend and practical workflow coverage. It includes sales, procurement, inventory, settlements, reporting, KYC, and relationships in one product. It also shows mature thinking around derived balances and stock authority. The dashboard and reports make the system useful for decision-making, while tests protect several important accounting invariants.",
    )
    para(
        doc,
        "The system is weaker in deployment maturity, comprehensive role-based access, live user evaluation, and final polish. A real production system would need stronger security review, backups, migration tooling, monitoring, accessibility checks, error reporting, and regulatory validation. The current automated test result also shows that some expectations must be updated or behavior corrected before claiming full stability.",
    )
    para(
        doc,
        "The most valuable system decision was moving from editable summary records toward event-based and document-based sources of truth. This improved the intellectual quality of the project because the artefact began to reflect how accounting information should be produced. The decision also made the system harder to build. It required more tables, more services, more tests, and more careful thinking about status changes. This tradeoff was worthwhile because it changed FinTrac from a simple business tracker into a stronger accounting-oriented prototype.",
    )
    para(
        doc,
        "The main system weakness is unfinished consolidation. The presence of compatibility endpoints and legacy tables means future developers must understand which parts of the model are authoritative and which parts exist only to keep older flows working. The project partially solves this by documenting boundaries in markdown files and by labelling deprecated frontend APIs, but a final production version should remove or isolate legacy paths more completely. This would make the system easier to maintain and reduce the possibility that future features accidentally use the wrong source of truth.",
    )

    heading(doc, "7.6 Self Reflection", 2)
    para(
        doc,
        "Through this project I learned that financial software requires more discipline than ordinary form-based applications. It is not enough to save an invoice or bill; the system must consider what happens to receivables, payables, inventory, journals, reports, tax, and audit history. This changed how I thought about backend design and made me appreciate service boundaries, transactions, and testing.",
    )
    para(
        doc,
        "I also learned that user interface design matters in accounting systems. SME users need clear screens, understandable statuses, and workflows that guide them through repeated actions. A technically correct system can still fail if users cannot understand what to do next.",
    )
    para(
        doc,
        "Professionally, the project improved my ability to plan, research, implement, test, and evaluate a large artefact. It also taught me to be honest about limitations. The system is strong as an FYP artefact, but it still has work to do before production use. Recognizing that gap is part of responsible software engineering.",
    )


def add_project_management(doc):
    heading(doc, "8. Evidence of Project Management", 1)
    para(
        doc,
        "This section records the project management evidence that should be included with the final submission. Some evidence such as supervisor log scans and final Gantt visuals must be inserted when available.",
    )

    heading(doc, "8.1 Log Sheet - Signed and Scanned by Supervisor", 2)
    para(doc)
    heading(doc, "8.2 Gantt Chart", 2)
    para(doc)

    heading(doc, "8.3 Milestones and Deliverables", 2)
    add_table(
        doc,
        ["Phase", "Deliverable", "Status"],
        [
            ["Proposal and planning", "Problem domain, aim, objectives, academic question, schedule", "Completed"],
            ["Literature review", "Thematic review and comparison of related work", "Completed draft in repository"],
            ["Artefact design", "Subsystem model, schemas, workflow thinking", "Completed with diagrams pending final insertion"],
            ["Frontend development", "React UI, routes, pages, reusable document components", "Completed"],
            ["Backend development", "Express API, MySQL schema, services, validation, auth, KYC", "Completed"],
            ["Accounting refactor", "Journals, stock movements, settlements, reports, guardrails", "Completed but transitional"],
            ["Testing", "Backend unit tests and manual workflow review", "Mostly complete, 2 failing tests remain"],
            ["Final report", "Structured final report draft", "Created in this document"],
        ],
        widths=[2500, 4900, 1960],
    )

    heading(doc, "8.4 Backlog and Sprint Evidence", 2)
    add_table(
        doc,
        ["Backlog item", "Priority", "Outcome"],
        [
            ["Implement authentication and protected routes", "High", "Done"],
            ["Add KYC uploads and admin review", "High", "Done"],
            ["Create inventory item and warehouse model", "High", "Done"],
            ["Build sales quote, order, invoice, and credit note workflows", "High", "Done"],
            ["Build purchase order, goods receipt, bill, and debit note workflows", "High", "Done"],
            ["Implement settlement allocation and derived aging", "High", "Done"],
            ["Add accounting reports and reconciliation summaries", "High", "Done"],
            ["Insert final diagrams and screenshots", "High", "Pending"],
            ["Resolve failing atomic posting expectations", "Medium", "Pending"],
            ["Strengthen production deployment and access roles", "Medium", "Future work"],
        ],
        widths=[5200, 1400, 2760],
    )

    heading(doc, "8.5 Risk Log", 2)
    add_table(
        doc,
        ["Risk", "Impact", "Mitigation"],
        [
            ["Scope growth from simple finance app to accounting workflow platform", "High", "Use modular subsystems and prioritize core flows."],
            ["Incorrect financial balances from manual edits", "High", "Use derived receivables/payables and controlled posting."],
            ["Inventory and accounting mismatch", "High", "Use stock movements and tests around stock authority."],
            ["Security weakness in onboarding", "High", "Use password hashing, JWT, KYC upload controls, and protected routes."],
            ["Insufficient evidence for final report", "Medium", "Collect screenshots, log sheets, Gantt chart, tests, and appendices."],
            ["Legacy and modern backend overlap", "Medium", "Document authoritative boundaries and avoid new legacy business logic."],
        ],
        widths=[3500, 1400, 4460],
    )


def add_references(doc):
    heading(doc, "9. References and Bibliography", 1)
    refs = [
        "Alshamaila, Y., Papagiannidis, S. and Li, F. (2013) 'Cloud computing adoption by SMEs in the North East of England', Journal of Enterprise Information Management, 26(3), pp. 250-275.",
        "Atradius (2023) SME Receivables and Cash-Flow Risk Report. Amsterdam: Atradius.",
        "Bhimani, A., Willcocks, L. and Venters, W. (2018) Digital data and management accounting. Oxford: Oxford University Press.",
        "Chen, J. and Zhu, Z. (2020) 'Cloud security risk perception and SME adoption intention', International Journal of Information Management, 52.",
        "Cin7 (2022) Inventory and accounting integration for SMEs. Available at: https://www.cin7.com/ (Accessed: 25 May 2026).",
        "Express (2026) Express - Node.js web application framework. Available at: https://expressjs.com/ (Accessed: 25 May 2026).",
        "Khalti (2026) Khalti Payment Gateway Documentation. Available at: https://docs.khalti.com/ (Accessed: 25 May 2026).",
        "Liang, T. and Wu, Y. (2019) 'Inventory-accounting integration and firm performance', Accounting and Finance Research, 8(2), pp. 77-89.",
        "Meta (2026) React Documentation. Available at: https://react.dev/ (Accessed: 25 May 2026).",
        "Mujalli, A. (2024) 'Adoption of cloud-based accounting in SMEs', International Journal of Accounting Information Systems.",
        "MySQL (2026) MySQL Documentation. Available at: https://dev.mysql.com/doc/ (Accessed: 25 May 2026).",
        "Nagahawatta, R. (2021) 'Security concerns in cloud computing for SMEs', Journal of Cloud Computing Research.",
        "OECD (2022) The Digital Transformation of SMEs. Paris: OECD Publishing.",
        "Papa, A., Santoro, G., Tirabeni, L. and Monge, F. (2018) 'Social media as tool for facilitating knowledge creation and innovation in small and medium enterprises', Baltic Journal of Management, 13(3), pp. 329-344.",
        "Rawashdeh, A. (2023) 'Impact of cloud accounting on organisational performance and cash-flow management', Journal of Business and Accounting.",
        "Recharts Group (2026) Recharts: A composable charting library built on React components. Available at: https://recharts.github.io/en-US/ (Accessed: 25 May 2026).",
        "Romney, M. and Steinbart, P. (2017) Accounting Information Systems. 14th edn. Harlow: Pearson.",
        "Square (2022) Spreadsheet migration and small business accounting usability. Available at: https://squareup.com/ (Accessed: 25 May 2026).",
        "Tailwind Labs (2026) Installing Tailwind CSS with Vite. Available at: https://tailwindcss.com/docs/installation/using-vite (Accessed: 25 May 2026).",
        "TanStack (2026) TanStack Query React Documentation. Available at: https://tanstack.com/query/latest/docs/framework/react/overview (Accessed: 25 May 2026).",
        "Vite (2026) Getting Started: Vite Guide. Available at: https://vite.dev/guide/ (Accessed: 25 May 2026).",
    ]
    for ref in refs:
        add_reference(doc, ref)


def add_appendices(doc):
    heading(doc, "10. Appendices", 1)
    heading(doc, "Appendix A: User Manual", 2)
    para(doc, "1. Register using name, email, password, and business name.")
    para(doc, "2. Verify the OTP sent to the registered email address.")
    para(doc, "3. Upload required KYC documents during signup.")
    para(doc, "4. After login, use the dashboard to review sales, stock, receivables, payables, and reconciliation status.")
    para(doc, "5. Use Relationships to invite connected businesses or add legacy clients and vendors.")
    para(doc, "6. Use Inventory to create items, warehouses, adjustments, transfers, and item-vendor links.")
    para(doc, "7. Use Sales to create quotes, orders, invoices, and credit notes.")
    para(doc, "8. Use Procurement to create purchase orders, goods receipts, purchase bills, and debit notes.")
    para(doc, "9. Use Settlements to record customer receipts and vendor payments.")
    para(doc, "10. Use Reports to view trial balance, profit and loss, balance sheet, aging, statements, stock reports, and reconciliations.")

    heading(doc, "Appendix B: System Configuration Detail", 2)
    add_table(
        doc,
        ["Area", "Configuration detail"],
        [
            ["Frontend", "Install dependencies from root package.json and run npm run dev."],
            ["Backend", "Install dependencies in finflow-backend and run npm start or npm run backend from root."],
            ["Database", "Use MySQL and import mysql-import-schema.sql or relevant schema/migration files."],
            ["Authentication", "Set JWT_SECRET and required production environment values."],
            ["Email OTP", "Configure SMTP or Gmail app password environment variables."],
            ["KYC uploads", "Backend stores files under finflow-backend/uploads and serves /uploads."],
            ["Tests", "Run npm test --prefix finflow-backend."],
        ],
        widths=[2200, 7160],
    )

    heading(doc, "Appendix C: Backend Test Summary", 2)
    add_table(
        doc,
        ["Test area", "Evidence file", "Latest result"],
        [
            ["Counterparty-safe accounting reports", "accounting-reports-counterparty.test.js", "Passed"],
            ["Approval workflow", "approval-workflow.test.js", "Passed"],
            ["Atomic posting", "atomic-posting.test.js", "2 failures"],
            ["Business relationships", "business-relationship-service.test.js", "Passed"],
            ["Counterparty refactor", "counterparty-refactor.test.js", "Passed"],
            ["Inventory item-vendor links", "inventory-item-vendor-links.test.js", "Passed"],
            ["Inventory ledger authority", "inventory-ledger-authority.test.js", "Passed"],
            ["Order-to-cash flow", "order-to-cash-flow.test.js", "Passed"],
            ["Procurement flow", "procurement-flow.test.js", "Passed"],
            ["Reconciliation reports", "reconciliation-reports.test.js", "Passed"],
            ["Returns documents", "returns-documents.test.js", "Passed"],
            ["Sales invoice COGS", "sales-invoice-cogs.test.js", "Passed"],
            ["Settlement advance accounting", "settlement-advance-accounting.test.js", "Passed"],
        ],
        widths=[2900, 3600, 2860],
    )
    para(doc, "Latest local backend test command: npm test --prefix finflow-backend. Result: 61 passed, 2 failed, 63 total.")

    heading(doc, "Appendix D: Additional Screenshots", 2)
    para(doc)
    heading(doc, "Appendix E: Database Schema Notes", 2)
    para(
        doc,
        "Important schema areas include profiles, pending_signups, kyc_status, kyc_documents, counterparties, counterparty_roles, business_relationships, items, warehouses, stock_movements, chart_of_accounts, journal_entries, journal_lines, tax_codes, tax_transactions, bank_accounts, payments, payment_allocations, sales_quote_headers, sales_order_headers, sales_invoice_headers, sales_credit_note_headers, purchase_order_headers, goods_receipt_headers, purchase_bill_headers, purchase_debit_note_headers, approval_workflows, approval_steps, approval_decisions, audit_logs, and khalti_vendor_payment_sessions.",
    )
    heading(doc, "Appendix F: Sample Outputs and Reports", 2)
    para(doc)


def build():
    doc = setup_document(Document())
    set_footer(doc.sections[0])
    add_cover(doc)
    add_front_matter(doc)
    add_introduction(doc)
    add_literature_review(doc)
    add_methodology(doc)
    add_tools(doc)
    add_artefact_design(doc)
    add_conclusion(doc)
    add_evaluation(doc)
    add_project_management(doc)
    add_references(doc)
    add_appendices(doc)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
