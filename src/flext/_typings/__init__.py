# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext. Typings package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext._typings.base import FlextRootTypingsBase
    from flext._typings.config import FlextRootTypingsConfig


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextRootTypingsBase": ".base",
    "FlextRootTypingsConfig": ".config",
}
__all__ = ("FlextRootTypingsBase", "FlextRootTypingsConfig")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
