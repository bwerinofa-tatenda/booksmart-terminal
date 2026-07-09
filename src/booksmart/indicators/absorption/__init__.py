"""Absorption indicator package."""

from .config import AbsorptionConfig, FlowAbsorptionConfig
from .detector import AbsorptionDetector
from .flow_absorption import FlowAbsorptionDetector

__all__ = [
    "AbsorptionConfig",
    "AbsorptionDetector",
    "FlowAbsorptionConfig",
    "FlowAbsorptionDetector",
]
