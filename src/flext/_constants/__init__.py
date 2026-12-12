# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext. Constants package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext._constants.base import FlextRootConstantsBase
    from flext._constants.config import FlextRootConstantsConfig


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextRootConstantsBase": ".base",
    "FlextRootConstantsConfig": ".config",
}
__all__ = ("FlextRootConstantsBase", "FlextRootConstantsConfig")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
