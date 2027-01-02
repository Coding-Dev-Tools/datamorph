"""DataMorph package - batch format converter with format-dependent memory use."""

from importlib.metadata import PackageNotFoundError, version

from .converters import (
    ConversionResult,
    ValidationResult,
    convert,
    convert_batch,
    detect_format,
    supported_formats,
    validate,
)

try:
    __version__ = version("datamorph-cli")
except PackageNotFoundError:
    # A source-only import has no installed distribution metadata.
    __version__ = "0+unknown"

__all__ = [
    "__version__",
    "convert",
    "convert_batch",
    "validate",
    "detect_format",
    "supported_formats",
    "ConversionResult",
    "ValidationResult",
]
