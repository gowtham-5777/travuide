"""Application-specific exception hierarchy."""


class TravuideError(Exception):
    """Base exception for Travuide backend errors."""

    def __init__(
        self,
        message: str,
        *,
        code: str = "travuide_error",
        suggestions: list[str] | None = None,
    ) -> None:
        self.message = message
        self.code = code
        self.suggestions = suggestions or []
        super().__init__(message)


class NoAttractionsError(TravuideError):
    """Raised when no attractions can be found for a destination."""

    def __init__(self, destination: str, suggestions: list[str] | None = None) -> None:
        super().__init__(
            f"No attractions found for {destination}",
            code="NO_ATTRACTIONS",
            suggestions=suggestions,
        )
        self.destination = destination


class PipelineNotReadyError(TravuideError):
    """Raised when a pipeline stage is not yet implemented."""

    def __init__(self, stage: str) -> None:
        super().__init__(
            f"Pipeline stage '{stage}' is not yet implemented.",
            code="pipeline_not_ready",
        )
        self.stage = stage


class ExternalServiceError(TravuideError):
    """Raised when an external API call fails."""

    def __init__(self, service: str, message: str) -> None:
        super().__init__(f"{service}: {message}", code="external_service_error")
        self.service = service
