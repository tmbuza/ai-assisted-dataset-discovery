# AI-Assisted Dataset Discovery

A clear path from a research question to a suitable dataset.

Worked question: Among adults described as healthy in the source study, how does stool microbiome composition vary with age and sex?

Six steps: describe the need; find candidates; inspect evidence; compare suitability; choose and verify; explain the choice.

This guide teaches evidence-based selection. It contains no sequence downloader and uses no arbitrary summed candidate score. Public Sequencing Data Acquisition remains a separate guide.

Start at index.qmd or run `quarto preview`. Optional metadata reproduction uses Python 3.10+, a virtual environment, `pip install -r requirements.txt`, `python scripts/python/prepare_metadata.py`, and `python scripts/python/verify_metadata.py`.

The bundled sources are dated public evidence. Original work by Wu et al. (2024), DOI 10.3389/fmicb.2024.1412991, is credited wherever its metadata are used. No license is inferred for unrelated project code; retain the existing repository's LICENSE and workflow files when applying this revision.

Custom domain: datasetdiscovery.complexdatainsights.com. This package does not rename, commit, or deploy the GitHub repository.

## Verified worked selection

PRJNA1114722: 280 adult Table S3 records, recorded Female=123 and Male=157, age 18–99. All selected IDs link to both the supplied genus table and ENA run metadata. See the report and limits; no separate donor key or biological association is independently established.

Three source-derived metadata figures are included in PNG and SVG. Run `python -m unittest discover -s tests` for parsing edge cases and the independent verifier for full integration checks.

Read MIGRATION.md before applying the replacement to an existing checkout.
