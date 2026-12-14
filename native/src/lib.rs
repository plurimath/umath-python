//! The CPython extension: `_umath_native` delegates to the engine's PyO3
//! transport, the way the umath gem's extension delegates to the magnus
//! tier. Parse semantics stay in the engine; this crate only names the
//! module the wheel imports.

use pyo3::prelude::*;

#[pymodule]
fn _umath_native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    umath::python::init(module)
}
