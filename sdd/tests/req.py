"""Requirement ids on tests: the traceability report (NFR-05) is generated from them."""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)


def covers(*ids, missing=None):
    """mark a test with the requirements it proves; missing: {id: what of its acceptance nothing checks yet}"""
    def mark(fn):
        fn.covers = ids
        fn.missing = missing or {}
        return fn
    return mark
