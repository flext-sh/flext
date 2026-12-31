# AUTO-GENERATED FILE — Regenerate with: make check
"""Flext. Protocols package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext._protocols.base import FlextRootProtocolsBase
    from flext._protocols.config import FlextRootProtocolsConfig
    from flext._protocols.generated_models_value import (
        FlextModelsRootProtocolsGeneratedValue,
    )


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextModelsRootProtocolsGeneratedValue": ".generated_models_value",
    "FlextRootProtocolsBase": ".base",
    "FlextRootProtocolsConfig": ".config",
}
__all__ = (
    "FlextModelsRootProtocolsGeneratedValue",
    "FlextRootProtocolsBase",
    "FlextRootProtocolsConfig",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
