from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.comments import Comment
from pathlib import Path

src=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_final.xlsx')
out=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_final_external_db.xlsx')
wb=load_workbook(src)
if 'External_DB_AChE_Search' in wb.sheetnames: del wb['External_DB_AChE_Search']

def style(ws,widths):
    ws.freeze_panes='A2'; ws.sheet_view.showGridLines=False
    for row in ws.iter_rows():
        for c in row:
            c.font=Font(name='Arial',size=10); c.alignment=Alignment(wrap_text=True,vertical='top')
    for c in ws[1]:
        c.font=Font(name='Arial',size=10,bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F4E78')
    for i,w in enumerate(widths,1): ws.column_dimensions[chr(64+i)].width=w

ws=wb.create_sheet('External_DB_AChE_Search')
ws.append(['Section','Compound / target','Database / route','Search identifier / endpoint','Observed result','How to interpret','Gate impact','Reproducible source'])
rows=[
['Retrieval contract','Bifenthrin, Etofenprox, Permethrin, Piperonyl butoxide; target AChE','ChEMBL REST','Resolve molecule by name; query /activity with molecule_chembl_id and target_chembl_id=CHEMBL220; inspect standard_type, relation, value, units, assay ID, organism and assay description','ChEMBL IDs resolved: Bifenthrin CHEMBL2227975; Etofenprox CHEMBL2105573; Permethrin CHEMBL1525; PBO CHEMBL1201131. AChE activity total_count=0 for each molecule against CHEMBL220 in the targeted query.','No direct ChEMBL AChE activity record was retrieved. This is a bounded targeted lookup, not proof that no literature exists outside ChEMBL.','AChE Gate 1 remains unmet.','https://www.ebi.ac.uk/chembl/api/data/molecule/search?q=bifenthrin&format=json; https://www.ebi.ac.uk/chembl/api/data/activity?molecule_chembl_id=CHEMBL2227975&target_chembl_id=CHEMBL220&format=json'],
['PubChem BioAssay','Bifenthrin (CID 6442842)','PubChem AID 1347395 / 1347397 / 1347398 / 1347399','/rest/pug/assay/aid/{AID}/CSV and /summary/JSON; filter PUBCHEM_CID=6442842','All four AChE assays show qualitative outcome Inactive for the CID. AID 1347395 CSV contains fitted LogAC50 fields, but the assay-level outcome is Inactive.','Do not convert a fitted LogAC50 from an Inactive qHTS record into a standalone interpretable AChE IC50 without assay-specific curve/QC interpretation.','Qualitative negative evidence only; Gate 1 not met.','https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/1347395/summary/JSON; https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/1347395/CSV'],
['PubChem BioAssay','Etofenprox (CID 71245)','PubChem AID 1347395 / 1347397 / 1347398 / 1347399','Same AID CSV routes; filter PUBCHEM_CID=71245','All four AChE assays show qualitative outcome Inactive. Some qHTS fitted fields occur in AID 1347395, but no validated numeric AChE IC50 was established for this task.','Retain as qualitative activity outcome; fitted screening fields are provenance, not automatically a comparable IC50.','Gate 1 not met.','https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/1347395/summary/JSON'],
['PubChem BioAssay','Permethrin (CID 40326)','PubChem AID 1347395 / 1347397 / 1347398 / 1347399','Same AID CSV routes; filter PUBCHEM_CID=40326','All four AChE assays show qualitative outcome Inactive. AID 1347395 contains fitted LogAC50 fields, but no validated numeric AChE IC50 was established.','Do not treat the fitted screening field as a potency ranking value when the record outcome is Inactive and assay context is not aligned.','Gate 1 not met.','https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/1347395/summary/JSON'],
['PubChem BioAssay','PBO (CID 5794)','PubChem AID 1347395 / 1347397 / 1347398 / 1347399','Same AID CSV routes; filter PUBCHEM_CID=5794','All four AChE assays show qualitative outcome Inactive. Fitted fields appear in some qHTS exports, but they do not establish a validated AChE IC50 for the additive role.','PBO should be evaluated primarily for CYP/metabolism mechanism in this task, not promoted to an AChE inhibitor based on qHTS fit columns.','Additive AChE evidence not required for the stated role; CYP evidence still needs context.','https://pubchem.ncbi.nlm.nih.gov/rest/pug/assay/aid/1347395/summary/JSON'],
['BindingDB pathway','All four compounds; AChE UniProt target must be specified','BindingDB REST','Resolve AChE protein accession, then getLigandsByUniprot; inspect affinity_type=IC50, value, units, publication, species and assay details','Use as a follow-up cross-check only. BindingDB is affinity-focused; absence from a targeted result must be reported, not converted to a negative biological claim.','Only a measured, context-complete AChE IC50/percent inhibition record can satisfy Gate 1.','https://bindingdb.org/rest/getLigandsByUniprot'],
['EPA CompTox / ToxCast pathway','Bifenthrin, Etofenprox, Permethrin, PBO','CompTox Dashboard chemical page; ToxCast/Tox21 assay results','Resolve DSSTox chemical ID by CAS/CID; filter assay targets containing acetylcholinesterase or CYP; record assay ID, species/system, endpoint, AC50/IC50 and curve-call','Use ToxCast AC50/assay calls as screening evidence. The current workbook did not establish a context-complete AChE IC50 from CompTox.','AC50 is not automatically interchangeable with IC50; retain assay type and curve-call. Gate remains context-dependent.','https://comptox.epa.gov/dashboard/'],
['Censored value rule','Any compound','ChEMBL / PubChem / CompTox','Record exact relation such as <, >, or range, the original unit, and the assay context','A censored result remains censored. Never replace <1 uM with 1 uM; never use it as an exact rank unless the comparison method explicitly supports censoring.','Comparable only with records having compatible censoring, units, endpoint and context.','Source-specific record URL and assay ID required.'],
['Qualitative rule','Any compound','PubChem BioAssay / ToxCast qualitative call','Record Active, Inactive, Inconclusive exactly as returned, with assay ID and data field','Qualitative calls are not numerical IC50 values. Inactive is not the same as “IC50 unavailable,” and Inconclusive is not Active.','A qualitative call cannot satisfy the measured numeric AChE IC50 gate unless the assignment explicitly permits qualitative evidence.','Source record and field name required.'],
['Mechanism connection','PBO + pyrethroid active','ChEMBL / BindingDB / ToxCast','Compare PBO CYP inhibition with active-ingredient metabolism or CYP interaction records by same isoform, species, system and endpoint','A mechanistic test hypothesis can be: PBO inhibition of a stated CYP pathway may reduce oxidative metabolism of a pyrethroid, potentially altering exposure or persistence. This is not proof of combination synergy.','CYP evidence supports hypothesis generation only. It cannot bypass missing AChE IC50 or pair/feasibility gates.','Record exact CYP assay IDs, relation, value, unit and species/system.'],
['Final gate decision','All proposed pairs','PPT four-gate screen','Gate 1 AChE measured interpretable record; Gate 2 strong CYP same context; Gate 3 existing/new pair identity; Gate 4 feasibility','External searches add traceability and search routes, but the current evidence still lacks a context-complete measured AChE IC50 for the active ingredients.','KEEP SEARCHING; no Proven Synergy and no PPT-qualified Test First Candidate. The deliverable is a verifiable Test Hypothesis workflow.','PPT slides 3, 4, 6, 7, 9; current workbook sheets preserved.']]
for r in rows: ws.append(r)
style(ws,[24,28,38,58,80,80,42,85])
ws['A1'].comment=Comment('Access date: 2026-09-14. External API results are targeted lookups and are not exhaustive literature review.', 'OpenAI')

ws=wb.create_sheet('External_DB_Mechanism_Map')
ws.append(['Mechanistic question','Data needed','How to join sources','What can be concluded','What cannot be concluded'])
mech=[
['Does PBO inhibit a CYP pathway?','CYP isoform, species, assay system, endpoint, relation, value, unit, assay ID','Join by exact CYP isoform and compatible system/endpoint; preserve IC50 vs AC50 distinction','A context-specific CYP inhibition observation can support a metabolism-stability test hypothesis.','It does not prove PBO increases pyrethroid exposure in the proposed product pair.'],
['Is the active ingredient a CYP substrate or CYP-sensitive compound?','Metabolism assay, substrate/clearance endpoint, species/system, parent/metabolite identity','Join active ingredient identifier to ChEMBL/BindingDB/ToxCast records; distinguish substrate, inhibitor and inducer roles','Can identify a plausible metabolism interaction to test experimentally.','A CYP inhibitor record for one compound cannot be transferred numerically to another compound or isoform.'],
['Does active ingredient inhibit AChE?','Measured AChE IC50 or compatible percent inhibition with assay context','Use PubChem AID/ChEMBL/BindingDB identifiers and retain exact assay provenance','A valid numeric record can satisfy Gate 1 if context is interpretable.','Current qualitative Inactive records and fitted qHTS fields do not establish an eligible AChE IC50.'],
['Does the pair show synergy?','A alone, B alone, A×B, prespecified null model, matched endpoint and concentration design','Run combination assay after evidence gates; analyze relative to additivity/Bliss/Loewe or course-specified null model','Can test a combination hypothesis.','AChE inhibition plus CYP inhibition alone is not Proven Synergy and is not a safety claim.']]
for r in mech: ws.append(r)
style(ws,[32,58,68,68,68])

wb.save(out)
print(out)
