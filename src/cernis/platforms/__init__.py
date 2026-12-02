"""Platforms: recognizing the site a page is on (Session 11, ``docs/PLATFORMS.md``)."""

from cernis.platforms.base import PageSignals, Platform, PlatformMatch, Signal, page_signals
from cernis.platforms.registry import Platforms, Resolution, load_platforms

__all__ = [
    "PageSignals",
    "Platform",
    "PlatformMatch",
    "Platforms",
    "Resolution",
    "Signal",
    "load_platforms",
    "page_signals",
]
