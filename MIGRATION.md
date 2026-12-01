# Apply the six-step revision

This ZIP replaces the earlier scaffold with a question-led discovery guide. It contains revised source, dated evidence, generated figures and tables, and rendered docs. No GitHub rename, commit or deployment was performed.

1. Back up or commit local changes first. Extract this ZIP to a separate folder.
2. Copy its project contents into the existing repository, preserving .git, LICENSE and existing CI workflows.
3. Retire the old scripts/bash/, old scripts/python/discovery.py and verify_selection.py, old tests/test_workflow.py, old examples/, old outputs/, old data/synthetic/, data/microbiome/ and data/acquisition-test/ before overlaying the revision. These paths belong to the replaced preset/scoring/technical-test workflow. Preserve any personal work elsewhere first.
4. Replace the old top-level QMD chapters with the supplied set and regenerate docs from scratch so stale claims are not left published. The post-render script creates navigation pages for prior chapter URLs.
5. Follow 00-get-started.qmd. Run preparation and the independent verifier, then `quarto preview` and `quarto render`.
6. Keep the existing domain setting; verify docs/CNAME is datasetdiscovery.complexdatainsights.com. Review source and generated docs before committing.

The raw source workbook is approximately 17 MB and should stay with the reproducible project. The rendered site publishes derived tables and figures, not a duplicate raw workbook. Learner reports and personal my-study data are ignored by Git. Sequencing acquisition stays in its separate guide.
