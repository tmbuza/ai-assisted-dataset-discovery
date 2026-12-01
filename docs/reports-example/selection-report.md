# Worked dataset selection report

## Question

Among adults described as healthy in the source study, how does stool microbiome composition vary with age and sex?

## Search and shortlist

A bounded Europe PMC search and focused title verification led to Wu et al. (2024), DOI 10.3389/fmicb.2024.1412991, associated with PRJNA1114722. Exact query responses, caps and retrieval dates are retained. PRJNA802976 and PRJNA322554 were inherited contrast candidates from an earlier guide, not new search hits. This was not an exhaustive review.

## Decision

Select 280 Table S3 sample records with age ≥18. They comprise 123 recorded Female and 157 Male records, aged 18–99. Every selected sample ID matches the processed genus table (S9) and a unique alias/run in the saved ENA report. Both access routes therefore have source-linked identifiers, although reads have not been acquired or quality assessed.

The adult cells are 27 Female/55 Male at 18–39, 56/53 at 40–59, and 40/49 at 60–99. All selected adults have age, sex and BMI; province is missing for 25. The Drug column's literal answer None was preserved rather than misclassified as missing.

The source defines a health-screened cohort using reported exclusion criteria, including recent antibiotic/probiotic use and other conditions. We use that source-defined eligibility rather than independently claiming clinical health. PRJNA802976 was excluded for its infant objective. PRJNA322554 remains review because a verified eligible maternal subset was not established.

## Verification

The independent verifier reproduced all selected IDs, source age/sex values, six coverage cells, archive and genus-table links, the decision for each recruited record, completeness and hashes. It imports no preparation functions. The project includes the exact public evidence needed to rerun the check.

## Limits

The selected cohort is observational and has unequal age/sex cells. The source population and health definition limit generalization; the selection is not representative of all healthy adults. There is no separately verified donor key in the checked metadata; unique sample IDs and the authors' description of individuals do not substitute for an independent repeated-donor audit. Unmeasured or incompletely measured diet, medication, geography and other covariates may confound a later analysis. Metadata coverage plots do not test microbiome differences, prove adequate power, or establish causality.

## AI assistance

The guide revision used AI to help structure the learning path, inspect supplied source evidence, draft code and text, and review limitations. Numerical counts were computed from original public metadata and checked with independent code rather than inferred from AI responses. No biological association result was generated in this discovery exercise.

## Handoff

Use eligible-adults.tsv, selected-sample-ids.txt and selected-run-accessions.txt with the source evidence and this report. A raw-data handoff must retain the exact adult run subset. Acquisition, file integrity checks, biological QC and statistical analysis remain separate tasks.
