"""
Exporters — turn a report dict into CSV / Excel / PDF bytes.
Each function returns bytes, ready for st.download_button.
"""
import io
import zipfile
import pandas as pd


# ────────────────────────────────────────────────────────────
# CSV
# ────────────────────────────────────────────────────────────
def to_csv(df: pd.DataFrame) -> bytes:
    """Single-dataset CSV."""
    return df.to_csv(index=False).encode("utf-8")


def to_csv_zip(report: dict) -> bytes:
    """Multi-dataset CSV, bundled into a ZIP."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, df in report.items():
            safe = _safe_filename(name)
            z.writestr(f"{safe}.csv", df.to_csv(index=False))
    return buf.getvalue()


# ────────────────────────────────────────────────────────────
# Excel
# ────────────────────────────────────────────────────────────
def to_excel(report: dict, kpis: dict = None, meta: dict = None) -> bytes:
    """Multi-sheet workbook: Summary sheet + one sheet per dataset."""
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        # Summary sheet
        summary_rows = []
        if meta:
            for k, v in meta.items():
                summary_rows.append({"Section": "Report Info", "Field": k, "Value": str(v)})
        if kpis:
            for k, v in kpis.items():
                summary_rows.append({"Section": "Summary KPI", "Field": k, "Value": str(v)})
        if summary_rows:
            pd.DataFrame(summary_rows).to_excel(
                writer, sheet_name="Summary", index=False
            )

        # One sheet per dataset
        for name, df in report.items():
            sheet = _safe_sheet_name(name)
            df.to_excel(writer, sheet_name=sheet, index=False)

    return buf.getvalue()


# ────────────────────────────────────────────────────────────
# PDF
# ────────────────────────────────────────────────────────────
def to_pdf(report: dict, kpis: dict = None, meta: dict = None) -> bytes:
    """Branded PDF: title page + KPI table + one table per dataset."""
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak,
    )

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=landscape(A4),
        leftMargin=20, rightMargin=20, topMargin=30, bottomMargin=30,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title", parent=styles["Title"],
        fontSize=20, textColor=colors.HexColor("#0B6B3A"),
    )
    h2_style = ParagraphStyle(
        "H2", parent=styles["Heading2"],
        fontSize=13, textColor=colors.HexColor("#0B6B3A"), spaceAfter=6,
    )
    story = []

    # ── Title page ──
    story.append(Paragraph("CRCSP M&E Report", title_style))
    story.append(Spacer(1, 12))
    if meta:
        meta_data = [[k, str(v)] for k, v in meta.items()]
        meta_table = Table(meta_data, colWidths=[130, 500])
        meta_table.setStyle(TableStyle([
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(meta_table)
    story.append(Spacer(1, 18))

    # ── KPI table ──
    if kpis:
        story.append(Paragraph("Summary KPIs", h2_style))
        kpi_data = [["Metric", "Value"]] + [[k, str(v)] for k, v in kpis.items()]
        kpi_table = Table(kpi_data, colWidths=[300, 300], hAlign="LEFT")
        kpi_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B6B3A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CCCCCC")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        story.append(kpi_table)
        story.append(Spacer(1, 14))

    # ── One section per dataset ──
    for name, df in report.items():
        story.append(PageBreak())
        story.append(Paragraph(name, h2_style))
        story.append(Paragraph(f"{len(df)} rows", styles["Normal"]))
        story.append(Spacer(1, 8))

        if df.empty:
            story.append(Paragraph("(no data — filters may have excluded all rows)", styles["Normal"]))
            continue

        # Cap columns so table fits A4 landscape
        cols = list(df.columns)[:10]
        header = [str(c) for c in cols]
        rows = df[cols].astype(str).head(200).values.tolist()

        data_table = Table(
            [header] + rows,
            colWidths=[max(50, 780 // max(1, len(cols)))] * len(cols),
            repeatRows=1,
        )
        data_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0B6B3A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#DDDDDD")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [colors.white, colors.HexColor("#F7F7F7")]),
        ]))
        story.append(data_table)

    doc.build(story)
    return buf.getvalue()


# ────────────────────────────────────────────────────────────
# Helpers
# ────────────────────────────────────────────────────────────
def _safe_filename(name: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in name)


def _safe_sheet_name(name: str) -> str:
    # Excel sheet names: max 31 chars, no / \ ? * [ ] :
    s = "".join(c if c.isalnum() or c in " -_" else "_" for c in name)
    return s[:31]