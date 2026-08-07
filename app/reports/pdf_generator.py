from pathlib import Path
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
)
from reportlab.lib.styles import getSampleStyleSheet


class PDFReportGenerator:
    """Generate PDF reports from report data."""

    def __init__(self, output_directory: str) -> None:
        self.output_directory = Path(output_directory)

        self.output_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    def generate(
        self,
        report_data: dict,
    ) -> Path:
        timestamp = datetime.utcnow().strftime(
            "%Y%m%d_%H%M%S"
        )

        filename = f"report_{timestamp}.pdf"

        file_path = (
            self.output_directory / filename
        )

        document = SimpleDocTemplate(
            str(file_path),
            pagesize=letter,
        )

        styles = getSampleStyleSheet()

        content = []

        content.append(
            Paragraph(
                "ReportForge Report",
                styles["Title"],
            )
        )

        content.append(
            Spacer(1, 20)
        )

        content.append(
            Paragraph(
                f"Total Revenue: {report_data['total_revenue']}",
                styles["Normal"],
            )
        )

        content.append(
            Paragraph(
                f"Total Orders: {report_data['total_orders']}",
                styles["Normal"],
            )
        )

        content.append(
            Paragraph(
                f"Total Customers: {report_data['total_customers']}",
                styles["Normal"],
            )
        )

        document.build(content)

        return file_path