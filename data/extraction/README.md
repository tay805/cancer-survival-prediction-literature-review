# Data Extraction

This directory contains the structured information extracted from studies included in the cancer survival prediction literature review.

## Extraction Scope

The data-extraction records capture methodological and scientific characteristics of the included studies.

The extracted information includes:

* Study identification
* Publication details
* Cancer type and subtype
* Study population
* Dataset and data source
* Sample size
* Data modality
* Clinical features
* Genomic and molecular features
* Imaging and radiomic features
* Prediction target
* Survival endpoint
* Machine learning methods
* Deep learning architectures
* Preprocessing methods
* Feature selection methods
* Model development strategy
* Validation strategy
* External validation
* Evaluation metrics
* Explainability methods
* Reported results
* Reported limitations
* Research gaps

## Purpose

The extraction dataset provides the structured evidence base used for comparison and synthesis of the studies included in the review.

The extracted information supports the generation of analytical tables, figures, statistical summaries, and conclusions presented in the manuscript.

## Data Management

The extraction dataset is maintained under Git version control.

Changes to extracted information are recorded through the repository history.

## Reproducibility

Each extracted study is linked to its corresponding study identifier in the literature and screening datasets.

This structure maintains traceability from the original literature record through screening and eligibility assessment to the final evidence synthesis.

## Files

| File | Content |
|---|---|
| `extraction_form.csv` | One row per included study (61 studies), with the extraction variables in Section 12.2 of the protocol. `NR` means not reported. The last column codes eligibility for the comparative analysis as `Yes` or `No` with a reason code R1 to R4 (protocol Section 15.2) |
| `comparison.csv` | Comparative analysis data, Component A: one row per model result (739 results, 135 comparison instances, 25 studies), with cohort, feature set, validation protocol, metric variant, model, role, values, tuning information, and location of the value in the publication |
| `extraction_coded.csv` | Coded analysis variables derived from `extraction_form.csv` (61 studies, 83 columns). See "Coded variables" below |
| `quality_appraisal.csv` | Risk of bias and applicability judgements for the 25 comparative-analysis studies |
| `component_b.csv` | Component B: the comparative dataset of O'Donnell et al. (2025) with each model result labelled as proposed or comparator (215 results, 66 instances, 38 studies). See protocol Section 15.5 |

Each CSV file has an Excel copy with the same name and the same content (`.xlsx`). The CSV files are the reference version.

## Coded variables

Many extraction fields are free text. `extraction_coded.csv` holds categorical variables derived from them for counting and tabulation. It is produced by `analysis/code_extraction.py`, which applies fixed keyword rules to the text of `extraction_form.csv`; no value is entered by hand. The original text in `extraction_form.csv` remains the record of what was extracted.

| Coded variable group | Source field | Rule |
|---|---|---|
| Cancer scope and site | Cancer type | "Multiple cancers" when the field names a pan-cancer or multi-cancer cohort; otherwise the anatomical site named; "Not specified" when no site is named |
| Data source type, Uses TCGA, Uses SEER | Data source, Dataset(s) | Public, institutional, or both, from the sources named |
| Modality groups, Multimodal | Data modalities | Four groups: clinical; pathology whole-slide images; radiology imaging (CT, MRI, ultrasound, mammography, radiomics); molecular or omics data. Text inside parentheses is ignored. A study is multimodal when two or more groups are present, so a study combining several omics types only is counted as one group |
| Endpoints | Survival endpoint | Overall survival; disease- or cancer-specific survival; disease-free, recurrence-free or progression-free outcomes; unclear or not reported |
| Outcome formulation, Classification component | Outcome formulation | Continuous risk score, continuous-time likelihood, discrete-time, or unclear; a separate flag marks formulations that mention a classification component |
| Model families | Model family | One flag per family; a study can have several |
| External validation | External validation | Yes, Partial, No, Unclear, or Not reported, from the start of the field |
| Metrics | Metrics reported | One flag per metric family; the C-index variant is recorded where the study names it |
| Calibration | Calibration reported | Yes, No, or Not reported as extracted, with separate flags for calibration curves and for Brier score or IBS |
| Limitations stated by authors | Limitation | Whether the study states limitations (entries marked "No explicit limitations statement" are counted as none), the number stated, and one flag per theme; a study is counted under a theme when any stated limitation matches its keywords. The themes and their keywords are listed in the script |
| Code and data availability | Code availability, Data availability | Public, on request or restricted, no, or not reported |
| Fusion | Fusion strategy | None, the fusion level or levels named, or unclear |
| Censoring handling | Censoring handling | One flag per approach named |
| Reporting indicators | Censoring rate, Number of events, Follow up duration, Hyperparameter tuning, Sample size | "Yes" when the field holds a value, "No" when it is NR |
| Explainability | Explainability method | One flag per group of methods |
