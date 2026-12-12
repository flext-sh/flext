# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext. Config package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext._config.base import FlextRootConfigBase
    from flext._config.config import FlextRootConfigConfig


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextRootConfigBase": ".base",
    "FlextRootConfigConfig": ".config",
}
__all__ = ("FlextRootConfigBase", "FlextRootConfigConfig")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
