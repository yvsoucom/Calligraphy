Copyright (c) 2025–2026 Lican Huang. Licensed under the MIT License; see the repository-root `LICENSE` file.

# Hierarchical Knowledge-Analysis Authoring for CWSR Instances

**Date:** 2026-12-22  
**Repository:** `yvsoucom/Calligraphy`  
**Branch:** `research/three-layer-agi`  
**Status:** Architecture decision / design direction; implementation work remains pending.

## 1. Problem identified

The current CWSR v1.2.1 instance scores are too simple if authoring only fills isolated, local fields at each scope. A meaningful calligraphy score cannot be authored by collecting a few character facts and then treating page, line, rhythm, and performance as optional decorations.

Authoring must perform explicit knowledge analysis of the artwork at multiple nested scopes. The analysis must use relevant calligraphy knowledge, source evidence, and the relationships between scopes. At every scope it must consider not only WORK (what is written and how it is organized), but also applicable RHYTHM and PERFORMANCE information.

## 2. Required hierarchical analysis

The canonical authoring hierarchy is:

`Whole artwork → Page → Line → Character → Stroke (optional)`

The authoring process should carry out:

1. **Whole-artwork analysis** to author the whole-work part of the instance.
2. **Page analysis for every page** to author each page part, interpreted in the context of the whole artwork.
3. **Line analysis for every line** to author each line part, interpreted in the context of its page and whole artwork.
4. **Character analysis for every character occurrence** to author each character part, interpreted in the context of its line, page, and whole artwork.
5. **Optional stroke analysis for each selected character/stroke** when the task, source evidence, or required realization fidelity calls for stroke-level detail.

This is a knowledge-analysis workflow, not merely a schema traversal or a mechanical expansion of parent fields into child fields.

## 3. Three coordinated domains at every applicable scope

Each scope analysis must consider all three CWSR modules:

### WORK
Analyze the written artifact and its organization at that scope. Depending on scope, this can include work identity and overall composition (章法), page layout, line arrangement, character occurrence and structure, script profile, and—when explicitly authored—stroke sequence and stroke properties.

### RHYTHM
Analyze temporal and rhythmic organization applicable to that scope. This may include continuity, grouping, pace, duration, pauses, transitions, emphasis, and relations among sibling elements. Rhythm is not limited to a single character or to explicit numeric timing; qualitative, evidence-backed descriptions may be appropriate where the notation system supports them.

### PERFORMANCE
Analyze the execution/performance dimension applicable to that scope. This may include brush-action or gesture characteristics, movement quality, pressure/energy changes, transitions, expressive emphasis, and performance instructions. These are performance semantics, not WORK geometry or RHYTHM measurements.

The analysis should consider all three domains even when the available evidence supports only a partial result. An analysis must be able to record that a domain or property is unknown, not applicable, or not evidenced, rather than silently inventing a value.

## 4. Contextual and cross-level reasoning

Each lower-level analysis must be informed by its enclosing context:

- Page analysis is constrained by and contributes to the whole-work composition.
- Line analysis is constrained by and contributes to page layout and whole-work organization.
- Character analysis is constrained by and contributes to line structure, spacing, grouping, and expression.
- Optional stroke analysis is constrained by and contributes to the character's structure and performance.

The authoring process must also consider relationships across sibling elements and across scopes. For example, a character's role in a line may affect grouping, rhythmic emphasis, and performance, while the line's role on a page may affect compositional balance. Such relationships must be explicitly represented when supported by the CWSR notation vocabulary and evidence.

Do not simply duplicate the same parent-level description into every child. Distinguish:
- **Inherited context/constraints:** references to relevant parent-level decisions.
- **Local analysis:** facts and interpretations that belong to the current node.
- **Cross-level relations:** explicit links between nodes or scopes.
- **Derived observations:** conclusions produced by analysis, with provenance and confidence/status.

## 5. Suggested authoring workflow

1. Load the source artwork, task/scenario requirements, and available calligraphy knowledge/reference materials.
2. Establish the whole-work identity, source provenance, script/task constraints, and evidence limitations.
3. Perform whole-artwork analysis across WORK, RHYTHM, and PERFORMANCE; author the whole-work score part.
4. Enumerate the actual pages and analyze each page across all applicable domains in whole-work context.
5. Enumerate the actual lines on each page and analyze each line across all applicable domains in page/work context.
6. Enumerate the actual character occurrences on each line and analyze each character across all applicable domains in line/page/work context.
7. Decide whether stroke analysis is needed. If selected, analyze the relevant strokes using reliable source evidence and the enclosing character context.
8. Reconcile parent/child descriptions and cross-level relations; detect contradictions, omissions, unsupported claims, and scope errors.
9. Validate the coordinated WORK, RHYTHM, and PERFORMANCE content against the active CWSR v1.2.1 schema and semantic rules.
10. Preserve provenance for source facts, expert knowledge, human judgments, and machine-derived observations. Mark uncertainty and unsupported details explicitly.

This suggests a top-down contextual analysis followed by cross-level and bottom-up consistency checks. It does not authorize automatic inference of missing historical brushwork, stroke geometry, timing, or performance details.

## 6. Instance authoring implications

- A CWSR instance should represent a coherent analysis of the whole artwork, not a sparse collection of unrelated local records.
- The whole-work/page/line/character hierarchy remains the structural backbone of WORK.
- RHYTHM and PERFORMANCE must be coordinated with that hierarchy and analyzed at every level where they are meaningful.
- Stroke-level detail remains optional; absence of stroke analysis must not prevent a valid whole-work, page, line, and character score.
- The score must distinguish an analysis being performed from a fact being established. Analysis may conclude that a property is unknown or unsupported.
- The authoring system should support both human-readable analysis outputs and machine-readable canonical score data, while keeping JSON (or the designated canonical representation) authoritative and rendered documents derived.
- The authoring process should use the general CWSR authoring pipeline rather than creating a separate special-purpose authoring engine for each example.

## 7. Relationship to CWSR v1.2.1

This is an authoring-depth and process requirement built on the current v1.2.1 direction. It does not itself assert that the present v1.2.1 schema already represents every required analysis dimension. A follow-up schema and implementation audit is needed to determine whether:
- all hierarchy levels can carry or reference the three domain analyses;
- page, line, and character structures are sufficiently explicit;
- cross-level and sibling relations have appropriate carriers;
- provenance, uncertainty, evidence status, and analysis completeness are represented consistently;
- the composer, semantic validator, PDF views, and regression tests all preserve the richer structure.

Do not introduce a version bump or claim implementation completion solely from this discussion. First audit the current v1.2.1 schema and code against these requirements, then propose the smallest compatible extension or a justified later version.

## 8. Scope and status

This record captures the user's direction that instance authoring must call whole-artwork knowledge analysis, page analysis for every page, line analysis for every line, and character analysis for every character, with optional stroke analysis. Every level's analysis must consider its own WORK information as well as relevant RHYTHM and PERFORMANCE information.

This is a design decision for the next authoring-system review. No code/schema/test implementation is claimed by this record. The active branch remains `research/three-layer-agi`; `master` must remain untouched.
