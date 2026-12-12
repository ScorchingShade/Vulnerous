"""Vulnerous module system - contributors can add modules dedicated to certain tasks."""

import importlib
import os
import sys
from types import ModuleType

# Resolve the modules directory relative to this file's parent (the project root)
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
MODULES_DIR = os.path.join(_PROJECT_ROOT, "modules")
_registered_modules: dict = {}


def discover_modules():
    """Discover and register all modules in the modules/ directory."""
    global _registered_modules
    _registered_modules = {}
    if not os.path.isdir(MODULES_DIR):
        return _registered_modules
    for filename in sorted(os.listdir(MODULES_DIR)):
        if filename.endswith(".py") and filename != "__init__.py":
            module_name = filename[:-3]
            try:
                module = importlib.import_module(f"modules.{module_name}")
                if hasattr(module, "get_info"):
                    info = module.get_info()
                    _registered_modules[module_name] = {
                        "name": info.get("name", module_name),
                        "description": info.get("description", ""),
                        "category": info.get("category", "other"),
                        "module": module,
                    }
            except Exception as e:
                pass
    return _registered_modules


def get_modules():
    """Return the registered modules dict."""
    return _registered_modules


def reload_modules():
    """Force re-discovery of modules (useful during development)."""
    global _registered_modules
    _registered_modules = {}
    return discover_modules()