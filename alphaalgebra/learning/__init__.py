"""Experimental learning components for AlphaAlgebra.

Learning components may guide search, but they never establish mathematical
validity. Symbolic candidate generation and independent verification remain
separate authorities.
"""

from .network import MLP

__all__ = ["MLP"]
