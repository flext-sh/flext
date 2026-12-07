# FLEXT Examples

<!-- TOC START -->

- [Key Features](#key-features)
  - [Examples Overview](#examples-overview)
  - 1. ACL Processing Example (`acl_processing_example.py`)
  - 2. Advanced Processing Example (`advanced_processing_example.py`)
  - 3. Complete Workflow Example (`complete_workflow_example.py`)
- [Architecture Patterns Demonstrated](#architecture-patterns-demonstrated)
  - [Railway Pattern](#railway-pattern)
  - [Parallel Processing](#parallel-processing)
  - [Type Safety](#type-safety)
  - [Enterprise Features](#enterprise-features)
- [Installation](#installation)
- [Usage](#usage)
  - [Usage Examples](#usage-examples)
  - [Basic ACL Processing](#basic-acl-processing)
  - [Advanced Processing Pipeline](#advanced-processing-pipeline)
  - [Complete Workflow](#complete-workflow)
- [Performance Characteristics](#performance-characteristics)
  - [Parallel Processing](#parallel-processing)
  - [Railway Pattern](#railway-pattern)
  - [Type Safety](#type-safety)
- [Integration with FLEXT Ecosystem](#integration-with-flext-ecosystem)
- [Contributing](#contributing)
- [License](#license)

<!-- TOC END -->

[![Python 3.13+](https://img.shields.io/badge/python-3.13+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: Ruff](https://img.shields.io/badge/code%20style-Ruff-D7FF64.svg)](https://github.com/astral-sh/ruff)

Executable examples of ACL evaluation, staged data processing, and workflow metrics
in the FLEXT alpha workspace.

**Reviewed**: 2026-12-07 | **Version**: 0.12.0  
**Author**: Marlon Costa <marlon.costa@datacosmos.com.br> — Datacosmos

Part of the [FLEXT](https://github.com/flext-sh/flext) ecosystem.

## Key Features

### Examples Overview

### 1. ACL Processing Example (`acl_processing_example.py`)

### ACL Processing through flext-ldif

The example injects the public LDIF client and composes its ACL extraction and
permission evaluation operations. `flext-ldif` owns the LDAP entry, ACL, permission,
server and result contracts.

**Key Features:**

- Constructor-injected LDIF client
- Native LDIF entry and ACL models
- Native `Result` failure propagation

### 2. Advanced Processing Example (`advanced_processing_example.py`)

### Advanced Processing with Current APIs

Demonstrates the declared validation, processing, and analysis stages:

- **Parallel Processing**: The `process` stage uses `ThreadPoolExecutor`.
- **Batch Processing**: Inputs, validation results, and processed items stay in memory.
- **Integrated Pipeline**: Stages run in the declared order. Validation and analysis
  visit items sequentially.
- **Railway Pattern**: Explicit failed results stop the pipeline. Worker exceptions
  propagate to the caller.
- **Performance Analytics**: Reports elapsed time, counts, and illustrative scores.

**Key Features:**

- Explicit worker count for the processing stage
- Per-item validation of `id` and `name`, with violations and warnings
- Analysis of field counts and validation results
- Processing output collected in completion order
- Validation results retained alongside the processed data

Invalid-item flags are reported. They do not filter or reject those items by themselves.

### 3. Complete Workflow Example (`complete_workflow_example.py`)

### Complete Workflow Integration

Runs validation, processing, analysis, and aggregation in sequence:

- **Stage Composition**: Each stage consumes the items produced by its predecessor.
- **Parallel Processing**: Each stage processes items concurrently and completes
  before the next stage starts.
- **Ordered Results**: The final `processed_items` retain input order.
- **Configuration**: Construct `WorkflowOrchestrator` with explicit data and settings.
- **Validation**: Records whether both `id` and `name` are truthy.

**Key Features:**

- Explicit workflow construction and execution through `execute()`
- Worker count, workflow identifier, and correlation metadata
- Aggregate timing metrics, counts, and an aggregated performance summary
- Processed items exposed alongside the existing summary fields

Automatic source detection and dynamic builders are not implemented. The
`auto_execute` flag does not invoke execution. The parallel-mode flag and
`strict_mode` are recorded as metadata; they do not select execution or rejection
policies.
Scores and fixed per-stage delays are demonstration logic.

## Architecture Patterns Demonstrated

### Railway Pattern

Public execution methods use FLEXT result contracts:

- Explicit failed results stop the composed pipeline
- ACL extraction and evaluation compose through `flat_map`
- `unwrap()` and worker exceptions remain visible to callers
- No global exception recovery or retry policy is implemented

### Parallel Processing

Concurrency follows each example's implementation:

- The advanced pipeline parallelizes processing; validation and analysis are serial
- The complete workflow parallelizes items within each of its sequential stages
- Worker counts are explicit
- Inputs and intermediate outputs stay in memory; there is no streaming mode

### Type Safety

The examples use the workspace's typed contracts:

- `from __future__ import annotations` for postponed annotations
- Typed mappings and sequences from `collections.abc`
- Pydantic models for input and result shapes
- Public protocols for the injected LDIF client

### Enterprise Features

These examples illustrate integration concerns in an alpha workspace:

- Explicit processing settings
- Elapsed-time and item-count metrics
- Workflow and correlation identifiers
- Context cleanup through `finally`

Production readiness, distributed tracing, and external monitoring integration are
not established by these examples.

## Installation

From the repository root, provision the declared workspace and locked environment:

```bash
make setup
```

Use that environment for the imports below. Validate the checkout through the
standard repository commands:

```bash
make check
make tests
```

Public API regression coverage is in
[`tests/unit/examples_runtime_tests.py`](../tests/unit/examples_runtime_tests.py).

## Usage

### Usage Examples

### Basic ACL Processing

```python
from examples import FlextRootAclProcessingExample
from flext_ldif import c, ldif, m

client = ldif()
content = (
    "dn: cn=test,dc=example,dc=com\n"
    "objectClass: person\n"
    "cn: test\n"
    "sn: Example\n"
    'aci: (target="ldap:///cn=test,dc=example,dc=com")'
    '(targetattr="*")(version 3.0; acl "Allow read"; '
    'allow (read) userdn="ldap:///anyone";)\n'
)
entry = client.parse_ldif(content).unwrap().entries[0]
result = FlextRootAclProcessingExample(service=client).process_acls_with_pipeline(
    entry=entry,
    server_type=c.Ldif.ServerTypes.OUD,
    required_permissions=m.Ldif.AclPermissions(read=True),
)
print(result.unwrap().granted)
```

### Advanced Processing Pipeline

```python
from examples import FlextRootAdvancedProcessingExample

# Build the real validation, processing, and analysis stages
pipeline = FlextRootAdvancedProcessingExample.FlextLdifProcessingPipeline(
    items=[{"id": "item_1", "name": "Sample", "value": "Data"}],
    stages=("validate", "process", "analyze"),
    max_workers=4,
)
result = pipeline.execute()
```

### Complete Workflow

```python
from examples import FlextRootCompleteWorkflowExample

workflow = FlextRootCompleteWorkflowExample.WorkflowOrchestrator(
    data=({"id": "item_1", "name": "Sample", "value": "Data"},),
    workflow_settings={
        "workflow_id": "enterprise_workflow",
        "max_workers": 4,
    },
)
summary = workflow.execute().unwrap().content
processed_items = summary["processed_items"]
```

## Performance Characteristics

### Parallel Processing

- **Scalability**: Worker threads provide concurrency; no scaling benchmark is included
- **Memory use**: Inputs and outputs are materialized; memory grows with the batch
- **Worker sizing**: `max_workers` is explicit, with no automatic workload tuning

### Railway Pattern

- **Failure handling**: Explicit failed results stop execution; exceptions propagate
- **Debugging**: Validation results and workflow metadata remain available
- **Metrics**: Counts and elapsed times describe this demonstration workload

### Type Safety

- **IDE support**: Public annotations expose model and result contracts
- **Runtime checks**: Pydantic validates model shapes; business rules remain explicit
- **Maintainability**: Public API tests cover observable pipeline behavior

## Integration with FLEXT Ecosystem

These examples use the following FLEXT contracts:

- **FLEXT-LDIF**: LDAP entry parsing and ACL extraction/evaluation
- **FLEXT-Core**: Model, type, and utility contracts
- **FLEXT result contract**: Typed success/failure composition through Core

## Contributing

We welcome contributions! Please see our Contributing Guide for details.

## License

This project is licensed under the MIT License - see the [LICENSE](../LICENSE) file for
details.
