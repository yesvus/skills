---
name: repo-architecture-docs
description: Apply a one-page documentation standard to a repository - Mermaid architecture diagrams marked Current or Target, a size-based layout, a local glossary only for project-specific terms, and in-repo ADRs - and verify it with a check script. Use when adding or reviewing architecture docs, a repo overview, or diagrams in any repository, or when a PR changes how parts connect.
---

# Repository architecture docs

A small, uniform set of documents so a person or agent entering any repository finds a map of what exists and how the parts connect. Applied as one small PR per repository.

## Rules

1. **Diagrams are Mermaid text** in the repository, never images.
2. **Every diagram is Current or Target.** A Target diagram names its tracking issue. Current and Target are never mixed in one diagram; draw two.
3. **Same-PR updates.** A PR that changes the architecture updates the matching diagram in that PR. Add this line to the repository's `AGENTS.md` (or equivalent contributor guide):
   > A PR that changes components, their connections or deployment updates the matching diagram in `README.md` or `docs/architecture/` in the same PR.
4. **Project-specific scope.** Show only this project's own names and how they connect. Do not explain general industry terms (broker, webhook, lease).
5. **Size rule.** A small repository has one diagram in `README.md`; a larger one has `docs/architecture/README.md` (plus extra files there if needed). Heuristic only: use the large layout when there are more than about 8 nodes worth drawing, more than one deployable unit, or more than one diagram you want to keep. Judgment beats the number.
6. **Glossary.** A repository keeps a local glossary (for example `docs/glossary.md`) only for terms of its own. Shared platform terms live in one central place the organization chooses; link to it, do not copy it.
7. **ADRs live in each repository.** Adopt the directory the repository already uses (`docs/decisions/`, `decisions/`, `docs/adr/`). If none exists, use `docs/decisions/NNNN-title.md` with status, context, decision, consequences.

## Marker convention (machine-checked)

The nearest non-blank line before each mermaid fence must be a Markdown heading (`#` to `######`) or a bold line (starting with `**` or `__`) that:

- contains the word `Current` or the word `Target` (capitalized, whole word), never both;
- if `Target`, also contains an issue reference: `#123` or a URL containing `/issues/123`.

Mermaid fences inside another fenced block (such as the examples below) are ignored.

````markdown
## System context (Current)

```mermaid
flowchart LR
  client --> api --> db[(database)]
```

## System context (Target, tracked in #123)

```mermaid
flowchart LR
  client --> api --> queue --> worker --> db[(database)]
```
````

## Applying it to a repository

1. **Inspect.** Read `README.md`, `AGENTS.md`, the existing docs and ADR directory; list entrypoints, deployables, manifests (Dockerfile, compose, Kubernetes, CI) and external services.
2. **Pick the layout** from rule 5: one diagram in `README.md`, or `docs/architecture/README.md` linked from the README.
3. **Write the Current diagram** only from what code and manifests show. No speculative nodes; if unsure whether a link exists, check the code or leave it out. Add a Target diagram only when a tracking issue exists, and name it.
4. **Add the AGENTS.md rule** from rule 3, and a local glossary only if the repository has terms of its own.
5. **Run the check** from the repository root:
   ```sh
   python3 path/to/repo-architecture-docs/scripts/check_docs.py .
   ```
   It exits 0 with a one-line summary, or 1 with one `file:line: problem` per line. Consider running it in CI.
6. **Verify by hand.** Render the diagram (GitHub renders Mermaid in Markdown) and confirm it parses; compare each node and arrow against the code once more.

## What the check does not prove

It checks the structure only: markers, issue references, and that a diagram exists in `README.md` or `docs/architecture/README.md`. It does not verify that a diagram is accurate or current, that it renders, that the size rule was applied well, or that the glossary and ADRs exist. Accuracy is the author's and reviewer's job.

## Tests

`python3 -m unittest discover -s scripts -v` from this skill directory (stdlib only).
