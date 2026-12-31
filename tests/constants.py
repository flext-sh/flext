"""FLEXT infra test helpers for constants.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from flext_tests import FlextTestsConstants
from tests import FlextRootConstants


class TestsFlextRootConstants(FlextRootConstants):
    """Infrastructure test constants facade — extends flext_infra constants."""

    class Tests(FlextTestsConstants.Tests):
        """Test infrastructure constants composing shared test + workspace parts."""


c = TestsFlextRootConstants
__all__: list[str] = ["TestsFlextRootConstants", "c"]
