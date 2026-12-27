# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from flext import (
        FlextRootCli,
        FlextRootConfig,
        FlextRootConstants,
        FlextRootModels,
        FlextRootProtocols,
        FlextRootSettings,
        FlextRootTypes,
        FlextRootUtilities,
        config,
        d,
        h,
        main,
        r,
        settings,
        x,
    )
    from flext_oracle_wms import e
    from flext_tests import api, td, tf, tk, tm
    from tests.base import TestsFlextRootServiceBase, s
    from tests.constants import TestsFlextRootConstants, c
    from tests.models import TestsFlextRootModels, m
    from tests.protocols import TestsFlextRootProtocols, p
    from tests.typings import TestsFlextRootTypes, t
    from tests.utilities import TestsFlextRootUtilities, u


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "FlextRootCli": "flext",
    "FlextRootConfig": "flext",
    "FlextRootConstants": "flext",
    "FlextRootModels": "flext",
    "FlextRootProtocols": "flext",
    "FlextRootSettings": "flext",
    "FlextRootTypes": "flext",
    "FlextRootUtilities": "flext",
    "TestsFlextRootConstants": ".constants",
    "TestsFlextRootModels": ".models",
    "TestsFlextRootProtocols": ".protocols",
    "TestsFlextRootServiceBase": ".base",
    "TestsFlextRootTypes": ".typings",
    "TestsFlextRootUtilities": ".utilities",
    "api": "flext_tests",
    "c": ".constants",
    "config": "flext",
    "d": "flext",
    "e": "flext_oracle_wms",
    "h": "flext",
    "m": ".models",
    "main": "flext",
    "p": ".protocols",
    "r": "flext",
    "s": ".base",
    "settings": "flext",
    "t": ".typings",
    "td": "flext_tests",
    "tf": "flext_tests",
    "tk": "flext_tests",
    "tm": "flext_tests",
    "u": ".utilities",
    "x": "flext",
}
__all__ = (
    "FlextRootCli",
    "FlextRootConfig",
    "FlextRootConstants",
    "FlextRootModels",
    "FlextRootProtocols",
    "FlextRootSettings",
    "FlextRootTypes",
    "FlextRootUtilities",
    "TestsFlextRootConstants",
    "TestsFlextRootModels",
    "TestsFlextRootProtocols",
    "TestsFlextRootServiceBase",
    "TestsFlextRootTypes",
    "TestsFlextRootUtilities",
    "api",
    "c",
    "config",
    "d",
    "e",
    "h",
    "m",
    "main",
    "p",
    "r",
    "s",
    "settings",
    "t",
    "td",
    "tf",
    "tk",
    "tm",
    "u",
    "x",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
