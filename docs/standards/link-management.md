# Link Management and Cross-Reference Procedures

<!-- TOC START -->

- [Overview](#overview)
- [Link Reference Standards](#link-reference-standards)
    - [Link Types and Patterns](#link-types-and-patterns)
- ["Related Documentation" Section Pattern](#related-documentation-section-pattern)
    - [Standard Structure](#standard-structure)
    - [Section Guidelines](#section-guidelines)
    - [When to Add](#when-to-add)
- [Bidirectional Links](#bidirectional-links)
    - [Principle](#principle)
    - [Guidelines](#guidelines)
    - [Example](#example)
- [Link Update Procedures](#link-update-procedures)
    - [When Adding New Documentation](#when-adding-new-documentation)
    - [When Moving or Renaming Files](#when-moving-or-renaming-files)
    - [When Removing Documentation](#when-removing-documentation)
    - [Regular Maintenance](#regular-maintenance)
- [Link Validation](#link-validation)
    - [Automated Validation](#automated-validation)
    - [Manual Validation Checklist](#manual-validation-checklist)
- [Common Issues and Solutions](#common-issues-and-solutions)
    - [Issue: Broken Internal Link](#issue-broken-internal-link)
    - [Issue: Broken Cross-Project Link](#issue-broken-cross-project-link)
    - [Issue: Missing "Related Documentation" Section](#issue-missing-related-documentation-section)
    - [Issue: Inconsistent Link Patterns](#issue-inconsistent-link-patterns)
- [Link Registry (Future Enhancement)](#link-registry-future-enhancement)
    - [Automated Registry](#automated-registry)
    - [Manual Registry](#manual-registry)
- [Best Practices](#best-practices)
    - [✅ DO](#do)
    - [❌ DON'T](#dont)
- [Related Documentation](#related-documentation)

<!-- TOC END -->

**Version**: 1.2  
**Last Updated**: 2026-11-28  
**Author**: Marlon Costa <marlon.costa@datacosmos.com.br> · Datacosmos  
**Status**: Active

## Overview

This document defines the standards and procedures for managing links and
cross-references across the FLEXT ecosystem documentation. It ensures consistency,
maintainability, and accuracy of all documentation links.

## Link Reference Standards

### Link Types and Patterns

#### 1. Same Project (Internal References)

**Use relative paths** for references between documents within the same project's
`docs_dir`:

```markdown
✅ CORRECT - Relative paths within project

- [Getting Started](./getting-started.md)
- [Architecture Overview](../architecture/overview.md)
- [API Reference](../api-reference/generated/overview.md)

❌ WRONG - GitHub URLs within project

- [Getting Started](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-core/docs/getting-started.md)
```

**Rationale**:

- Works in local development environment
- Faster (no external HTTP requests)
- Works offline
- Survives repository moves/renames

#### 2. Cross-Project References (Between FLEXT Projects)

**Use GitHub URLs** for cross-project references:

```markdown
✅ CORRECT - GitHub URLs for cross-project

- [flext-core Foundation](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-core/docs/architecture/overview.md)
- [flext-ldif Processing](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-ldif/docs/architecture.md)

❌ WRONG - Relative paths for cross-project

- [flext-core](../../flext-core/docs/architecture/overview.md)
```

**Rationale**:

- GitHub URLs remain valid when viewing individual project repos
- Works across different repository setups (monorepo, separate repos)
- Consistent regardless of workspace organization

#### 3. Workspace Documentation

**Use relative paths between documents inside the same `docs_dir`**, resolved from
the document containing the link.

For repository authorities outside `docs_dir`, such as the root `AGENTS.md`, use
the canonical repository URL on the applicable integration branch or release.
A file's presence in the checkout does not include it in the documentation site;
keep the authority at its owner instead of copying it into `docs_dir`.

```markdown
✅ CORRECT - Relative path between site documents

- [Workspace Documentation](../index.md)

✅ CORRECT - Repository authority outside the site

- [Build & Test](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test)

❌ WRONG - Repository URL for a page already in this site

- [Workspace Documentation](https://github.com/flext-sh/flext/tree/0.12.0-dev/docs/index.md)
```

#### 4. External Resources

**Use full HTTPS URLs** for external references:

```markdown
✅ CORRECT - Full HTTPS URLs

- [PEP 257 - Docstring Conventions](https://peps.python.org/pep-0257/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)

❌ WRONG - HTTP or incomplete URLs

- [PEP 257](https://peps.python.org/pep-0257/)
- [Google Style](google.github.io/styleguide/pyguide.html)
```

## "Related Documentation" Section Pattern

### Standard Structure

All major documentation files must include a "Related Documentation" section at the end
following this pattern:

```markdown
## Related Documentation

**Within Project**:

- [Getting Started](getting-started.md) - Installation and basic usage
- [Architecture](architecture.md) - Architecture and design patterns
- [API Reference](api-reference.md) - Complete API documentation

**Across Projects**:

- [flext-core Foundation](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-core/docs/architecture/overview.md)
  - Clean architecture and CQRS patterns
- [flext-core Service Patterns](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-core/docs/guides/service-patterns.md)
  - Service patterns and dependency injection

**External Resources**:

- [PEP 257 - Docstring Conventions](https://peps.python.org/pep-0257/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
```

### Section Guidelines

1. **Within Project**: List 3-5 most relevant internal documentation files
2. **Across Projects**: List 2-4 most relevant cross-project references (use GitHub
   URLs)
3. **External Resources**: List 2-3 authoritative external references (RFCs, style
   guides, etc.)

### When to Add

Add "Related Documentation" sections to:

- ✅ All `getting-started.md` files
- ✅ All `architecture.md` files
- ✅ All `api-reference.md` files
- ✅ Major guide files (e.g., `railway-oriented-programming.md`)
- ❌ Not needed for: README files, small utility docs, changelogs

## Bidirectional Links

### Principle

When document A references document B, consider adding a reciprocal reference in
document B to document A where it makes sense contextually.

### Guidelines

1. **Not Always Required**: Bidirectional links should be contextually relevant, not
   forced
2. **Natural Flow**: Add reciprocal links only when they add value to the reader
3. **Avoid Circular References**: Don't create circular link chains
4. **Focus on Key Relationships**: Prioritize bidirectional links for:
    - Core foundation patterns (flext-core ↔ project-specific implementations)
    - Complementary services (flext-ldap ↔ flext-ldif)
    - Integration patterns (flext-meltano ↔ flext-plugin)

### Example

**Document A** (`flext-ldif/docs/getting-started.md`):

```markdown
**Across Projects**:

- [flext-core Foundation](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-core/docs/architecture/overview.md)
```

**Document B** (`flext-core/docs/architecture/overview.md`):

```markdown
**Across Projects**:

- [flext-ldif Processing](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-ldif/docs/getting-started.md)
```

## Link Update Procedures

### When Adding New Documentation

1. **Create the new document** following the standard structure
2. **Add "Related Documentation" section** at the end
3. **Update related documents** to include links to the new document
4. **Verify all links** resolve correctly

### When Moving or Renaming Files

1. **Update all internal links** in the same project
2. **Update cross-project links** in other projects (use GitHub URLs)
3. **Check for broken links** using link validation tools
4. **Update "Related Documentation" sections** in affected files

### When Removing Documentation

1. **Remove the file**; its committed Git history is the audit trail
2. **Remove all links** to the deleted file
3. **Update "Related Documentation" sections** in related files
4. **Document the removal** in changelog or migration guide

### Regular Maintenance

1. **Weekly Link Validation**: Run automated link checking
2. **Quarterly Review**: Audit all cross-project links
3. **Version Updates**: Update version references in links
4. **External Link Monitoring**: Check external links for availability

## Link Validation

### Automated Validation

Follow [Build & Test](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md#build--test)
from the active worktree root. The [documentation validation owner](documentation.md#generation-and-validation)
requires the declared [complete check phase](../guides/make-commands.md#prerequisite-and-full-check-execution)
for documentation validation and audit outside the commit-hook context. Primary
admission alone does not prove documentation validation.

Use `make build` when the built documentation site is in scope, preserving the
builder's strict mode and its native findings. Record the selected inventory and
actual execution from native receipts for the declared workspace or independent
project; a root command alone does not prove member coverage. Apply the same
owning validation cycle after repairs or integration changes.

### Manual Validation Checklist

- [ ] Links between documents within one `docs_dir` use relative paths
- [ ] Repository authorities outside `docs_dir` use canonical repository URLs
- [ ] All cross-project links use GitHub URLs
- [ ] All external links use HTTPS
- [ ] All links resolve correctly (no 404 errors)
- [ ] Anchor links (#sections) point to existing sections
- [ ] "Related Documentation" sections follow standard pattern

## Common Issues and Solutions

### Issue: Broken Internal Link

**Symptoms**: Link returns 404 or points to wrong file

**Solution**:

1. Verify file exists at target path
2. Check relative path calculation
3. Update link to correct path
4. Test link resolution

### Issue: Broken Cross-Project Link

**Symptoms**: GitHub link returns 404 or points to wrong location

**Solution**:

1. Verify file exists in target project
2. Check GitHub URL format:
   `https://github.com/organization/flext/tree/main/project/path/to/file.md`
3. Update link to correct GitHub URL
4. Test link in browser

### Issue: Missing "Related Documentation" Section

**Symptoms**: Major documentation file lacks cross-references

**Solution**:

1. Add "Related Documentation" section following standard pattern
2. Include relevant "Within Project", "Across Projects", and "External Resources"
3. Verify all links resolve correctly

### Issue: Inconsistent Link Patterns

**Symptoms**: Mix of relative paths and GitHub URLs for same link type

**Solution**:

1. Audit all links in file
2. Convert to the correct pattern: relative within one `docs_dir`; canonical
   repository URLs for cross-project references and authorities outside the site
3. Update all occurrences consistently

## Link Registry (Future Enhancement)

### Automated Registry

The proposed registry would expose the governed link inventory, find references
by target (for example, `flext-core`), and report broken links. Its implementation
remains a future enhancement; the existing
[documentation validation owner](documentation.md#generation-and-validation)
remains the execution route. Reuse that owner's inventory and native receipts
when this enhancement is admitted.

### Manual Registry

For now, maintain awareness of key cross-project relationships:

- **flext-core** → Referenced by all projects
- **flext-ldap** ↔ **flext-ldif** (bidirectional)
- **flext-meltano** ↔ **flext-plugin** (bidirectional)
- **flext-db-oracle** → Referenced by Oracle-related projects

## Best Practices

### ✅ DO

- Use relative paths between documents within one `docs_dir`
- Use GitHub URLs for cross-project links and repository authorities outside `docs_dir`
- Include "Related Documentation" sections in major docs
- Verify links after any file moves or renames
- Keep cross-project links updated when projects change
- Use descriptive link text (not "click here")

### ❌ DON'T

- Mix relative paths and GitHub URLs for same link type
- Use absolute file system paths
- Create circular link chains
- Leave broken links unrepaired
- Use HTTP for external links (always HTTPS)
- Create overly long link lists (keep "Related Documentation" concise)

## Related Documentation

**Within Project**:

- [Documentation Standards](documentation.md) - General documentation standards
- [README](README.md) - Standards overview

**Across Projects**:

- [flext-core Documentation Standards](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-core/docs/standards/documentation.md)
    - Core documentation patterns
- [FLEXT Workspace Documentation](README.md) - Workspace-level documentation

**External Resources**:

- [Markdown Link Syntax](https://www.markdownguide.org/basic-syntax/#links)
- [GitHub Markdown Guide](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax#links)

---

**Maintained By**: FLEXT Documentation Team  
**Last Review**: 2025-12-07  
**Next Review**: 2026-01-07
