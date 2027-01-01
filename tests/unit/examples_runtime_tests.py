"""Observable execution contracts for the published workspace examples.

Copyright (c) 2026 FLEXT Team. All rights reserved.
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import sys
from collections.abc import Mapping
from pathlib import Path

import pytest

import flext_infra
from examples import (
    FlextRootAclProcessingExample,
    FlextRootAdvancedProcessingExample,
    FlextRootCompleteWorkflowExample,
)
from flext_cli import cli
from scripts.hooks.check_changed_projects import FlextRootCheckChangedProjects
from tests import c, m, p, tm, u
from tests.infra import TestsFlextRootTypes


class TestsFlextRootExamplesRuntime:
    """Exercise real example stages through their public entry points."""

    class Tests:
        """Runtime behavior, including a failure path."""

        @staticmethod
        @flext_infra.FlextInfraTestRunner.nodes.mark.parametrize(
            "files",
            [
                (),
                (c.PYPROJECT_FILENAME,),
                (c.PYPROJECT_FILENAME, ".gitmodules", ".gitignore"),
            ],
        )
        def test_changed_project_hook_has_a_no_project_noop(
            files: tuple[str, ...],
        ) -> None:
            """Empty and multiple root-file inputs do not select member checks."""
            tm.that(
                FlextRootCheckChangedProjects.main("unregistered", list(files)),
                eq=c.Cli.EXIT_CODE_SUCCESS,
            )

        @staticmethod
        @pytest.mark.slow
        def test_changed_project_hook_preserves_the_native_gate_rejection(
            capfd: TestsFlextRootTypes.Tests.CapturedOutput,
        ) -> None:
            """Execute the real repeated-project CLI route and retain its exit."""
            root = FlextRootCheckChangedProjects.REPOSITORY_ROOT
            declared = tm.ok(u.Infra.git_submodule_declarations(root))
            projects = tuple(
                sorted((item.path for item in declared), key=Path.as_posix)[:2],
            )
            tm.that(len(projects), eq=2)
            gate = "unregistered_" + "_".join(
                sorted(c.Infra.ALLOWED_GATES),
            )
            native = tm.ok(
                u.Cli.run(
                    [
                        sys.executable,
                        "-m",
                        "flext_infra",
                        "check",
                        "run",
                        "--repository-root",
                        str(root),
                        "--gates",
                        gate,
                        *(
                            item
                            for project in projects
                            for item in ("--projects", project.as_posix())
                        ),
                    ],
                    m.Cli.RunRequest(cwd=root, check=False),
                ),
            )
            tm.that(native.outcome.raw_return_code, ne=c.Cli.EXIT_CODE_SUCCESS)
            tm.that(native.stdout + native.stderr, has="unknown gate")
            files = [
                (project / c.PYPROJECT_FILENAME).as_posix() for project in projects
            ]

            status = FlextRootCheckChangedProjects.main(gate, files)

            tm.that(status, eq=native.outcome.raw_return_code)
            captured = capfd.readouterr()
            tm.that(captured.out + captured.err, has=gate)

        @staticmethod
        def test_hook_failure_boundary_reports_the_native_launch_cause(
            tmp_path: Path,
            capfd: TestsFlextRootTypes.Tests.CapturedOutput,
        ) -> None:
            """The shared CLI boundary exposes a real missing executable failure."""
            missing = tmp_path / "missing-hook-runtime"
            result = u.Cli.run([str(missing)], m.Cli.RunRequest(check=False))
            tm.fail(result)

            status = cli.finalize_result(result)

            tm.that(status, ne=c.Cli.EXIT_CODE_SUCCESS)
            captured = capfd.readouterr()
            tm.that(captured.err, has=tm.not_none(result.error))
            tm.that(captured.err, has=str(missing))

        @staticmethod
        def test_complete_workflow_returns_completed_summary() -> None:
            """The public workflow completes its stages and reports processed items.

            Raises:
                TypeError: If the performance summary is not a mapping.

            """
            result = FlextRootCompleteWorkflowExample.run_example()

            tm.ok(result.success)
            summary = result.unwrap().content
            tm.ok(bool(summary))
            tm.that(summary["workflow_status"], eq=c.Status.COMPLETED)
            total_stages = summary["total_stages"]
            tm.ok(isinstance(total_stages, int) and total_stages > 0)
            tm.that(summary["completed_stages"], eq=total_stages)
            performance = summary["performance_summary"]
            if not isinstance(performance, Mapping):
                message = "performance summary must be a mapping"
                raise TypeError(message)
            processed = performance["total_items_processed"]
            tm.ok(isinstance(processed, int) and processed > 0)
            tm.that(performance["total_items_succeeded"], eq=processed)

        @staticmethod
        def test_complete_workflow_preserves_stage_payloads_and_order() -> None:
            """Every stage consumes its predecessor's output in input order.

            Raises:
                TypeError: If processed items or their scores have invalid shapes.

            """
            items = (
                {"id": "first", "name": "First"},
                {"id": "second", "name": "Second"},
            )
            workflow = FlextRootCompleteWorkflowExample.WorkflowOrchestrator(
                data=items,
                workflow_settings={"max_workers": 2},
            )

            summary = workflow.execute().unwrap().content

            tm.that(summary["workflow_status"], eq=c.Status.COMPLETED)
            processed = summary["processed_items"]
            if not isinstance(processed, list):
                message = "processed items must be a list"
                raise TypeError(message)
            tm.that(len(processed), eq=len(items))
            for original, processed_item in zip(items, processed, strict=True):
                if not isinstance(processed_item, Mapping):
                    message = "processed item must be a mapping"
                    raise TypeError(message)
                tm.that(processed_item["id"], eq=original["id"])
                for flag in (
                    "validated",
                    "processed",
                    "analyzed",
                    "aggregated",
                    "valid",
                ):
                    tm.ok(processed_item[flag] is True)
                tm.ok(isinstance(processed_item["processed_at"], float))
                complexity_score = processed_item["complexity_score"]
                if not isinstance(complexity_score, float):
                    message = "complexity score must be a float"
                    raise TypeError(message)
                tm.ok(complexity_score > 0)
                tm.that(processed_item["final_score"], eq=complexity_score + 1.0)

        @staticmethod
        def test_advanced_pipeline_executes_declared_stages() -> None:
            """Validation, processing and analysis consume the provided item.

            Raises:
                TypeError: If processed_items must be a list; or if processed item must
                    be a mapping; or if analysis must be a mapping.

            """
            item = {"id": "item-1", "name": "Example", "value": "payload"}
            pipeline = FlextRootAdvancedProcessingExample.FlextLdifProcessingPipeline(
                items=(item,),
                stages=("validate", "process", "analyze"),
                max_workers=1,
            )

            result = pipeline.execute()

            tm.ok(result.success)
            values = result.unwrap().data.values
            processed = values["processed_items"]
            tm.ok(isinstance(processed, list))
            if not isinstance(processed, list):
                message = "processed_items must be a list"
                raise TypeError(message)
            tm.that(len(processed), eq=1)
            processed_item = processed[0]
            if not isinstance(processed_item, Mapping):
                message = "processed item must be a mapping"
                raise TypeError(message)
            tm.that(processed_item["id"], eq=item["id"])
            tm.ok(processed_item["processed"] is True)
            analysis = values["analysis"]
            tm.ok(isinstance(analysis, Mapping))
            if not isinstance(analysis, Mapping):
                message = "analysis must be a mapping"
                raise TypeError(message)
            tm.that(analysis["total_processed"], eq=1)

        @staticmethod
        def test_advanced_pipeline_rejects_unknown_stage() -> None:
            """An undeclared stage fails before processing the data."""
            pipeline = FlextRootAdvancedProcessingExample.FlextLdifProcessingPipeline(
                items=({"id": "item-1", "name": "Example"},),
                stages=("missing",),
            )

            result = pipeline.execute()

            tm.ok(result.failure)
            tm.that(result.error, eq="Unknown stage: missing")

        @staticmethod
        def test_acl_pipeline_grants_matching_read_permission(
            ldif_client: p.Ldif.LdifClient,
        ) -> None:
            """A real ACL granting read to anyone evaluates as granted."""
            processor = FlextRootAclProcessingExample(service=ldif_client)
            entry = m.Ldif.Entry(
                domain_events=[],
                dn=m.Ldif.DN(value="cn=sample,dc=example"),
                attributes=m.Ldif.Attributes.model_validate({
                    "attributes": {
                        "aci": [
                            (
                                '(targetattr="*")(version 3.0; acl "test read"; '
                                'allow (read) userdn="ldap:///anyone";)'
                            ),
                        ],
                    },
                }),
            )

            result: p.Result[p.Ldif.AclEvaluationResult] = (
                processor.process_acls_with_pipeline(
                    entry=entry,
                    server_type=c.Ldif.ServerTypes.OUD,
                    required_permissions=m.Ldif.AclPermissions(read=True),
                )
            )

            tm.ok(result.success)
            evaluation = result.unwrap()
            tm.that(evaluation, is_=p.Ldif.AclEvaluationResult)
            tm.ok(evaluation.granted)

        @staticmethod
        def test_acl_pipeline_denies_without_acl_attributes(
            ldif_client: p.Ldif.LdifClient,
        ) -> None:
            """An entry without ACL attributes denies a read requirement."""
            processor = FlextRootAclProcessingExample(service=ldif_client)
            entry = m.Ldif.Entry(
                domain_events=[],
                dn=m.Ldif.DN(value="cn=plain,dc=example"),
                attributes=m.Ldif.Attributes.model_validate({
                    "attributes": {"cn": ["plain"]},
                }),
            )

            result = processor.process_acls_with_pipeline(
                entry=entry,
                server_type=c.Ldif.ServerTypes.OID,
                required_permissions=m.Ldif.AclPermissions(read=True),
            )

            tm.ok(result.success)
            evaluation = result.unwrap()
            tm.fail(evaluation.granted)


__all__: list[str] = ["TestsFlextRootExamplesRuntime"]
