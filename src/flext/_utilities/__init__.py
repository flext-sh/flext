# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext. Utilities package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext._utilities.base import FlextRootUtilitiesBase
    from flext._utilities.config import FlextRootUtilitiesConfig


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextRootUtilitiesBase": ".base",
    "FlextRootUtilitiesConfig": ".config",
}
__all__ = ("FlextRootUtilitiesBase", "FlextRootUtilitiesConfig")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
