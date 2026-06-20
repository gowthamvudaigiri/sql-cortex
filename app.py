"""Streamlit entry point for SQL Cortex."""

from __future__ import annotations

import json

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from graph.workflow import NODE_ORDER, analyze_sql
from models.schemas import Finding, ReviewResponse
from utils.llm import ConfigurationError
from utils.report_generator import generate_markdown, generate_pdf

DIALECTS = {
    "SQL Server": "tsql",
    "Snowflake": "snowflake",
    "PostgreSQL": "postgres",
    "Oracle": "oracle",
    "MySQL": "mysql",
    "Databricks SQL": "databricks",
    "BigQuery": "bigquery",
}

st.set_page_config(page_title="SQL Cortex", page_icon="🧠", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 2rem; max-width: 1500px;}
[data-testid="stMetricValue"] {color: #6c63ff;}
.stCodeBlock {border: 1px solid rgba(128,128,128,.25); border-radius: 8px;}
</style>
""", unsafe_allow_html=True)


def findings_frame(findings: list[Finding]) -> pd.DataFrame:
    rows = [{
        "Severity": item.severity.value.upper(), "Category": item.category,
        "Finding": item.message, "Recommendation": item.recommendation,
        "Line": item.line or "—",
    } for item in findings]
    return pd.DataFrame(rows)


def show_findings(findings: list[Finding]) -> None:
    if not findings:
        st.success("No findings reported.")
        return
    st.dataframe(findings_frame(findings), use_container_width=True, hide_index=True)


def copy_button(sql: str) -> None:
    payload = json.dumps(sql)
    components.html(f"""
    <button id="copy" style="padding:8px 14px;border-radius:7px;border:1px solid #777;
    background:transparent;color:inherit;cursor:pointer">Copy SQL</button>
    <span id="status" style="margin-left:8px;font-family:sans-serif"></span>
    <script>
    document.getElementById('copy').onclick = async () => {{
      await navigator.clipboard.writeText({payload});
      document.getElementById('status').textContent = 'Copied';
    }};
    </script>""", height=45)


def clear_review() -> None:
    """Reset widget and review state before Streamlit renders the next run."""
    st.session_state["sql_input"] = ""
    st.session_state.pop("review", None)


def render_review(review: ReviewResponse) -> None:
    a, b, c = st.columns(3)
    a.metric("Quality score", f"{review.report.quality_score}/100")
    b.metric("Readiness", review.report.production_readiness.replace("_", " ").title())
    c.metric("Execution time", f"{review.execution_seconds:.2f}s")

    tabs = st.tabs(["Validation Results", "Optimization Results", "Security Results", "Formatted SQL", "Final Report"])
    with tabs[0]:
        st.write(review.validation.summary)
        show_findings(review.validation.findings)
    with tabs[1]:
        st.write(review.optimization.summary)
        show_findings(review.optimization.findings)
        st.subheader("Optimized SQL")
        st.code(review.optimization.optimized_sql, language="sql", line_numbers=True)
        copy_button(review.optimization.optimized_sql)
    with tabs[2]:
        st.write(f"Risk level: **{review.security.risk_level.value.upper()}**")
        st.write(review.security.summary)
        show_findings(review.security.findings)
    with tabs[3]:
        st.write(review.formatting.summary)
        st.code(review.formatting.formatted_sql, language="sql", line_numbers=True)
        copy_button(review.formatting.formatted_sql)
    with tabs[4]:
        st.subheader("Executive summary")
        st.write(review.report.executive_summary)
        st.subheader("Critical actions")
        for item in review.report.critical_actions:
            st.markdown(f"- {item}")
        markdown = generate_markdown(review)
        left, right = st.columns(2)
        left.download_button("Download Markdown", markdown, "sql-cortex-report.md", "text/markdown", use_container_width=True)
        right.download_button("Download PDF", generate_pdf(review), "sql-cortex-report.pdf", "application/pdf", use_container_width=True)


with st.sidebar:
    st.title("🧠 SQL Cortex")
    st.caption("Multi-agent SQL production-readiness review")
    dialect_label = st.selectbox("SQL dialect", DIALECTS)
    st.divider()
    st.info("Queries are analyzed as text and are never executed.")

st.title("Review SQL before it reaches production")
st.caption("Validate correctness, security, performance, and readability in one pass.")

if "sql_input" not in st.session_state:
    st.session_state.sql_input = ""

sql = st.text_area(
    "SQL query", key="sql_input", height=310,
    placeholder="Paste one or more SQL statements here…",
)
analyze_col, clear_col, _ = st.columns([1, 1, 5])
analyze_clicked = analyze_col.button("Analyze", type="primary", use_container_width=True)
clear_col.button(
    "Clear",
    use_container_width=True,
    on_click=clear_review,
)

if analyze_clicked:
    if not sql.strip():
        st.warning("Enter a SQL query to analyze.")
    else:
        status = st.status("Running SQL Cortex agents…", expanded=True)
        placeholders = {node: status.empty() for node in NODE_ORDER}
        labels = {
            "validation": "Validation Agent", "security": "Security Agent",
            "optimization": "Optimization Agent", "formatting": "Formatting Agent",
            "report": "Report Aggregator",
        }
        for node in NODE_ORDER:
            placeholders[node].write(f"○ {labels[node]} queued")

        def complete(node: str) -> None:
            placeholders[node].write(f"✓ {labels[node]} complete")

        try:
            review = analyze_sql(sql, DIALECTS[dialect_label], complete)
            st.session_state.review = review
            status.update(label="Review complete", state="complete", expanded=False)
        except ConfigurationError as exc:
            status.update(label="Configuration required", state="error")
            st.error(str(exc))
        except Exception as exc:
            status.update(label="Analysis failed", state="error")
            st.error(f"SQL Cortex could not complete the review: {exc}")

if review := st.session_state.get("review"):
    render_review(review)
