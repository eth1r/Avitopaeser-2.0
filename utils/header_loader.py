import importlib.util
import os
from types import ModuleType
from typing import Dict, Any


def _load_module_from_path(module_path: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location("custom_headers", module_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module from path: {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_custom_headers(project_root: str | None = None) -> Dict[str, Any]:
    """
    Load CUSTOM_HEADERS from services/headers (2).py safely via importlib.
    """
    root = project_root or os.getcwd()
    headers_py = os.path.join(root, "services", "headers (2).py")
    if not os.path.exists(headers_py):
        raise FileNotFoundError(f"Headers file not found: {headers_py}")
    module = _load_module_from_path(headers_py)
    if not hasattr(module, "CUSTOM_HEADERS"):
        raise AttributeError("CUSTOM_HEADERS not defined in headers (2).py")
    headers = getattr(module, "CUSTOM_HEADERS")
    if not isinstance(headers, dict):
        raise TypeError("CUSTOM_HEADERS must be a dict")
    return headers.copy()



