"""Exosoma — tiny shared logger + registry.

Keeps logging out of the type definitions so core stays dependency-free and
testable. A future mesh/node registry would extend this file.
"""
import logging

LOGGER = logging.getLogger("exosoma")
if not LOGGER.handlers:
    _h = logging.StreamHandler()
    _h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
    LOGGER.addHandler(_h)
LOGGER.setLevel(logging.INFO)
