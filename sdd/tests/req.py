"""Requirement ids on tests: the traceability report (NFR-05) is generated from them."""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)


def covers(*ids):
    """mark a test with the requirements it proves"""
    def mark(fn):
        fn.covers = ids
        return fn
    return mark
