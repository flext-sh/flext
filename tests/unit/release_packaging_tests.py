"""Release packaging contracts for the standalone workspace manager.

Copyright (c) 2025 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import importlib.metadata
from collections.abc import Mapping
from importlib.resources import files
from pathlib import Path

from tests import c, t, tm, u


class TestsFlextRootReleasePackaging:
    """Release packaging contracts for the root workspace manager."""

    class Tests:
        """Test suite container for release packaging assertions."""

        @staticmethod
        def _section_of(payload: t.JsonMapping, *keys: str) -> t.JsonMapping:
            """Narrow a nested config section through runtime type checks.

            Returns:
                The resulting ``t.JsonMapping``.

            Raises:
                TypeError: If expected final section to be a mapping; or if expected
                    mapping at key.

            """
            node: t.JsonMapping = dict(payload)
            for key in keys:
                section = node[key]
                if not isinstance(section, Mapping):
                    msg = f"expected mapping at key {key!r}"
                    raise TypeError(msg)
                node = section
            return node

        @staticmethod
        def test_cli_config_is_available_from_installed_package() -> None:
            """The CLI runtime owner must carry its declarative configuration."""
            config_file = files("flext_cli") / "config" / "cli.yaml"

            tm.ok(config_file.is_file())

        def test_workspace_distributions_are_installed(self) -> None:
            """Every local project probed by release must have installed metadata."""
            repository_root = Path(__file__).resolve().parents[2]
            loaded = u.config_load(repository_root / c.PYPROJECT_FILENAME)
            tm.fail(loaded.failure)
            sources = self._section_of(loaded.unwrap(), "tool", "uv", "sources")
            members = {
                name
                for name, source in sources.items()
                if isinstance(source, Mapping) and source.get("editable") is True
            }
            tm.ok(bool(members))
            for name in sorted(members):
                tm.ok(bool(importlib.metadata.version(name)))

        def test_workspace_console_scripts_are_registered(self) -> None:
            """Installed console scripts equal the pyproject declaration.

            Raises:
                TypeError: If pyproject project.scripts is not a table.

            """
            repository_root = Path(__file__).resolve().parents[2]
            loaded = u.config_load(repository_root / c.PYPROJECT_FILENAME)
            tm.fail(loaded.failure)
            project = self._section_of(loaded.unwrap(), "project")
            declared = project.get("scripts", {})
            if not isinstance(declared, Mapping):
                msg = "pyproject project.scripts must be a table"
                raise TypeError(msg)
            installed = {
                entry_point.name
                for entry_point in importlib.metadata.distribution("flext").entry_points
                if entry_point.group == "console_scripts"
            }

            tm.that(installed, eq=set(declared))

        def test_installed_version_matches_version_owner(self) -> None:
            """Runtime metadata and the version SSOT must never diverge.

            Raises:
                TypeError: If pyproject project.version must be a string.

            """
            repository_root = Path(__file__).resolve().parents[2]
            loaded = u.config_load(repository_root / c.PYPROJECT_FILENAME)
            tm.fail(loaded.failure)
            project = self._section_of(loaded.unwrap(), "project")
            version = project["version"]
            if not isinstance(version, str):
                msg = "pyproject project.version must be a string"
                raise TypeError(msg)
            tm.that(importlib.metadata.version("flext"), eq=version)


__all__: list[str] = ["TestsFlextRootReleasePackaging"]
