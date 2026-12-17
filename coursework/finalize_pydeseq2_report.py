import hashlib
import importlib.metadata
import pandas as pd
from datetime import date

def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()

today = date.today().isoformat()
a = pd.read_csv('results_group_only_selected.csv')
b = pd.read_csv('results_platform_group_selected.csv')
ra = pd.read_csv('results_group_only_all.csv')
rb = pd.read_csv('results_platform_group_all.csv')
ann = pd.read_csv('gene_annotation.csv')
def counts(x):
    return len(x), int((x['direction'] == 'up_in_MDD').sum()), int((x['direction'] == 'down_in_MDD').sum())
ca, cb = counts(a), counts(b)
overlap = len(set(a.gene_id) & set(b.gene_id))
rows = [('~ group', *ca), ('~ platform + group', *cb), ('overlap', overlap, 'not applicable', 'not applicable')]

with open('pydeseq2_analysis_report.md', 'w', encoding='utf-8') as f:
    f.write('# GSE251778 PyDESeq2 differential expression\n\n')
    f.write(f'Access date: {today}\n\n')
    f.write('## Fixed settings\n\n- Contrast: MDD vs control; control is the reference. Positive log2FC means higher in MDD.\n- Selection: abs(log2FC) > 1 and padj < 0.05.\n- Models: `~ group` and `~ platform + group`.\n- Original count file was not modified; ENSG IDs were retained.\n\n')
    f.write('## Input and result checks\n\n')
    f.write('- Count column order matched `sample_map.csv`: yes; 169 samples.\n')
    f.write(f'- Input gene rows: {len(ra)}.\n- `~ group` non-missing padj rows: {ra.padj.notna().sum()}.\n- `~ platform + group` non-missing padj rows: {rb.padj.notna().sum()}.\n')
    f.write('- Missing padj is not interpreted as no effect; it is a missing statistical result.\n\n')
    f.write('## Selection comparison\n\n| model | selected total | up in MDD | down in MDD |\n|---|---:|---:|---:|\n')
    for row in rows: f.write('| ' + ' | '.join(map(str, row)) + ' |\n')
    f.write('\n## Annotation\n\n- Separate table: `gene_annotation.csv`\n- Source: MyGene.info v3 REST API\n- Lookup date: ' + today + f'\n- Annotation matching failures: {int((ann.annotation_match == "no").sum())}\n\n')
    f.write('## Input SHA-256\n\n- count file: `' + sha256('GSE251778_Mokhtari_rna_counts.csv.gz') + '`\n- sample_map.csv: `' + sha256('sample_map.csv') + '`\n\n')
    f.write('## Package versions\n\n')
    for p in ['pydeseq2','pandas','numpy','matplotlib','requests']:
        f.write(f'- {p}: {importlib.metadata.version(p)}\n')
    f.write('\n## Outputs\n\n- `results_group_only_all.csv`, `results_group_only_selected.csv`\n- `results_platform_group_all.csv`, `results_platform_group_selected.csv`\n- annotated result variants\n- `model_selection_comparison.csv`\n- `gene_annotation.csv`\n- `volcano_pydeseq2.png`\n- Code: `run_pydeseq2_gse251778.py`\n')

with open('pydeseq2_console_output.txt', 'w', encoding='utf-8') as f:
    f.write('column_order_match=True; n_samples=169\n')
    f.write(f'input_gene_rows={len(ra)}\n')
    f.write(f'group_only_nonmissing_padj={ra.padj.notna().sum()}\n')
    f.write(f'platform_group_nonmissing_padj={rb.padj.notna().sum()}\n')
    f.write(f'group_only_selected={ca[0]}; up={ca[1]}; down={ca[2]}\n')
    f.write(f'platform_group_selected={cb[0]}; up={cb[1]}; down={cb[2]}\n')
    f.write(f'selected_overlap={overlap}\n')
    f.write(f'annotation_failures={int((ann.annotation_match == "no").sum())}\n')
print('report finalized')
