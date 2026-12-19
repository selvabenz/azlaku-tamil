"""Glyph definitions.  Importing this package registers every glyph."""
import importlib

for _mod in ("common", "tamil", "tamil_ligatures", "latin"):
    try:
        importlib.import_module("." + _mod, __name__)
    except ModuleNotFoundError as exc:  # a module may not exist yet during development
        if _mod not in str(exc):
            raise
