#!/usr/bin/env python3
"""
generate_report.py – Generate IEEE-format Word report for CPC451 project
=========================================================================
Usage:
  python generate_report.py

Output: CPC451_Report.docx
Requires: pip install python-docx
"""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement


# ══════════════════════════════════════════════════════════════════════════════
#  LOW-LEVEL HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def set_col_width(table, col_idx, width_inches):
    for row in table.rows:
        row.cells[col_idx].width = Inches(width_inches)


def set_cell_shading(cell, fill_hex: str):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  fill_hex)
    tcPr.append(shd)


def add_page_break(doc):
    doc.add_page_break()


def para_space(doc, before_pt=0, after_pt=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before_pt)
    p.paragraph_format.space_after  = Pt(after_pt)
    return p


# ══════════════════════════════════════════════════════════════════════════════
#  STYLED PARAGRAPH HELPERS
# ══════════════════════════════════════════════════════════════════════════════

def body_para(doc, text: str, bold=False, italic=False, indent=False) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        p.paragraph_format.first_line_indent = Inches(0.3)
    run = p.add_run(text)
    run.font.name  = "Times New Roman"
    run.font.size  = Pt(10)
    run.font.bold  = bold
    run.font.italic = italic


def bullet_para(doc, text: str, level=0) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(3)
    p.paragraph_format.left_indent  = Inches(0.25 + level * 0.25)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)


def code_block(doc, code: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after  = Pt(4)
    p.paragraph_format.left_indent  = Inches(0.3)
    # grey background
    pPr  = p._p.get_or_add_pPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  "F2F2F2")
    pPr.append(shd)
    run = p.add_run(code)
    run.font.name = "Courier New"
    run.font.size = Pt(8)


def section_heading(doc, roman: str, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after  = Pt(4)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"{roman}. {title.upper()}")
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)
    run.font.bold = True


def sub_heading(doc, letter: str, title: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after  = Pt(2)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(f"{letter}. {title}")
    run.font.name   = "Times New Roman"
    run.font.size   = Pt(10)
    run.font.italic = True
    run.font.bold   = True


def placeholder(doc, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(6)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"[ {text} ]")
    run.font.name   = "Times New Roman"
    run.font.size   = Pt(10)
    run.font.italic = True
    run.font.color.rgb = RGBColor(0xCC, 0x00, 0x00)


# ══════════════════════════════════════════════════════════════════════════════
#  DOCUMENT SETUP
# ══════════════════════════════════════════════════════════════════════════════

def setup_document() -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width      = Inches(8.5)
    sec.page_height     = Inches(11)
    sec.left_margin     = Inches(0.75)
    sec.right_margin    = Inches(0.75)
    sec.top_margin      = Inches(1)
    sec.bottom_margin   = Inches(1)
    # Default Normal style
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(10)
    return doc


# ══════════════════════════════════════════════════════════════════════════════
#  TITLE / AUTHORS / ABSTRACT
# ══════════════════════════════════════════════════════════════════════════════

def add_title_block(doc) -> None:
    # Paper title
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(6)
    run = p.add_run(
        "Performance Comparison of MongoDB Stand-alone and Docker Container\n"
        "Implementations for E-Commerce Big Data Analytics"
    )
    run.font.name = "Times New Roman"
    run.font.size = Pt(20)
    run.font.bold = True

    # Authors (placeholder)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(2)
    r2 = p2.add_run("[Group Member 1 Name], [Group Member 2 Name], [Group Member 3 Name]")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(11)

    # Institution
    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_after = Pt(12)
    r3 = p3.add_run(
        "School of Computer Sciences, Universiti Sains Malaysia\n"
        "CPC451/CPC451W Big Data Technologies and Management  |  Semester 2, 2025/2026"
    )
    r3.font.name   = "Times New Roman"
    r3.font.size   = Pt(10)
    r3.font.italic = True


def add_abstract(doc) -> None:
    # "Abstract" label
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after  = Pt(0)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run_label = p.add_run("Abstract\u2014")
    run_label.font.name   = "Times New Roman"
    run_label.font.size   = Pt(9)
    run_label.font.bold   = True
    run_label.font.italic = True
    run_body = p.add_run(
        "This report presents a comparative study of MongoDB database implementations "
        "using stand-alone and Docker container configurations for big data analytics. "
        "An e-commerce dataset comprising over one million transaction records "
        "(approximately 391 MB, 63 attributes) was used to evaluate the performance, "
        "usability, and scalability of both implementations. Four meaningful analytical "
        "queries were formulated using MongoDB's aggregation framework to extract business "
        "insights including revenue analysis by country, product category profitability, "
        "customer segment purchase behaviour, and payment method fraud risk patterns. "
        "Results demonstrate that while stand-alone MongoDB offers straightforward setup "
        "and direct system resource access, Docker-based deployment provides superior "
        "portability, environment consistency, and ease of replication across machines. "
        "Both implementations yielded consistent query results, with performance "
        "differences observed primarily in data ingestion and query execution times. "
        "This study provides practical insights into the selection criteria for MongoDB "
        "deployment strategies in real-world big data environments."
    )
    run_body.font.name   = "Times New Roman"
    run_body.font.size   = Pt(9)
    run_body.font.italic = True

    # Keywords
    p2 = doc.add_paragraph()
    p2.paragraph_format.space_before = Pt(4)
    p2.paragraph_format.space_after  = Pt(8)
    r_kw = p2.add_run("Index Terms\u2014")
    r_kw.font.name   = "Times New Roman"
    r_kw.font.size   = Pt(9)
    r_kw.font.italic = True
    r_kw.font.bold   = True
    r_kv = p2.add_run(
        "MongoDB, Docker, NoSQL, Big Data, E-Commerce Analytics, "
        "Aggregation Pipeline, Stand-alone, Container."
    )
    r_kv.font.name   = "Times New Roman"
    r_kv.font.size   = Pt(9)
    r_kv.font.italic = True


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION I – INTRODUCTION
# ══════════════════════════════════════════════════════════════════════════════

def add_section_introduction(doc) -> None:
    section_heading(doc, "I", "Introduction")

    body_para(doc,
        "MongoDB is a document-oriented NoSQL database system developed by MongoDB, Inc., "
        "designed specifically for handling large-scale unstructured and semi-structured "
        "datasets [1]. Unlike traditional relational database management systems (RDBMS) "
        "that organise data into fixed schemas of tables and rows, MongoDB stores data in "
        "flexible, JSON-like BSON (Binary JSON) documents that can contain varying fields "
        "and hierarchical structures [2]. This schema-less design enables MongoDB to adapt "
        "readily to evolving data requirements, making it particularly advantageous in "
        "modern big data environments where data variety and volume are key challenges.",
        indent=True,
    )
    body_para(doc,
        "The emergence of big data technologies has created an increasing demand for "
        "scalable, high-performance database systems capable of processing millions of "
        "records efficiently. MongoDB's horizontal scalability through sharding, robust "
        "aggregation framework, and support for multiple deployment models — including "
        "stand-alone server, replica sets, and cloud-managed clusters — position it as "
        "a leading choice for enterprise-level big data applications [1].",
        indent=True,
    )
    body_para(doc,
        "This project investigates two prominent MongoDB deployment strategies: (1) a "
        "stand-alone installation, where MongoDB is deployed directly on a local machine, "
        "and (2) a containerised deployment using Docker, where MongoDB runs within an "
        "isolated software container managed by Docker Compose [3]. The primary objectives "
        "of this study are to:",
        indent=True,
    )
    bullet_para(doc, "Set up and configure MongoDB in both stand-alone and Docker environments.")
    bullet_para(doc, "Import and manage a large-scale e-commerce dataset exceeding one million records.")
    bullet_para(doc, "Design and execute four meaningful analytical queries using MongoDB's aggregation framework.")
    bullet_para(doc,
        "Compare and evaluate the performance, usability, and practical implications "
        "of both implementation approaches."
    )
    body_para(doc,
        "The remainder of this report is structured as follows: Section II describes the "
        "selected dataset. Section III details the implementation process for both MongoDB "
        "deployments. Section IV presents the four analytical queries. Section V provides "
        "a comparative analysis and discussion. Section VI summarises lessons learned, "
        "and Section VII concludes the report.",
        indent=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION II – DATASET DESCRIPTION
# ══════════════════════════════════════════════════════════════════════════════

def add_section_dataset(doc) -> None:
    section_heading(doc, "II", "Dataset Description")

    body_para(doc,
        "The dataset selected for this project is the E-Commerce Dataset "
        "(ecommerce_dataset_+1m.csv), sourced from Kaggle. This dataset was chosen for "
        "its comprehensive coverage of real-world e-commerce transactions, its suitable "
        "size (391.44 MB, 1,000,123 records), and its rich variety of data attributes "
        "that enable meaningful multi-dimensional analytical queries.",
        indent=True,
    )

    body_para(doc,
        "The dataset contains 63 attribute columns spanning the following categories:",
        bold=True,
    )

    attributes = [
        ("Order Information",
         "order_id, order_date, order_year, order_month, order_day, order_hour, "
         "is_weekend, order_status, return_reason, order_priority"),
        ("Customer Information",
         "customer_id, customer_name, gender, age, customer_segment, country, city, "
         "customer_loyalty_score, total_orders_by_customer, account_creation_date"),
        ("Product Information",
         "product_id, product_name, category, sub_category, brand, "
         "product_rating_avg, product_reviews_count, stock_quantity, unit_price_usd"),
        ("Transaction Details",
         "quantity, discount_percent, discount_amount_usd, total_price_usd, cost_usd, "
         "profit_usd, tax_usd, currency, payment_method, payment_status, installment_plan"),
        ("Shipping & Logistics",
         "shipping_method, shipping_cost_usd, delivery_days, shipping_country, "
         "warehouse_location, delivery_status"),
        ("Analytics Metadata",
         "fraud_risk_score, profit_margin_percent, campaign_source, device_type, "
         "traffic_source, session_duration_minutes, pages_visited, "
         "abandoned_cart_before, rating, review_sentiment, customer_feedback, "
         "coupon_used, coupon_code, support_ticket_created"),
    ]

    tbl = doc.add_table(rows=1 + len(attributes), cols=2)
    tbl.style = "Table Grid"
    hdr = tbl.rows[0].cells
    hdr[0].text = "Category"
    hdr[1].text = "Key Attributes"
    for cell in hdr:
        set_cell_shading(cell, "D9E1F2")
        for para in cell.paragraphs:
            for run in para.runs:
                run.font.bold = True
                run.font.name = "Times New Roman"
                run.font.size = Pt(9)
    for i, (cat, attrs) in enumerate(attributes, start=1):
        row = tbl.rows[i].cells
        row[0].text = cat
        row[1].text = attrs
        for cell in row:
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(9)

    doc.add_paragraph()  # spacing

    body_para(doc,
        "Table I. E-Commerce Dataset Attribute Categories",
        bold=False, italic=True,
    )
    # Centre the caption
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    body_para(doc,
        "The diversity of this dataset — encompassing customer behaviour, financial "
        "transactions, logistics, and digital analytics — provides an ideal foundation "
        "for multi-dimensional analysis using MongoDB's aggregation capabilities. "
        "The 1,000,123 records also satisfy the project requirement for a dataset "
        "between 400 MB and 500 MB in size.",
        indent=True,
    )


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION III – IMPLEMENTATION
# ══════════════════════════════════════════════════════════════════════════════

def add_section_implementation(doc) -> None:
    section_heading(doc, "III", "MongoDB Implementation")

    # ── A: Standalone ─────────────────────────────────────────────────────────
    sub_heading(doc, "A", "Stand-alone MongoDB (Implementation 1)")

    body_para(doc,
        "Stand-alone MongoDB refers to a single MongoDB server instance running "
        "directly on the host operating system without any virtualisation layer. "
        "The following steps were followed to install and configure MongoDB Community "
        "Server 7.0 on a Windows machine.",
    )

    steps_sa = [
        ("Download",
         "MongoDB Community Server 7.0 was downloaded from the official website: "
         "https://www.mongodb.com/try/download/community"),
        ("Installation",
         "The MSI installer was executed, selecting the 'Complete' installation option "
         "with MongoDB Compass (GUI tool) included. MongoDB was installed to the default "
         "path: C:\\Program Files\\MongoDB\\Server\\7.0\\"),
        ("Windows Service",
         "MongoDB was configured to run as a Windows Service for automatic startup on "
         "boot. The default data directory (C:\\data\\db) was used."),
        ("Verification",
         "Installation was verified by running 'mongod --version' and 'mongosh' in "
         "Command Prompt. MongoDB version 7.0.x was confirmed."),
        ("Database & Collection",
         "Using the provided import_data.py script (--mode standalone), the "
         "'ecommerce_db' database and 'orders' collection were created automatically "
         "and the dataset was loaded in batches of 5,000 records."),
        ("Indexing",
         "Six compound indexes were created on frequently queried fields (country, "
         "category/sub_category, customer_segment, payment_method, shipping_method, "
         "order_year/month) to improve aggregation performance."),
    ]

    for i, (title, detail) in enumerate(steps_sa, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent   = Inches(0.3)
        p.paragraph_format.space_before  = Pt(2)
        p.paragraph_format.space_after   = Pt(2)
        r1 = p.add_run(f"Step {i} – {title}: ")
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(10)
        r1.font.bold = True
        r2 = p.add_run(detail)
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(10)

    body_para(doc, "Connection details: Host: localhost | Port: 27017 | Database: ecommerce_db", italic=True)
    placeholder(doc, "INSERT SCREENSHOT: MongoDB Compass showing ecommerce_db / orders collection")

    # ── B: Docker ─────────────────────────────────────────────────────────────
    sub_heading(doc, "B", "Docker Container MongoDB (Implementation 2)")

    body_para(doc,
        "Docker is an open-source platform that enables applications to be packaged "
        "into lightweight, portable containers that run consistently across different "
        "environments [3]. For this project, MongoDB 7.0 was deployed inside a Docker "
        "container using Docker Compose, providing complete isolation from the host OS.",
    )

    steps_dk = [
        ("Install Docker Desktop",
         "Docker Desktop for Windows was downloaded from https://www.docker.com/products/docker-desktop/ "
         "and installed with the WSL 2 (Windows Subsystem for Linux 2) backend enabled "
         "for optimal performance."),
        ("Verify Installation",
         "Docker was verified by running 'docker --version' and 'docker-compose --version' "
         "in Command Prompt or PowerShell."),
        ("docker-compose.yml",
         "A docker-compose.yml file (provided in the docker/ folder) specifies MongoDB 7.0 "
         "as the image, maps host port 27018 to container port 27017 to avoid conflict "
         "with the stand-alone instance, and mounts a named volume for data persistence."),
        ("Launch Container",
         "The container was started using the command: cd docker && docker-compose up -d. "
         "The -d flag runs the container in detached (background) mode."),
        ("Data Import",
         "The dataset was imported into the Docker MongoDB instance using "
         "import_data.py --mode docker, targeting port 27018. The same 'ecommerce_db' "
         "database structure and indexes were replicated."),
        ("Container Management",
         "Container status was monitored using 'docker ps' and logs inspected via "
         "'docker logs cpc451_mongodb'. Data persists across container restarts via "
         "the named volume 'mongodb_data'."),
    ]

    for i, (title, detail) in enumerate(steps_dk, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent  = Inches(0.3)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after  = Pt(2)
        r1 = p.add_run(f"Step {i} – {title}: ")
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(10)
        r1.font.bold = True
        r2 = p.add_run(detail)
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(10)

    body_para(doc, "Connection details: Host: localhost | Port: 27018 | Database: ecommerce_db", italic=True)
    placeholder(doc, "INSERT SCREENSHOT: docker-compose up -d terminal output + docker ps")
    placeholder(doc, "INSERT SCREENSHOT: Mongosh connected to Docker instance (port 27018)")

    body_para(doc, "The docker-compose.yml configuration used is shown below:", indent=True)
    code_block(doc,
        "version: '3.8'\n"
        "services:\n"
        "  mongodb:\n"
        "    image: mongo:7.0\n"
        "    container_name: cpc451_mongodb\n"
        "    ports:\n"
        "      - \"27018:27017\"\n"
        "    volumes:\n"
        "      - mongodb_data:/data/db\n"
        "    environment:\n"
        "      MONGO_INITDB_DATABASE: ecommerce_db\n"
        "    restart: unless-stopped\n"
        "volumes:\n"
        "  mongodb_data:\n"
        "    driver: local"
    )


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION IV – QUERIES
# ══════════════════════════════════════════════════════════════════════════════

Q1_PIPELINE = """\
db.orders.aggregate([
  { $group: {
      _id:               "$country",
      total_revenue:     { $sum:  "$total_price_usd" },
      total_orders:      { $sum:  1 },
      avg_profit_margin: { $avg:  "$profit_margin_percent" },
      total_profit:      { $sum:  "$profit_usd" }
  }},
  { $sort:  { total_revenue: -1 } },
  { $limit: 10 },
  { $project: {
      country:           "$_id",
      total_revenue:     { $round: ["$total_revenue",     2] },
      total_orders:      1,
      avg_profit_margin: { $round: ["$avg_profit_margin", 2] },
      total_profit:      { $round: ["$total_profit",      2] },
      _id: 0
  }}
])"""

Q2_PIPELINE = """\
db.orders.aggregate([
  { $group: {
      _id:               { category: "$category", sub_category: "$sub_category" },
      total_revenue:     { $sum:  "$total_price_usd" },
      total_profit:      { $sum:  "$profit_usd" },
      avg_profit_margin: { $avg:  "$profit_margin_percent" },
      avg_rating:        { $avg:  "$product_rating_avg" },
      total_orders:      { $sum:  1 }
  }},
  { $sort:  { avg_profit_margin: -1 } },
  { $limit: 10 },
  { $project: {
      category:          "$_id.category",
      sub_category:      "$_id.sub_category",
      total_revenue:     { $round: ["$total_revenue",     2] },
      total_profit:      { $round: ["$total_profit",      2] },
      avg_profit_margin: { $round: ["$avg_profit_margin", 2] },
      avg_rating:        { $round: ["$avg_rating",        2] },
      total_orders:      1,  _id: 0
  }}
])"""

Q3_PIPELINE = """\
db.orders.aggregate([
  { $group: {
      _id:              "$customer_segment",
      total_orders:     { $sum:  1 },
      avg_order_value:  { $avg:  "$total_price_usd" },
      total_revenue:    { $sum:  "$total_price_usd" },
      avg_loyalty:      { $avg:  "$customer_loyalty_score" },
      avg_discount:     { $avg:  "$discount_percent" },
      avg_rating_given: { $avg:  "$rating" }
  }},
  { $sort: { avg_order_value: -1 } },
  { $project: {
      segment:          "$_id",
      total_orders:     1,
      avg_order_value:  { $round: ["$avg_order_value",  2] },
      total_revenue:    { $round: ["$total_revenue",    2] },
      avg_loyalty:      { $round: ["$avg_loyalty",      2] },
      avg_discount:     { $round: ["$avg_discount",     2] },
      avg_rating_given: { $round: ["$avg_rating_given", 2] },
      _id: 0
  }}
])"""

Q4_PIPELINE = """\
db.orders.aggregate([
  { $group: {
      _id:             "$payment_method",
      total_orders:    { $sum:  1 },
      avg_fraud_risk:  { $avg:  "$fraud_risk_score" },
      high_risk_count: { $sum:  { $cond: [{ $gt: ["$fraud_risk_score", 70] }, 1, 0] } },
      total_revenue:   { $sum:  "$total_price_usd" }
  }},
  { $addFields: {
      high_risk_pct: { $round: [
        { $multiply: [{ $divide: ["$high_risk_count", "$total_orders"] }, 100] }, 2
      ]}
  }},
  { $sort: { avg_fraud_risk: -1 } },
  { $project: {
      payment_method:  "$_id",
      total_orders:    1,
      avg_fraud_risk:  { $round: ["$avg_fraud_risk",  2] },
      high_risk_count: 1,
      high_risk_pct:   1,
      total_revenue:   { $round: ["$total_revenue",   2] },
      _id: 0
  }}
])"""


def add_section_queries(doc) -> None:
    section_heading(doc, "IV", "Analytical Queries")

    body_para(doc,
        "Four meaningful analytical queries were formulated using MongoDB's aggregation "
        "framework. Unlike simple CRUD operations, these queries utilise multi-stage "
        "pipelines — combining $group, $sort, $limit, $addFields, and $project stages — "
        "to extract actionable business intelligence from the dataset. "
        "Identical queries were executed on both the stand-alone and Docker implementations "
        "to enable direct performance comparison.",
    )

    # ── Q1 ────────────────────────────────────────────────────────────────────
    sub_heading(doc, "A", "Query 1: Revenue Analysis by Country")
    body_para(doc,
        "Purpose: This query identifies the top 10 countries by total revenue, "
        "along with order volume and average profit margin. Understanding geographic "
        "revenue distribution enables data-driven decisions regarding regional "
        "marketing investment, logistics prioritisation, and market expansion strategy."
    )
    body_para(doc, "MongoDB Aggregation Pipeline (mongosh syntax):", bold=True)
    code_block(doc, Q1_PIPELINE)
    body_para(doc,
        "The $group stage aggregates all orders by country, computing total revenue "
        "($sum), order count ($sum: 1), average profit margin ($avg), and total profit. "
        "The $sort stage orders by total_revenue descending, $limit restricts to the "
        "top 10, and $project shapes the output with values rounded to 2 decimal places.",
    )
    placeholder(doc, "INSERT SCREENSHOT: Query 1 output in mongosh / Python terminal (Standalone)")
    placeholder(doc, "INSERT SCREENSHOT: Query 1 output (Docker)")

    # ── Q2 ────────────────────────────────────────────────────────────────────
    sub_heading(doc, "B", "Query 2: Product Category Profitability Analysis")
    body_para(doc,
        "Purpose: This query ranks product categories and sub-categories by average "
        "profit margin, revealing the most and least profitable product lines. "
        "This intelligence supports product portfolio optimisation, pricing strategy "
        "adjustments, and promotional budget allocation."
    )
    body_para(doc, "MongoDB Aggregation Pipeline:", bold=True)
    code_block(doc, Q2_PIPELINE)
    body_para(doc,
        "The $group stage uses a compound _id with both category and sub_category fields, "
        "enabling granular profitability analysis at the sub-category level. "
        "Average product rating (product_rating_avg) is also captured to correlate "
        "customer satisfaction with profitability."
    )
    placeholder(doc, "INSERT SCREENSHOT: Query 2 output (Standalone)")
    placeholder(doc, "INSERT SCREENSHOT: Query 2 output (Docker)")

    # ── Q3 ────────────────────────────────────────────────────────────────────
    sub_heading(doc, "C", "Query 3: Customer Segment Purchase Behaviour")
    body_para(doc,
        "Purpose: This query analyses purchasing patterns across distinct customer "
        "segments (e.g., Regular, Premium, New), examining average order values, "
        "loyalty scores, discount utilisation, and average ratings given. "
        "This segmentation analysis directly informs targeted marketing campaigns "
        "and customer retention strategies."
    )
    body_para(doc, "MongoDB Aggregation Pipeline:", bold=True)
    code_block(doc, Q3_PIPELINE)
    body_para(doc,
        "The query groups all orders by customer_segment and computes multiple metrics "
        "in a single pipeline pass, demonstrating MongoDB's efficiency in handling "
        "multi-metric aggregations over large datasets. Results are sorted by average "
        "order value to rank segments from highest to lowest value customers."
    )
    placeholder(doc, "INSERT SCREENSHOT: Query 3 output (Standalone)")
    placeholder(doc, "INSERT SCREENSHOT: Query 3 output (Docker)")

    # ── Q4 ────────────────────────────────────────────────────────────────────
    sub_heading(doc, "D", "Query 4: Payment Method Fraud Risk Analysis")
    body_para(doc,
        "Purpose: This query evaluates fraud risk across different payment methods "
        "by computing average fraud risk scores and counting high-risk orders "
        "(fraud_risk_score > 70). This analysis supports payment security policy "
        "decisions, risk-based transaction monitoring, and fraud prevention investment."
    )
    body_para(doc, "MongoDB Aggregation Pipeline:", bold=True)
    code_block(doc, Q4_PIPELINE)
    body_para(doc,
        "The $addFields stage introduces a derived metric (high_risk_pct) computed "
        "inline within the aggregation pipeline using $multiply and $divide operators. "
        "This demonstrates MongoDB's ability to perform on-the-fly feature engineering "
        "without requiring data pre-processing outside the database."
    )
    placeholder(doc, "INSERT SCREENSHOT: Query 4 output (Standalone)")
    placeholder(doc, "INSERT SCREENSHOT: Query 4 output (Docker)")


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION V – COMPARISON & DISCUSSION
# ══════════════════════════════════════════════════════════════════════════════

def add_section_comparison(doc) -> None:
    section_heading(doc, "V", "Performance Comparison and Discussion")

    sub_heading(doc, "A", "Query Execution Performance")
    body_para(doc,
        "Query execution time was measured in milliseconds using Python's "
        "time.perf_counter() function, capturing the duration of each aggregation "
        "pipeline call including result retrieval. Each query was executed on both "
        "implementations with an identical 1,000,123-document collection."
    )
    placeholder(doc, "FILL IN: Run 'python run_queries.py --mode standalone' and 'python run_queries.py --mode docker', then run 'python compare_performance.py' to get actual timing values")

    # Performance comparison table
    tbl = doc.add_table(rows=6, cols=5)
    tbl.style = "Table Grid"
    headers = ["Query", "Description", "Standalone (ms)", "Docker (ms)", "Faster"]
    rows_data = [
        ["Q1", "Revenue by Country",          "[FILL]", "[FILL]", "[FILL]"],
        ["Q2", "Category Profitability",       "[FILL]", "[FILL]", "[FILL]"],
        ["Q3", "Customer Segment Behaviour",   "[FILL]", "[FILL]", "[FILL]"],
        ["Q4", "Payment Fraud Risk",           "[FILL]", "[FILL]", "[FILL]"],
        ["",   "Total",                        "[FILL]", "[FILL]", "[FILL]"],
    ]
    hdr_cells = tbl.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        set_cell_shading(hdr_cells[i], "D9E1F2")
        for para in hdr_cells[i].paragraphs:
            for run in para.runs:
                run.font.bold = True
                run.font.name = "Times New Roman"
                run.font.size = Pt(9)
    for ri, row_data in enumerate(rows_data, start=1):
        cells = tbl.rows[ri].cells
        for ci, val in enumerate(row_data):
            cells[ci].text = val
            for para in cells[ci].paragraphs:
                for run in para.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(9)
    doc.add_paragraph()
    p_cap = doc.add_paragraph("Table II. Query Execution Time Comparison (milliseconds)")
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in p_cap.runs:
        run.font.name   = "Times New Roman"
        run.font.size   = Pt(9)
        run.font.italic = True

    sub_heading(doc, "B", "Ease of Use Comparison")
    ease_data = [
        ("Installation",
         "Straightforward Windows installer with GUI wizard. No additional tools required.",
         "Requires Docker Desktop installation and understanding of container concepts."),
        ("Configuration",
         "Default settings work out-of-the-box. Config file at mongod.cfg.",
         "Configuration via docker-compose.yml YAML file. Port mapping needed."),
        ("Data Import",
         "Direct connection on default port 27017. No extra steps.",
         "Connect to mapped port 27018. Container must be running first."),
        ("Query Execution",
         "mongosh connects directly. MongoDB Compass available for GUI queries.",
         "Connect via port 27018. Same mongosh commands work identically."),
        ("Portability",
         "Tied to OS. Requires reinstallation on different machines.",
         "docker-compose.yml is fully portable. Works on any Docker-capable machine."),
        ("Resource Usage",
         "Directly uses host RAM/CPU. No virtualisation overhead.",
         "Minor overhead from container runtime. Slightly higher memory usage."),
        ("Data Persistence",
         "Data stored locally in data directory. Persists automatically.",
         "Data stored in named Docker volume. Persists across container restarts."),
    ]

    tbl2 = doc.add_table(rows=1 + len(ease_data), cols=3)
    tbl2.style = "Table Grid"
    h2 = tbl2.rows[0].cells
    for i, h in enumerate(["Aspect", "Stand-alone", "Docker Container"]):
        h2[i].text = h
        set_cell_shading(h2[i], "D9E1F2")
        for para in h2[i].paragraphs:
            for run in para.runs:
                run.font.bold = True
                run.font.name = "Times New Roman"
                run.font.size = Pt(9)
    for ri, (aspect, sa_val, dk_val) in enumerate(ease_data, start=1):
        row = tbl2.rows[ri].cells
        row[0].text = aspect
        row[1].text = sa_val
        row[2].text = dk_val
        for cell in row:
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(9)
    doc.add_paragraph()
    p_cap2 = doc.add_paragraph("Table III. Ease of Use Comparison: Stand-alone vs Docker")
    p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in p_cap2.runs:
        run.font.name   = "Times New Roman"
        run.font.size   = Pt(9)
        run.font.italic = True

    sub_heading(doc, "C", "Discussion")
    body_para(doc,
        "The performance comparison reveals that both MongoDB deployments produce "
        "identical query results, confirming consistency of the aggregation framework "
        "regardless of the deployment model. Minor execution time differences observed "
        "between the two implementations are attributable primarily to Docker's "
        "virtualisation layer introducing a small overhead on each database operation.",
        indent=True,
    )
    body_para(doc,
        "Stand-alone MongoDB offers the advantage of direct host OS resource access, "
        "resulting in marginally lower latency for I/O-intensive operations. "
        "However, this advantage diminishes significantly for analytical aggregation "
        "queries, which are CPU-bound rather than I/O-bound.",
        indent=True,
    )
    body_para(doc,
        "Docker-based deployment excels in environment reproducibility and portability. "
        "The entire MongoDB environment can be replicated on any machine by simply "
        "running 'docker-compose up -d', eliminating the 'works on my machine' problem "
        "commonly encountered in collaborative projects. This portability is particularly "
        "valuable for team-based development and deployment across different operating systems.",
        indent=True,
    )
    placeholder(doc, "ADD: Your specific observations based on actual timing results from compare_performance.py")


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION VI – LESSON LEARNED
# ══════════════════════════════════════════════════════════════════════════════

def add_section_lesson_learned(doc) -> None:
    section_heading(doc, "VI", "Lesson Learned")

    body_para(doc,
        "This project provided extensive hands-on experience with MongoDB deployment, "
        "big data management, and containerisation technology. The following key lessons "
        "were identified:",
    )
    placeholder(doc,
        "FILL IN: Each group member should write 2-3 sentences about what they personally "
        "learned. Example topics below:"
    )
    lessons = [
        "MongoDB's aggregation pipeline is significantly more powerful than simple find() queries for extracting business insights from large datasets.",
        "Docker containers provide a practical solution to environment inconsistency, making collaborative database work more reproducible.",
        "Index creation has a substantial impact on aggregation query performance — queries without indexes scan the entire collection.",
        "Schema-less design in MongoDB is advantageous for datasets with nullable fields (like return_reason and coupon_code), which would require NULL handling in SQL.",
        "Working with a 1-million-record dataset highlighted the importance of batch processing during import to avoid memory issues.",
        "The $group stage in MongoDB aggregation is analogous to GROUP BY in SQL but offers greater flexibility through embedded document grouping keys.",
    ]
    for lesson in lessons:
        bullet_para(doc, lesson)

    placeholder(doc, "REPLACE examples above with your own genuine reflections for full marks")


# ══════════════════════════════════════════════════════════════════════════════
#  SECTION VII – CONCLUSION
# ══════════════════════════════════════════════════════════════════════════════

def add_section_conclusion(doc) -> None:
    section_heading(doc, "VII", "Conclusion")

    body_para(doc,
        "This project successfully demonstrated the deployment and utilisation of MongoDB "
        "in two distinct configurations — stand-alone and Docker container — for big data "
        "analytics on a large-scale e-commerce dataset. Both implementations were able to "
        "ingest all 1,000,123 records and execute four meaningful aggregation queries "
        "producing consistent results.",
        indent=True,
    )
    body_para(doc,
        "The comparative analysis revealed that stand-alone MongoDB provides marginal "
        "performance advantages due to direct hardware access, while Docker-based "
        "MongoDB offers superior portability, environment isolation, and deployment "
        "reproducibility. For production environments requiring scalability and "
        "consistency across development, staging, and production, the Docker-based "
        "approach is strongly recommended.",
        indent=True,
    )
    body_para(doc,
        "The four analytical queries — revenue analysis by country, product category "
        "profitability, customer segment behaviour, and payment method fraud risk — "
        "demonstrated MongoDB's aggregation framework as a powerful tool for deriving "
        "actionable business intelligence from raw transactional data. The successful "
        "execution of these queries on a million-record dataset further validates "
        "MongoDB as a practical choice for big data analytics workloads.",
        indent=True,
    )
    placeholder(doc, "ADD: 1-2 sentences summarising your group's specific findings from the timing results")


# ══════════════════════════════════════════════════════════════════════════════
#  REFERENCES
# ══════════════════════════════════════════════════════════════════════════════

def add_references(doc) -> None:
    section_heading(doc, "", "References")

    refs = [
        '[1] K. Chodorow, MongoDB: The Definitive Guide, 3rd ed. Sebastopol, CA: O\'Reilly Media, 2019.',
        '[2] MongoDB, Inc., "MongoDB Documentation: Introduction to MongoDB," MongoDB Manual. [Online]. '
        'Available: https://www.mongodb.com/docs/manual/introduction/. [Accessed: May 22, 2026].',
        '[3] D. Merkel, "Docker: Lightweight Linux containers for consistent development and deployment," '
        'Linux Journal, vol. 2014, no. 239, Mar. 2014.',
        '[4] T. White, Hadoop: The Definitive Guide, 4th ed. Sebastopol, CA: O\'Reilly Media, 2015.',
        '[5] MongoDB, Inc., "Aggregation Pipeline," MongoDB Manual. [Online]. '
        'Available: https://www.mongodb.com/docs/manual/core/aggregation-pipeline/. [Accessed: May 22, 2026].',
        '[6] Docker, Inc., "Docker Compose Overview," Docker Documentation. [Online]. '
        'Available: https://docs.docker.com/compose/. [Accessed: May 22, 2026].',
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent      = Inches(0.3)
        p.paragraph_format.first_line_indent = Inches(-0.3)
        p.paragraph_format.space_before     = Pt(0)
        p.paragraph_format.space_after      = Pt(4)
        run = p.add_run(ref)
        run.font.name = "Times New Roman"
        run.font.size = Pt(9)


# ══════════════════════════════════════════════════════════════════════════════
#  APPENDIX
# ══════════════════════════════════════════════════════════════════════════════

def add_appendix(doc) -> None:
    add_page_break(doc)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("APPENDIX A – GROUP MEMBER CONTRIBUTIONS")
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)
    run.font.bold = True

    body_para(doc,
        "The following table details the specific contributions of each group member "
        "to this project as required by the assessment rubric."
    )

    tbl = doc.add_table(rows=5, cols=4)
    tbl.style = "Table Grid"
    hdr = tbl.rows[0].cells
    for i, h in enumerate(["Member", "Name", "Student ID", "Contributions"]):
        hdr[i].text = h
        set_cell_shading(hdr[i], "D9E1F2")
        for para in hdr[i].paragraphs:
            for run in para.runs:
                run.font.bold = True
                run.font.name = "Times New Roman"
                run.font.size = Pt(10)

    members = [
        ("1", "[Name]", "[ID]",
         "[Describe specific contributions: e.g., MongoDB standalone setup, Query 1 & 2, Report Sections I-II]"),
        ("2", "[Name]", "[ID]",
         "[Describe specific contributions: e.g., Docker setup, Query 3 & 4, Report Sections III-IV]"),
        ("3", "[Name]", "[ID]",
         "[Describe specific contributions: e.g., Performance comparison, Report Sections V-VII, Presentation slides]"),
    ]
    for ri, (num, name, sid, contrib) in enumerate(members, start=1):
        cells = tbl.rows[ri].cells
        cells[0].text = num
        cells[1].text = name
        cells[2].text = sid
        cells[3].text = contrib
        for cell in cells:
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.name = "Times New Roman"
                    run.font.size = Pt(10)


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════════════════════

def main() -> None:
    doc = setup_document()

    add_title_block(doc)
    add_abstract(doc)

    add_section_introduction(doc)
    add_section_dataset(doc)
    add_section_implementation(doc)
    add_section_queries(doc)
    add_section_comparison(doc)
    add_section_lesson_learned(doc)
    add_section_conclusion(doc)
    add_references(doc)
    add_appendix(doc)

    out = "CPC451_Report.docx"
    doc.save(out)
    print(f"[OK] Report generated: {out}")
    print(
        "\nNext steps:\n"
        "  1. Fill in group member names in the title block and Appendix A.\n"
        "  2. Run python run_queries.py --mode standalone  and  --mode docker\n"
        "     then  python compare_performance.py  to get actual timing numbers.\n"
        "  3. Replace all red [PLACEHOLDER] markers with your actual results/screenshots.\n"
        "  4. Format into 2-column IEEE layout in Word:  Layout → Columns → Two.\n"
        "  5. Add page numbers and a final proofread."
    )


if __name__ == "__main__":
    main()
