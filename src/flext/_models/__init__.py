# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext. Models package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext._models.base import FlextModelsRootBase
    from flext._models.config import FlextModelsRootConfig


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextModelsRootBase": ".base",
    "FlextModelsRootConfig": ".config",
}
__all__ = ("FlextModelsRootBase", "FlextModelsRootConfig")

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
