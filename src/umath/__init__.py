"""Shared-PARG raw syntax boundary over the umath-rs engine; typed language models are not provided."""
from __future__ import annotations
from dataclasses import dataclass
from importlib.resources import files
import json

try:  # the wheel's PyO3 extension over the umath-rs engine
    from . import _umath_native
except ImportError:  # pragma: no cover - a source checkout without a maturin build
    _umath_native = None

from .errors import ParseError, ModelParseError, ModelRuntimeUnavailable
from .preprocessor import preprocess

__version__ = "0.1.0"
DECIMAL_ENTRIES = {".": "dot", ",": "comma", "٫": "arabic"}


def _engine():
    if _umath_native is None:
        raise ModelRuntimeUnavailable(
            "the native extension is missing; install a platform wheel or build with maturin"
        )
    return _umath_native


@dataclass(frozen=True)
class RawParseResult:
    """The engine's raw-tree boundary, not a typed model.

    ``shape`` is the legacy raw tree (slice wires with UTF-8 offsets in
    ``text``, the preprocessed grammar input) the engine finished;
    ``bindings`` preserves the
    names and shape of the authoritative artifact's declared binding
    output. ``label``/``labeled`` are split off the caller input by the
    package's own label preprocessing.
    """
    source: str
    text: str | None
    decimal: str
    entry: str
    shape: object
    bindings: dict
    label: str | None = None
    labeled: bool = False

    @property
    def tree(self):
        """Legacy raw tree values; native JSON object member order is retained."""
        return self.shape


def artifact_info() -> dict:
    """Return packaged source pins without requiring the native engine."""
    return json.loads(files(__package__).joinpath("artifacts/source-pins.json").read_text(encoding="utf-8"))


def _validate(source, decimal):
    if not isinstance(source, str):
        raise TypeError("input must be a str")
    source.encode("utf-8")
    if "\x00" in source:
        raise ValueError("input must not contain NUL")
    if decimal not in DECIMAL_ENTRIES:
        raise ValueError("unsupported decimal marker; expected '.', ',' or '٫'")
    return DECIMAL_ENTRIES[decimal]


def _envelope(source, decimal, text):
    reply = json.loads(_engine().parse_legacy_json(source, decimal))
    # A refusal envelope carries no text; the preprocessed grammar input
    # (the engine's boundary) relocates the position into the caller input.
    if reply.get("ok") is False and isinstance(reply.get("error"), dict):
        raise ParseError(reply["error"], source, text)
    return reply


def parse_raw(source: str, *, decimal: str = ".") -> RawParseResult:
    """Preprocess caller input, then parse at the raw syntax boundary.

    The engine preprocesses internally; the package's own label split must
    agree with the engine's preprocessed text, byte for byte.
    """
    entry = _validate(source, decimal)
    text, label, labeled = preprocess(source)
    if text is None:
        return RawParseResult(source, None, decimal, entry, None, {}, label, labeled)
    reply = _envelope(source, decimal, text)
    if reply.get("text") != text:
        raise ModelRuntimeUnavailable(
            "the engine's preprocessed text disagrees with the package's label preprocessing"
        )
    return RawParseResult(source, reply["text"], decimal, entry,
                          reply["legacy_tree"], reply["bound"], label, labeled)


def parse_legacy_raw(source: str, *, decimal: str = ".") -> RawParseResult:
    """The legacy stage policy's entry point (one engine, one policy now):
    identical to parse_raw."""
    return parse_raw(source, decimal=decimal)


def parse_grammar(text: str, *, decimal: str = ".") -> RawParseResult:
    """Parse already-normalized grammar input through the engine (which
    still preprocesses it; the boundary agrees with the label split)."""
    entry = _validate(text, decimal)
    pre_text, label, labeled = preprocess(text)
    reply = _envelope(text, decimal, pre_text or text)
    if pre_text is not None and reply.get("text") != pre_text:
        raise ModelRuntimeUnavailable(
            "the engine's preprocessed text disagrees with the package's label preprocessing"
        )
    return RawParseResult(text, reply["text"], decimal, entry,
                          reply["legacy_tree"], reply["bound"], label, labeled)


def parse_model_json(source: str, *, decimal: str = ".") -> dict:
    """Return the typed model as a Python dict through the engine's
    portable codec."""
    _validate(source, decimal)
    text, _label, _labeled = preprocess(source)
    reply = json.loads(_engine().parse_model_json(source, decimal))
    if reply.get("ok") is False and isinstance(reply.get("error"), dict):
        error = reply["error"]
        if error.get("category") == "model_error":
            raise ModelParseError(error)
        raise ParseError(error, source, text or source)
    if reply.get("ok") is not True or not isinstance(reply.get("model"), dict):
        raise ModelRuntimeUnavailable("invalid canonical umath model payload")
    return reply["model"]


__all__ = ["parse_legacy_raw", "parse_model_json", "ModelParseError", "ModelRuntimeUnavailable",
           "parse_raw", "parse_grammar", "artifact_info", "RawParseResult",
           "ParseError", "DECIMAL_ENTRIES"]
