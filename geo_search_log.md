# GEO psychiatric-disease comparison log

Access date: 2026-10-28

## Search queries

- GEO DataSets search query: `schizophrenia OR bipolar disorder OR major depressive disorder`
- Direct GEO record checks: `GSE208338`, `GSE251778`
- GEO search URL: https://www.ncbi.nlm.nih.gov/gds/?term=schizophrenia%20OR%20bipolar%20disorder%20OR%20major%20depressive%20disorder

## Code

- Validation script: `analyze_geo_comparison.py`
- Downloaded file: `GSE251778_Mokhtari_rna_counts.csv.gz`
- The script checks gzip magic bytes, decompresses the file, parses CSV, records headers and first five rows, and reports the first-row gene ID format.

## Outputs

- `geo_comparison.csv`: study-level comparison from GEO records.
- `supplementary_validation.txt`: file-size, format, columns, first five rows, and gene-ID validation.
- `geo_search_log.md`: this search/code/source log.

## Source URLs

- GSE208338 GEO record: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE208338
- GSE251778 GEO record: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778
- GSE251778 supplementary file: https://ftp.ncbi.nlm.nih.gov/geo/series/GSE251nnn/GSE251778/suppl/GSE251778_Mokhtari_rna_counts.csv.gz
- GEO download documentation: https://www.ncbi.nlm.nih.gov/geo/info/download.html

## Failure log

- The first attempted GSE208338 family SOFT download was not completed because the family file was approximately 2.0 GB and timed out during the bounded download attempt. This does not affect the GEO-record comparison; no values from that incomplete file were used.
- No failed step was filled by inference.
- Learning PDF text was extracted to `learning_pdf_text.txt` using pypdf; the PDF itself was not modified.
