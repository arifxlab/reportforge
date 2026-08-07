from pathlib import Path

from app.reports.pdf_generator import PDFReportGenerator


def main():
    generator = PDFReportGenerator(
        "storage/reports"
    )

    report_data = {
        "total_revenue": "8665.00",
        "total_orders": 13,
        "total_customers": 8,
    }

    pdf_path = generator.generate(
        report_data
    )

    print("PDF generated:")
    print(pdf_path)

    print(
        "Exists:",
        Path(pdf_path).exists(),
    )


if __name__ == "__main__":
    main()