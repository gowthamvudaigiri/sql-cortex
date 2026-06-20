"""Portable Markdown and PDF report rendering."""

from __future__ import annotations

from html import escape
from io import BytesIO

from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

from models.schemas import Finding, ReviewResponse


def _findings_markdown(findings: list[Finding]) -> str:
    if not findings:
        return "No findings."
    return "\n".join(
        f"- **{item.severity.value.upper()} · {item.category}**: {item.message} "
        f"_Recommendation: {item.recommendation}_"
        for item in findings
    )


def generate_markdown(review: ReviewResponse) -> str:
    report = review.report
    actions = "\n".join(f"- {x}" for x in report.critical_actions) or "- None"
    recommendations = "\n".join(f"- {x}" for x in report.recommendations) or "- None"
    changes = "\n".join(f"- {x}" for x in review.optimization.changes_made) or "- None"
    return f"""# SQL Cortex Review Report

**Dialect:** {review.dialect}  
**Quality score:** {report.quality_score}/100  
**Production readiness:** {report.production_readiness.replace('_', ' ').title()}  
**Analysis time:** {review.execution_seconds:.2f} seconds

## Executive Summary

{report.executive_summary}

## Critical Actions

{actions}

## Validation

{review.validation.summary}

{_findings_markdown(review.validation.findings)}

## Security

**Risk:** {review.security.risk_level.value.upper()}  
{review.security.summary}

{_findings_markdown(review.security.findings)}

## Optimization

{review.optimization.summary}

### Changes

{changes}

```sql
{review.optimization.optimized_sql}
```

## Formatted SQL

```sql
{review.formatting.formatted_sql}
```

## Recommendations

{recommendations}
"""


def generate_pdf(review: ReviewResponse) -> bytes:
    buffer = BytesIO()
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], alignment=TA_CENTER))
    styles.add(ParagraphStyle(name="Sql", parent=styles["Code"], fontSize=7, leading=9))
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm,
        title="SQL Cortex Review Report",
    )
    story = [
        Paragraph("SQL Cortex Review Report", styles["ReportTitle"]),
        Paragraph(
            f"Dialect: {escape(review.dialect)} | Quality: {review.report.quality_score}/100 | "
            f"Readiness: {escape(review.report.production_readiness)}",
            styles["Normal"],
        ),
        Spacer(1, 8),
        Paragraph("Executive Summary", styles["Heading1"]),
        Paragraph(escape(review.report.executive_summary), styles["BodyText"]),
    ]
    sections = [
        ("Validation", review.validation.summary, review.validation.findings),
        ("Security", review.security.summary, review.security.findings),
        ("Optimization", review.optimization.summary, review.optimization.findings),
    ]
    for heading, summary, findings in sections:
        story.extend([Spacer(1, 8), Paragraph(heading, styles["Heading1"]), Paragraph(escape(summary), styles["BodyText"])])
        if not findings:
            story.append(Paragraph("No findings.", styles["BodyText"]))
        for finding in findings:
            text = f"<b>{escape(finding.severity.value.upper())} · {escape(finding.category)}</b>: {escape(finding.message)}<br/><i>{escape(finding.recommendation)}</i>"
            story.extend([Paragraph(text, styles["BodyText"]), Spacer(1, 4)])
    story.extend([
        PageBreak(), Paragraph("Optimized SQL", styles["Heading1"]),
        Paragraph(escape(review.optimization.optimized_sql).replace("\n", "<br/>"), styles["Sql"]),
        Spacer(1, 12), Paragraph("Formatted SQL", styles["Heading1"]),
        Paragraph(escape(review.formatting.formatted_sql).replace("\n", "<br/>"), styles["Sql"]),
    ])
    doc.build(story)
    return buffer.getvalue()

