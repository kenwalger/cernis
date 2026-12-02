"""Reports: the run as JSON (complete, versioned), and as Markdown and HTML (for people)."""

from cernis.report.html import report_html
from cernis.report.json_report import FORMAT, FORMAT_VERSION, report_json
from cernis.report.markdown import report_markdown

__all__ = ["FORMAT", "FORMAT_VERSION", "report_html", "report_json", "report_markdown"]
