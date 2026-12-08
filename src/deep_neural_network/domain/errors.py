"""Domain exception hierarchy with zero external dependencies."""

from __future__ import annotations


class DomainError(Exception):
    """Base error for all domain and application rule violations."""


class ValidationError(DomainError):
    """Raised when configuration parameters or inputs violate invariants."""


class DatasetError(DomainError):
    """Raised when dataset loading, decoding, or caching fails."""


class ProtocolSamplingError(DomainError):
    """Raised when dataset subjects/images cannot satisfy the sampling protocol."""


class ModelNotTrainedError(DomainError):
    """Raised when inference or serialization is requested before fitting."""


class ArtifactIntegrityError(DomainError):
    """Raised when persisted model/preprocessor artifacts fail SHA-256 or schema checks."""


class TaskNotActiveError(DomainError):
    """Raised when attempting to instantiate an engine for a reserved future-phase task."""
