# AUTO-GENERATED FILE — Regenerate with: make check
"""Tests.unit package.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from flext_core.lazy import install_lazy_exports

if TYPE_CHECKING:
    from tests.unit.docker_quality_mock_tests import (
        TestsFlextRootDockerQualityDockerfiles,
    )
    from tests.unit.examples_runtime_tests import TestsFlextRootExamplesRuntime
    from tests.unit.infra_models_tests import TestsFlextRootInfraModels
    from tests.unit.release_packaging_tests import TestsFlextRootReleasePackaging


_LAZY_IMPORTS: dict[str, str | tuple[str, str]] = {
    "TestsFlextRootDockerQualityDockerfiles": ".docker_quality_mock_tests",
    "TestsFlextRootExamplesRuntime": ".examples_runtime_tests",
    "TestsFlextRootInfraModels": ".infra_models_tests",
    "TestsFlextRootReleasePackaging": ".release_packaging_tests",
}
__all__ = (
    "TestsFlextRootDockerQualityDockerfiles",
    "TestsFlextRootExamplesRuntime",
    "TestsFlextRootInfraModels",
    "TestsFlextRootReleasePackaging",
)

install_lazy_exports(__name__, globals(), _LAZY_IMPORTS)
