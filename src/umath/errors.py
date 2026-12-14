"""Rejections raised on purpose, and the unavailable-extension guard."""
from .source_map import caller_position


def char_at(text, byte_offset):
    """The character offset of a UTF-8 byte offset in +text+ (None stays None)."""
    if byte_offset is None:
        return None
    return len(text.encode("utf-8")[:byte_offset].decode("utf-8", errors="replace"))


class ParseError(Exception):
    """The engine refused the input.

    ``error`` is the engine's refusal envelope; its offsets address the
    preprocessed grammar input (the entity-encoded text after the label
    split). ``grammar_byte_offset``/``grammar_char_offset`` keep that
    position; ``byte_offset``/``char_offset`` relocate it into the caller's
    input through the package's SourceMap (the stage Ruby SourceMap's
    port). The engine reports the Ruby producer's position.
    """

    def __init__(self, error, source, text):
        self.error = error
        self.input = source
        self.grammar_input = text
        self.grammar_byte_offset = error.get("byte_offset")
        self.grammar_char_offset = char_at(text, self.grammar_byte_offset)
        self.char_offset, self.byte_offset = caller_position(source, text, self.grammar_char_offset)
        where = (f"at character {self.char_offset} (byte {self.byte_offset})"
                 if self.char_offset is not None else "at an unmapped position")
        self.args = (f"input rejected {where}; grammar byte {self.grammar_byte_offset}: "
                     f"{error.get('message', '')}",)


class ModelParseError(ValueError):
    """The engine rejected the model parse; ``error`` retains its payload."""

    def __init__(self, error):
        self.error = error
        super().__init__(str(error.get("message", "canonical model parse rejected")))


class ModelRuntimeUnavailable(RuntimeError):
    """The native extension could not be loaded (a source checkout without a
    maturin build); platform wheels always carry it."""
