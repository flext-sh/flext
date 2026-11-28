# Plan collection feeds the generation that make check converges; its
# configuration authorizes effects. Like that generation, it runs only outside
# CI and commit hooks (ADR-037), and it names its profile destination, so a
# profiled `FLEXT_INFRA_PROFILE=1 make check` captures this stage too.
.PHONY: pre-check
pre-check:
	@$(if $(filter Y C,$(CI)),:,FLEXT_INFRA_PROFILE_OUTPUT="$(PROJECT_ROOT)/.reports/docs/collect.pstats" $(PROJECT_FLEXT_INFRA) docs collect \
		--repository-root "$(PROJECT_ROOT)" \
		--configuration "$(PROJECT_ROOT)/config/plan-collection.yaml")
