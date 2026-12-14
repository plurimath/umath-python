# umath Python

Python runtime for the UnicodeMath grammar: the `umath-rs` engine bound to
CPython through a PyO3 extension module. Python 3.10+.

```python
import umath
result = umath.parse_raw("x+1")
print(result.bindings)
```

Platform wheels carry the compiled extension (`umath._umath_native`); one
wheel per platform serves every Python >= 3.10 through the abi3 stable API.
No native discovery, environment override or external library is involved.
Source builds require Git and a Rust toolchain: `maturin develop` builds and
installs the extension in the active environment.

`parse_raw(source, decimal=".")` splits the label off the caller input,
parses the formula at the raw syntax boundary and returns a
`RawParseResult` with source, engine text, the legacy raw tree, the declared
binding output and the label. The engine preprocesses internally (label
split and entity encoding); the package's own label preprocessing must agree
with the engine's preprocessed text byte for byte. Slice leaves retain
`{offset,length,line,column,value}` wires; offsets are UTF-8 bytes and
lengths count Unicode characters in the preprocessed grammar input.
`parse_grammar(text, decimal=".")` names the already-normalized entry point
and `parse_legacy_raw(source, decimal=".")` the legacy stage policy's — one
engine, one policy now, so the three answer the same. Decimal markers `.`,
`,` and `٫` select the shared grammar entry. `ParseError` carries `.error`,
the engine's refusal envelope: `.byte_offset`/`.char_offset` locate the
failure in the caller input (relocated through the package's SourceMap, the
stage Ruby SourceMap's port) and `.grammar_byte_offset`/
`.grammar_char_offset` in `.grammar_input`, the preprocessed text. The engine
reports the Ruby producer's position. Invalid arguments raise
`TypeError`/`ValueError`; a source checkout without a maturin build raises
`ModelRuntimeUnavailable`.

This is the raw syntax boundary. There is no `parse` alias claiming Ruby's
typed model contract, model construction, serializer, or writer parity.
`artifact_info()` records exact upstream source and engine pins.

The engine's JSON wire retains list order, slice metadata and the raw tree's
object member order; Ruby Hash insertion order beyond that cannot be
recovered from any JSON wire.

## Canonical model JSON

`umath.parse_model_json(source, decimal=".")` returns a Python dict
containing the JSON emitted by the pinned engine's generated LutaML codecs —
the same portable model the Ruby gem serves.

`ModelParseError.error` preserves the native error payload. This is portable
model JSON, not generated Python classes. The upstream serializer's
empty/nil omission policy is retained; lossless or idempotent model
serialization is not claimed.

## Verification

`ci.yml` builds the extension in place on Linux, macOS and Windows (Python
3.10 and 3.12) and runs the suite; `wheels.yml` builds one release wheel per
platform from the engine revision pinned in `native/Cargo.toml`, smokes the
installed wheel on the platform that built it (inside the musllinux container
for the musl tier), and uploads it as an artifact. Publishing to PyPI is the
separate, owner-gated `publish.yml` (trusted publishing).

```sh
python -m pip install maturin pytest
python -m maturin develop
python -m pytest tests -q
```

The pinned fixtures (`tests/raw-cases.json`, `tests/legacy-cases.json`,
`tests/model-cases.json`, `tests/fixtures/`) are upstream producer output;
their origins are recorded in `tests/fixtures-provenance.json`.
