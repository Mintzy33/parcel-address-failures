from __future__ import annotations

import importlib
import importlib.util
import inspect
from pathlib import Path

from parcel_address_failures.adapters.naive_string_normalizer import NaiveStringNormalizer
from parcel_address_failures.types import AddressAdapter


def _coerce_adapter(candidate: object) -> AddressAdapter:
    if inspect.isclass(candidate):
        candidate = candidate()
    elif callable(candidate) and not hasattr(candidate, "resolve"):
        candidate = candidate()
    if not hasattr(candidate, "name") or not hasattr(candidate, "resolve"):
        raise TypeError("Adapter must expose name and resolve()")
    return candidate  # type: ignore[return-value]


def load_adapter(spec: str | None) -> AddressAdapter:
    if spec is None or spec in {"naive", "naive-string-normalizer"}:
        return NaiveStringNormalizer()

    if spec.endswith(".py") or "/" in spec or "\\" in spec:
        path = Path(spec).expanduser().resolve()
        module_name = f"parcel_address_failures_custom_{path.stem}"
        loader = importlib.util.spec_from_file_location(module_name, path)
        if loader is None or loader.loader is None:
            raise ImportError(f"Could not load adapter from {path}")
        module = importlib.util.module_from_spec(loader)
        loader.loader.exec_module(module)
        exported = getattr(module, "Adapter", None) or getattr(module, "adapter", None)
        if exported is None:
            raise TypeError(f"{path} must define Adapter or adapter")
        return _coerce_adapter(exported)

    if ":" not in spec:
        raise ValueError(
            "Adapter spec must be 'naive', a .py path, or 'module.path:Attribute'"
        )
    module_name, attr_name = spec.split(":", 1)
    module = importlib.import_module(module_name)
    return _coerce_adapter(getattr(module, attr_name))
