# Search Strategy

This directory records the searches as they were run. The planned sources and queries are in Sections 7 and 8 of `protocol/protocol.md`. Differences between the plan and what was done are recorded in `protocol/amendments.md`.

## Files

| File | Content |
|---|---|
| `search_log.csv` | One row per search: date, source, query identifier, query exactly as run, filters and limits applied, and number of records returned |
| `search_strategy.md` | This description |

## Sources searched

Six sources were searched between 26 and 30 September 2026.

| Query | Source | Date searched | Filters and limits as applied | Records returned |
|---|---|---|---|---:|
| L1 | Lens.org | 26 September 2026 | Year published 2023-2026; publication type journal article, conference proceedings article, or journal; reviews excluded | 2,367 |
| I2 | IEEE Xplore | 29 September 2026 | Year published 2023-2026; open access only | 38 |
| A3 | ACM Digital Library | 29 September 2026 | None recorded | 348 |
| S4 | Springer Nature Link | 29 September 2026 | Research article or conference paper; 2023-2026; English; open access | 5,180 |
| F5 | Frontiers | 30 September 2026 | Articles: original research; past year | 3,442 |
| P6 | PubMed | 30 September 2026 | 2023-2026; published journal article | 2,101 |
| | **Total** | | | **13,476** |

The query for each source, exactly as run, is in `search_log.csv` and in Section 8.2 of the protocol. The Lens.org and PubMed queries are restricted to title and abstract fields (PubMed also uses MeSH headings). The recorded queries for the other four sources contain no field restrictions.

No registers were searched. No reference-list checking, citation searching, or other supplementary searching was carried out.

## Selection of records for screening

The searches returned more records than could be screened in full. In each source, results were ordered by the platform's relevance ranking and titles were examined in that order. Records whose titles indicated a possible eligible study were downloaded. Examination stopped in each source at the point where a page of results contained no relevant titles.

| Source | Records returned | Records downloaded for screening |
|---|---:|---:|
| Lens.org | 2,367 | 39 |
| IEEE Xplore | 38 | 17 |
| ACM Digital Library | 348 | 31 |
| Springer Nature Link | 5,180 | 37 |
| Frontiers | 3,442 | 10 |
| PubMed | 2,101 | 25 |
| **Total** | **13,476** | **159** |

The number of titles examined and the results page reached in each source were not recorded. The 159 downloaded records entered title and abstract screening (`data/screening/screening.csv`).

## Deviations from the planned search

| Deviation | Sources affected | Amendment entry |
|---|---|---|
| Search limited to open-access content | IEEE Xplore, Springer Nature Link | A2 |
| Search limited to the past year instead of the full publication window | Frontiers | A3 |
| No publication-year limit applied at the interface | ACM Digital Library | A4 |
| Records selected by title from relevance-ranked results instead of full export | All six | A5 |

## Duplicates

Duplicates were identified during title and abstract screening. Five records were duplicates of retained records and were excluded under criterion E7 (amendment entry A6).

## Reproducibility

The queries, dates, filters, and result counts are recorded so that each search can be re-run. Two limits on reproducibility apply. Result counts change as the sources are updated. The selection of records from relevance-ranked results depends on each platform's ranking at the time of searching and cannot be reproduced exactly.

An Excel copy of each CSV file in this directory is provided with the same name and the same content (`.xlsx`). The CSV files are the reference version.
