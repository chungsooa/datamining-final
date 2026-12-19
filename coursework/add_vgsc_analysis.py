from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.comments import Comment
from pathlib import Path

src=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_final_external_db.xlsx')
out=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_final_VGSC_analysis.xlsx')
wb=load_workbook(src)
for n in ['VGSC_External_DB_Analysis','VGSC_CYP_Test_Hypothesis']:
    if n in wb.sheetnames: del wb[n]

def style(ws,widths):
    ws.freeze_panes='A2'; ws.sheet_view.showGridLines=False
    for row in ws.iter_rows():
        for c in row:
            c.font=Font(name='Arial',size=10); c.alignment=Alignment(wrap_text=True,vertical='top')
    for c in ws[1]:
        c.font=Font(name='Arial',size=10,bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F4E78')
    for i,w in enumerate(widths,1): ws.column_dimensions[chr(64+i)].width=w

ws=wb.create_sheet('VGSC_External_DB_Analysis')
ws.append(['Compound','Role','PubChem CID','ChEMBL ID','VGSC target route','External search result','Numeric IC50/EC50 status','Evidence type','Interpretation / missing evidence','Source'])
rows=[
['Bifenthrin','Active pyrethroid','6442842','CHEMBL2227975','ChEMBL target family CHEMBL3988641; brain sodium-channel family CHEMBL2095171; representative Nav targets CHEMBL4906/3312','Targeted ChEMBL activity queries returned 0 activity records for these selected VGSC targets. PubChem CID provides identity and assay navigation, but no validated VGSC IC50/EC50 was established here.','No context-complete numeric VGSC IC50/EC50 established','Mechanism/class and bounded database search; not a potency value','Need VGSC assay record with channel subtype, species, expression system, endpoint (current, tail current, membrane potential or EC/IC), relation, value, unit, assay ID.','https://www.ebi.ac.uk/chembl/api/data/activity?molecule_chembl_id=CHEMBL2227975&target_chembl_id=CHEMBL3988641&format=json | https://pubchem.ncbi.nlm.nih.gov/compound/6442842'],
['Etofenprox','Active pyrethroid-like ether','71245','CHEMBL2105573','Same ChEMBL VGSC target-family and Nav routes','Targeted ChEMBL activity queries returned 0 activity records for selected VGSC targets.','No context-complete numeric VGSC IC50/EC50 established','Mechanism/class and bounded database search; not a potency value','Need exact VGSC subtype/system and functional endpoint; do not infer a numeric value from class membership.','https://www.ebi.ac.uk/chembl/api/data/activity?molecule_chembl_id=CHEMBL2105573&target_chembl_id=CHEMBL3988641&format=json | https://pubchem.ncbi.nlm.nih.gov/compound/71245'],
['Permethrin','Active pyrethroid','40326','CHEMBL1525','Same ChEMBL VGSC target-family and Nav routes','Targeted ChEMBL activity queries returned 0 activity records for selected VGSC targets. PubChem can be used to follow assay and literature links, but no validated VGSC IC50/EC50 was established here.','No context-complete numeric VGSC IC50/EC50 established','Mechanism/class and bounded database search; not a potency value','Need channel subtype, species, expression system, endpoint and concentration-response model.','https://www.ebi.ac.uk/chembl/api/data/activity?molecule_chembl_id=CHEMBL1525&target_chembl_id=CHEMBL3988641&format=json | https://pubchem.ncbi.nlm.nih.gov/compound/40326'],
['Piperonyl butoxide (PBO)','Additive / metabolic inhibitor hypothesis','5794','CHEMBL1201131','VGSC search is secondary; primary route is CYP target/assay search','No VGSC potency is required for the stated additive role. PBO should be searched for CYP inhibition and metabolism-modifying assays, retaining isoform and system context.','No VGSC value needed for additive gate; CYP evidence remains context-dependent','Mechanism hypothesis, not VGSC activity','Need CYP isoform, species, microsome/recombinant system, endpoint, relation, value, unit and assay ID.','https://pubchem.ncbi.nlm.nih.gov/compound/5794 | https://drugs.ncats.io/drug/LWK91TU9AH'],
['External comparator','Pyrethroid class comparator','Not applicable','Not applicable','PubChem literature/assay navigation and primary functional electrophysiology literature','A published neuronal sodium-influx assay reports EC30 values for several pyrethroids, including deltamethrin and lambda-cyhalothrin; this supports the endpoint type, not a value transfer to bifenthrin, etofenprox or permethrin.','Comparator values must remain compound- and assay-specific; no transfer allowed','Measured functional cellular endpoint in external literature','Use only if species, preparation, exposure time and endpoint are comparable. EC30 is not IC50.','https://pmc.ncbi.nlm.nih.gov/articles/PMC3230403/']]
for r in rows: ws.append(r)
style(ws,[22,24,16,20,52,80,38,38,78,90])
ws['A1'].comment=Comment('Access date: 2026-09-14. ChEMBL results are targeted queries, not an exhaustive literature search.', 'OpenAI')

ws=wb.create_sheet('VGSC_CYP_Test_Hypothesis')
ws.append(['Element','Reconstructed interpretation','Required evidence / assay fields','Gate status','Permitted wording'])
rows=[
['AChE limitation','The AChE records in the workbook are Inactive or have no numerical IC50. They do not represent the primary pyrethroid target and cannot support an AChE-first ranking.','Keep the AChE limitation as a separate negative/unknown evidence statement.','AChE gate: unresolved / KEEP SEARCHING','AChE evidence is insufficient; do not claim AChE-mediated action.'],
['VGSC active mechanism','Pyrethroids are evaluated through functional VGSC perturbation: altered sodium current, membrane potential, repetitive firing or related concentration-response endpoint.','Compound, channel subtype, species, expression/preparation, endpoint, exposure time, relation, IC50/EC50, unit, assay ID/source.','VGSC mechanism: plausible class hypothesis; compound-specific numeric evidence missing in current targeted ChEMBL search','Bifenthrin/Etofenprox/Permethrin are candidates for VGSC testing; no numeric potency is assigned here.'],
['PBO metabolic mechanism','PBO is treated as a CYP/metabolism-modifying additive hypothesis. CYP inhibition may reduce metabolic clearance of a pyrethroid and alter parent-compound persistence or exposure in an assay system.','Exact CYP isoform, species, recombinant enzyme or microsome system, substrate, endpoint, relation, value, unit, assay ID.','CYP gate: context-dependent / must be matched','PBO may be tested as a metabolic inhibitor hypothesis; this is not proof of synergy.'],
['Combined test hypothesis','A pyrethroid produces VGSC perturbation, while PBO may reduce metabolism of that pyrethroid. The test asks whether PBO changes the concentration-response or time-course of the active ingredient in a defined system.','A alone, PBO alone, A+PBO, vehicle control, concentration matrix, exposure time, VGSC functional endpoint, prespecified null model.','Test hypothesis only; not Proven Synergy','“VGSC perturbation + CYP/metabolism inhibition is a testable combination hypothesis.”'],
['Comparability rule','Do not rank AChE IC50, VGSC EC50, CYP IC50 or AC50 against one another. Even within VGSC or CYP, match subtype/isoform, species, system, endpoint, relation, unit and time.','Record exact provenance for every value; preserve censored values and qualitative calls.','Strict gate retained','“Not comparable” when context differs.'],
['Current decision','The VGSC framing improves biological relevance, but current targeted ChEMBL results do not supply compound-specific VGSC IC50/EC50 for the three actives. Therefore no new numerical ranking or proven synergy conclusion is made.','Next step: targeted PubChem/CompTox functional assay retrieval and/or a matched VGSC electrophysiology assay.','KEEP SEARCHING / TEST HYPOTHESIS','No Proven Synergy and no safety claim.']]
for r in rows: ws.append(r)
style(ws,[28,80,80,38,80])
wb.save(out)
print(out)
