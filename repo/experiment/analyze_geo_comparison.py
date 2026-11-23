import csv
import gzip
import hashlib
import os
from datetime import date

BASE = r"C:\Users\DS\data-mining"
SUPP = os.path.join(BASE, "GSE251778_Mokhtari_rna_counts.csv.gz")
TODAY = date.today().isoformat()


def main():
    size = os.path.getsize(SUPP)
    with open(SUPP, "rb") as raw:
        magic = raw.read(2)
    gzip_valid = magic == b"\x1f\x8b"

    with gzip.open(SUPP, "rt", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        rows = []
        for _ in range(5):
            try:
                rows.append(next(reader))
            except StopIteration:
                break

    csv_valid = len(header) > 0 and all(isinstance(x, str) for x in header)
    first_id = rows[0][0] if rows and rows[0] else ""
    if first_id.startswith("ENSG"):
        gene_id_format = "Ensembl human gene ID (ENSG...), based on first data-row identifier"
    elif first_id.isdigit():
        gene_id_format = "Numeric gene identifier, based on first data-row identifier"
    else:
        gene_id_format = "Not determined from first data-row identifier: " + first_id

    with open(os.path.join(BASE, "supplementary_validation.txt"), "w", encoding="utf-8") as out:
        out.write("GEO supplementary-file validation\n")
        out.write(f"Access date: {TODAY}\n")
        out.write("URL: https://ftp.ncbi.nlm.nih.gov/geo/series/GSE251nnn/GSE251778/suppl/GSE251778_Mokhtari_rna_counts.csv.gz\n")
        out.write(f"File size (bytes): {size}\n")
        out.write(f"Gzip magic bytes valid: {gzip_valid}\n")
        out.write(f"CSV parse valid after gzip decompression: {csv_valid}\n")
        out.write(f"Column count: {len(header)}\n")
        out.write("Column names:\n")
        for col in header:
            out.write(f"- {col}\n")
        out.write("First 5 rows:\n")
        for row in rows:
            out.write(repr(row) + "\n")
        out.write(f"Gene ID format: {gene_id_format}\n")

    with open(os.path.join(BASE, "geo_comparison.csv"), "w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["accession", "title", "organism", "tissue_or_source", "assay", "group_sample_counts", "GEO_record_files_or_downloads", "source_url"])
        writer.writerow(["GSE208338", "Expression data from postmortem human dorsolateral prefrontal cortex - psychiatric disorders & healthy controls", "Homo sapiens", "postmortem dorsolateral prefrontal cortex (DLPFC), Brodmann area 9 (BA 9)", "Expression profiling by array; Affymetrix Human Exon 1.0 ST v2; GPL5188", "SCZ n=68; BD n=15; MDD n=24; matched controls n=62; total 169", "GSE208338_RAW.tar (3.5 Gb, TAR of CEL); processed data included within Sample table; family SOFT/MINiML/Series Matrix downloads", "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE208338"])
        writer.writerow(["GSE251778", "Sex-specific and multiomic integration enhance accuracy of peripheral blood biomarkers of major depressive disorder [RNA-Seq]", "Homo sapiens", "peripheral blood / WholeBlood", "Expression profiling by high throughput sequencing; GPL20301 Illumina HiSeq 4000 and GPL24676 Illumina NovaSeq 6000", "MDD n=80; healthy controls n=89; total 169", "GSE251778_Mokhtari_rna_counts.csv.gz (6.4 Mb, CSV); raw reads available in SRA; family SOFT/MINiML/Series Matrix downloads", "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778"])

    with open(os.path.join(BASE, "geo_search_log.md"), "w", encoding="utf-8") as out:
        out.write(f"# GEO psychiatric-disease comparison log\n\nAccess date: {TODAY}\n\n")
        out.write("## Search queries\n\n")
        out.write("- GEO DataSets search query: `schizophrenia OR bipolar disorder OR major depressive disorder`\n")
        out.write("- Direct GEO record checks: `GSE208338`, `GSE251778`\n")
        out.write("- GEO search URL: https://www.ncbi.nlm.nih.gov/gds/?term=schizophrenia%20OR%20bipolar%20disorder%20OR%20major%20depressive%20disorder\n\n")
        out.write("## Code\n\n")
        out.write("- Validation script: `analyze_geo_comparison.py`\n")
        out.write("- Downloaded file: `GSE251778_Mokhtari_rna_counts.csv.gz`\n")
        out.write("- The script checks gzip magic bytes, decompresses the file, parses CSV, records headers and first five rows, and reports the first-row gene ID format.\n\n")
        out.write("## Outputs\n\n")
        out.write("- `geo_comparison.csv`: study-level comparison from GEO records.\n")
        out.write("- `supplementary_validation.txt`: file-size, format, columns, first five rows, and gene-ID validation.\n")
        out.write("- `geo_search_log.md`: this search/code/source log.\n\n")
        out.write("## Source URLs\n\n")
        out.write("- GSE208338 GEO record: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE208338\n")
        out.write("- GSE251778 GEO record: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778\n")
        out.write("- GSE251778 supplementary file: https://ftp.ncbi.nlm.nih.gov/geo/series/GSE251nnn/GSE251778/suppl/GSE251778_Mokhtari_rna_counts.csv.gz\n")
        out.write("- GEO download documentation: https://www.ncbi.nlm.nih.gov/geo/info/download.html\n\n")
        out.write("## Failure log\n\n")
        out.write("- The first attempted GSE208338 family SOFT download was not completed because the family file was approximately 2.0 GB and timed out during the bounded download attempt. This does not affect the GEO-record comparison; no values from that incomplete file were used.\n")
        out.write("- No failed step was filled by inference.\n")
        out.write("- Learning PDF text was extracted to `learning_pdf_text.txt` using pypdf; the PDF itself was not modified.\n")

    print("Wrote GEO comparison and validation outputs to", BASE)
    print("supplementary size bytes:", size)
    print("gzip valid:", gzip_valid, "csv valid:", csv_valid)
    print("columns:", header)
    print("first 5 rows:", rows)
    print("gene ID format:", gene_id_format)


if __name__ == "__main__":
    main()
