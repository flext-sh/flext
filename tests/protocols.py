"""FLEXT infra test helpers for protocols.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_tests import FlextTestsProtocols
from tests import FlextRootProtocols


class TestsFlextRootProtocols(FlextRootProtocols):
    """Infrastructure test protocols facade — extends flext_infra protocols."""

    class Tests(FlextTestsProtocols.Tests):
        """Test protocols composing shared test + workspace protocol namespaces."""


p = TestsFlextRootProtocols
__all__: list[str] = ["TestsFlextRootProtocols", "p"]
