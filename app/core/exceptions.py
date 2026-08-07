class ReportGenerationError(Exception):
    """Raised when report generation fails."""

    pass


class InvalidReportPeriodError(ValueError):
    """Raised when the requested report period is invalid."""

    def __init__(self) -> None:
        super().__init__(
            "start_date must be earlier than end_date"
        )