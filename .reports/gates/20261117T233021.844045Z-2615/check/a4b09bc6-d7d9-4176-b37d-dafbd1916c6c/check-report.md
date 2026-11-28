# Workspace Check Report

Generated: 2026-11-17 23:31:38 UTC
Check phase: primary
Execution: COMPLETE
Projects reached: 32/32

## Summary

| Project | Status | Findings |
| --- |---:|---:|
| flext-wip-flext-cldup | PASS | 0 |
| flext-api | PASS | 0 |
| flext-auth | PASS | 0 |
| flext-cli | PASS | 0 |
| flext-core | FAIL | 2 |
| flext-db-oracle | PASS | 0 |
| flext-dbt-ldap | PASS | 0 |
| flext-dbt-ldif | PASS | 0 |
| flext-dbt-oracle | PASS | 0 |
| flext-dbt-oracle-wms | PASS | 0 |
| flext-grpc | PASS | 0 |
| flext-infra | PASS | 0 |
| flext-ldap | PASS | 0 |
| flext-ldif | PASS | 0 |
| flext-meltano | PASS | 0 |
| flext-observability | PASS | 0 |
| flext-oracle-oic | PASS | 0 |
| flext-oracle-wms | PASS | 0 |
| flext-plugin | FAIL | 8 |
| flext-quality | PASS | 0 |
| flext-tap-ldap | PASS | 0 |
| flext-tap-ldif | PASS | 0 |
| flext-tap-oracle | PASS | 0 |
| flext-tap-oracle-oic | PASS | 0 |
| flext-tap-oracle-wms | PASS | 0 |
| flext-target-ldap | PASS | 0 |
| flext-target-ldif | PASS | 0 |
| flext-target-oracle | PASS | 0 |
| flext-target-oracle-oic | PASS | 0 |
| flext-target-oracle-wms | PASS | 0 |
| flext-tests | PASS | 0 |
| flext-web | PASS | 0 |

## Details

### flext-wip-flext-cldup
Root: `/home/marlonsc/flext-wip-flext-cldup`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/pyrefly.raw.log)

### flext-api
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-api`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-api/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-api/pyrefly.raw.log)

### flext-auth
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-auth`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-auth/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-auth/pyrefly.raw.log)

### flext-cli
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-cli`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-cli/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-cli/pyrefly.raw.log)

### flext-core
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-core`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-core/lint.raw.log)
- pyrefly: FAIL (2 issues)
  - tests/unit/test_lazy_members.py:386:43 [redundant-cast] Redundant cast: `type[Any]` is the same type as `type[Any]`
  - tests/unit/test_lazy_members.py:388:39 [redundant-cast] Redundant cast: `type[Any]` is the same type as `type[Any]`
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-core/pyrefly.raw.log)

### flext-db-oracle
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-db-oracle`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-db-oracle/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-db-oracle/pyrefly.raw.log)

### flext-dbt-ldap
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-dbt-ldap`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-dbt-ldap/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-dbt-ldap/pyrefly.raw.log)

### flext-dbt-ldif
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-dbt-ldif`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-dbt-ldif/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-dbt-ldif/pyrefly.raw.log)

### flext-dbt-oracle
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-dbt-oracle`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-dbt-oracle/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-dbt-oracle/pyrefly.raw.log)

### flext-dbt-oracle-wms
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-dbt-oracle-wms`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-dbt-oracle-wms/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-dbt-oracle-wms/pyrefly.raw.log)

### flext-grpc
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-grpc`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-grpc/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-grpc/pyrefly.raw.log)

### flext-infra
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-infra`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-infra/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-infra/pyrefly.raw.log)

### flext-ldap
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-ldap`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-ldap/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-ldap/pyrefly.raw.log)

### flext-ldif
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-ldif`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-ldif/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-ldif/pyrefly.raw.log)

### flext-meltano
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-meltano`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-meltano/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-meltano/pyrefly.raw.log)

### flext-observability
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-observability`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-observability/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-observability/pyrefly.raw.log)

### flext-oracle-oic
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-oracle-oic`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-oracle-oic/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-oracle-oic/pyrefly.raw.log)

### flext-oracle-wms
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-oracle-wms`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-oracle-wms/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-oracle-wms/pyrefly.raw.log)

### flext-plugin
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-plugin`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-plugin/lint.raw.log)
- pyrefly: FAIL (8 issues)
  - tests/unit/test_api_direct.py:13:5 [missing-module-attribute] Could not import `FlextPluginDiscovery` from `flext_plugin`
  - tests/unit/test_discovery.py:17:26 [missing-module-attribute] Could not import `FlextPluginDiscovery` from `flext_plugin`
  - tests/unit/test_domain_ports.py:17:26 [missing-module-attribute] Could not import `FlextPluginDiscovery` from `flext_plugin`
  - tests/unit/test_domain_ports.py:147:20 [implicit-any-lambda] Type of lambda parameter `item` is unknown
  - tests/unit/test_domain_ports.py:175:20 [implicit-any-lambda] Type of lambda parameter `item` is unknown
  - tests/unit/test_domain_ports.py:193:20 [implicit-any-lambda] Type of lambda parameter `item` is unknown
  - tests/unit/test_domain_ports.py:207:20 [implicit-any-lambda] Type of lambda parameter `item` is unknown
  - tests/unit/test_domain_ports.py:224:20 [implicit-any-lambda] Type of lambda parameter `item` is unknown
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-plugin/pyrefly.raw.log)

### flext-quality
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-quality`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-quality/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-quality/pyrefly.raw.log)

### flext-tap-ldap
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-tap-ldap`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tap-ldap/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tap-ldap/pyrefly.raw.log)

### flext-tap-ldif
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-tap-ldif`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tap-ldif/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tap-ldif/pyrefly.raw.log)

### flext-tap-oracle
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-tap-oracle`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tap-oracle/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tap-oracle/pyrefly.raw.log)

### flext-tap-oracle-oic
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-tap-oracle-oic`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tap-oracle-oic/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tap-oracle-oic/pyrefly.raw.log)

### flext-tap-oracle-wms
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-tap-oracle-wms`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tap-oracle-wms/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tap-oracle-wms/pyrefly.raw.log)

### flext-target-ldap
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-target-ldap`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-target-ldap/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-target-ldap/pyrefly.raw.log)

### flext-target-ldif
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-target-ldif`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-target-ldif/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-target-ldif/pyrefly.raw.log)

### flext-target-oracle
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-target-oracle`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-target-oracle/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-target-oracle/pyrefly.raw.log)

### flext-target-oracle-oic
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-target-oracle-oic`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-target-oracle-oic/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-target-oracle-oic/pyrefly.raw.log)

### flext-target-oracle-wms
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-target-oracle-wms`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-target-oracle-wms/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-target-oracle-wms/pyrefly.raw.log)

### flext-tests
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-tests`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tests/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-tests/pyrefly.raw.log)

### flext-web
Root: `/home/marlonsc/flext-wip-flext-cldup/flext-web`
- lint: PASS (0 issues)
  - Native output receipt: [lint.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-web/lint.raw.log)
- pyrefly: PASS (0 issues)
  - Native output receipt: [pyrefly.raw.log](file:///home/marlonsc/flext-wip-flext-cldup/.reports/gates/20261117T233021.844045Z-2615/check/a4b09bc6-d7d9-4176-b37d-dafbd1916c6c/flext-wip-flext-cldup/flext-web/pyrefly.raw.log)
