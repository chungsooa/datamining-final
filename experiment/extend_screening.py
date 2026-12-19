from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.comments import Comment
from pathlib import Path

src=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened.xlsx')
out=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended.xlsx')
wb=load_workbook(src)
for n in ['Existing_Product_Pairs','New_Combination_Candidates','Final_New_Candidate']:
    if n in wb.sheetnames: del wb[n]

def fmt(ws, widths):
    ws.freeze_panes='A2'; ws.sheet_view.showGridLines=False
    for row in ws.iter_rows():
        for c in row: c.font=Font(name='Arial',size=10); c.alignment=Alignment(wrap_text=True,vertical='top')
    for c in ws[1]: c.font=Font(name='Arial',size=10,bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='1F4E78')
    for i,w in enumerate(widths,1): ws.column_dimensions[chr(64+i)].width=w

ws=wb.create_sheet('Existing_Product_Pairs')
ws.append(['Existing pair documented in source combination table','Active','Additive','Active scaffold/class','Additive scaffold/class','Evidence in current Lookup results','Status/provenance'])
pairs=[
['Cyphenothrin + Imiprothrin','Cyphenothrin','Imiprothrin','Synthetic pyrethroid; exact stereochemistry needs verification','Synthetic pyrethroid; exact stereochemistry needs verification','Cyphenothrin AChE Inactive NR; CYP2C19 31.7055 uM Active, CYP2C9 10.0262 uM Active. Imiprothrin NR.','Existing in earlier source combination table; current file has no pair columns.'],
['Imiprothrin + Zeta-Cypermethrin','Imiprothrin','Zeta-Cypermethrin','Synthetic pyrethroid','Synthetic pyrethroid; zeta stereoisomer composition needs verification','Both have no interpretable AChE/CYP value in current lookup.','Existing in earlier source combination table; current file has no pair columns.'],
['Deltamethrin + PBO','Deltamethrin','Piperonyl butoxide (PBO)','Type II synthetic pyrethroid; dibromovinyl cyclopropanecarboxylate/phenoxybenzyl nitrile motif','Benzodioxole-containing polyether synergist/CYP modulator','Deltamethrin AChE Inactive NR; CYP2C9 1.8559/3.9915 uM Active, CYP2C19 5.8689/7.098 uM Active. PBO NR in current workbook.','Existing in earlier source combination table; current file has no pair columns.'],
['Prallethrin + PBO','Prallethrin','Piperonyl butoxide (PBO)','Type I synthetic pyrethroid','Benzodioxole-containing polyether synergist/CYP modulator','Prallethrin AChE Inactive NR; CYP2C19 4.9922 uM Active, CYP3A4 8.8776 uM Active. PBO NR.','Existing in earlier source combination table; current file has no pair columns.'],
['Pyrethrins + PBO','Pyrethrins','Piperonyl butoxide (PBO)','Natural pyrethrin mixture/UVCB','Benzodioxole-containing polyether synergist/CYP modulator','Pyrethrins AChE/CYP NR; PBO NR.','Existing in earlier source combination table; current file has no pair columns.']]
for r in pairs: ws.append(r)
ws['A1'].comment=Comment('Pair list is based on the earlier source combination table supplied in this task. Re-verify against the complete pair table before submission.','OpenAI')
fmt(ws,[34,22,28,46,46,72,58])

ws=wb.create_sheet('New_Combination_Candidates')
ws.append(['Priority','Active','Additive','Existing pair?','Active scaffold/feature','Additive scaffold/feature','AChE evidence','CYP evidence','CYP isoform','Species','Assay system','Endpoint/relation/value/unit','Measured/predicted','New test rationale','Missing evidence/next check'])
rows=[
['1 CONDITIONAL','Bifenthrin','Piperonyl butoxide (PBO)','No in inspected list; verify complete table','Synthetic pyrethroid; defined identity PubChem CID 6442842','Benzodioxole-containing polyether synergist','PubChem AChE: Inactive; NR; AID 1347395/1347397/1347398/1347399','Bifenthrin CYP2C19 Active 7.789, 8.914 uM; CYP2C9 Active 19.565, 11.222 uM. PBO external record CYP3A4 IC50 0.0453 uM, CYP2D6 IC50 0.6404 uM','2C19/2C9; PBO 3A4/2D6','Not available','PubChem AIDs; PBO NCATS/DrugBank-linked record','Categorical Active + uM for bifenthrin; IC50 uM for PBO; contexts differ','Measured records; not comparable contexts','Extends observed pyrethroid + PBO pattern without copying a documented pair','AChE measured inhibition; PBO species/system; matched CYP context; pair absence; procurement/purity/compatibility'],
['2 CONDITIONAL','Etofenprox','Piperonyl butoxide (PBO)','No in inspected list; verify complete table','Non-ester pyrethroid-like aryl ether','Benzodioxole-containing polyether synergist','AChE Inactive; NR; AID 1347395/1347397/1347398/1347399','Etofenprox CYP2C9 Active 6.3261 uM; CYP2C19 17.8293 uM; CYP2D6 35.5742 uM. PBO external values above','2C9/2C19/2D6; PBO 3A4/2D6','Not available','PubChem AID; PBO NCATS/DrugBank-linked record','Categorical Active + uM; contexts differ','Measured records; not comparable contexts','New non-ester pyrethroid-like active + recurring PBO additive hypothesis','AChE evidence; matched assay context; pair absence; feasibility'],
['3 CONDITIONAL','Permethrin','Piperonyl butoxide (PBO)','No in inspected list; verify complete table','Type I pyrethroid; dichlorovinyl cyclopropanecarboxylate/phenoxybenzyl ester','Benzodioxole-containing polyether synergist','AChE Inactive; NR; AID 1347395/1347397/1347398/1347399','Permethrin CYP2C19 Active 3.1706/7.9121 uM; CYP2C9 8.9358/15.7868 uM; CYP3A4 Inactive 11.1762/17.8293 uM. PBO external values above','2C19/2C9/3A4; PBO 3A4/2D6','Not available','PubChem AID; PBO NCATS/DrugBank-linked record','Categorical Active/Inactive + uM; contexts differ','Measured records; not comparable contexts','New defined pyrethroid + PBO hypothesis','AChE evidence; matched CYP context; pair absence; feasibility']]
for r in rows: ws.append(r)
fmt(ws,[16,22,28,28,46,42,58,72,22,20,40,54,20,60,60])

ws=wb.create_sheet('Final_New_Candidate')
final=[
['Final new candidate (provisional)','Bifenthrin + Piperonyl butoxide (PBO)'],
['Status','CONDITIONAL CANDIDATE FOR COMBINATION TESTING; not a PPT-qualified Test First Candidate; not proven synergy'],
['Existing-product connection','Earlier source combinations included Deltamethrin+PBO, Prallethrin+PBO, and Pyrethrins+PBO. Bifenthrin+PBO was not in the inspected pair list; current Lookup results lacks pair columns, so verify absence.'],
['Scaffold rationale','Bifenthrin is a defined synthetic pyrethroid; PBO is a benzodioxole-containing polyether synergist/CYP-modulator. This transfers a recurring product-pattern hypothesis to a new active scaffold.'],
['AChE evidence','Bifenthrin PubChem records are Inactive with NR value in AID 1347395/1347397/1347398/1347399. The measured interpretable AChE gate is therefore not met.'],
['CYP evidence','Bifenthrin: CYP2C19 Active 7.789/8.914 uM; CYP2C9 Active 19.565/11.222 uM. PBO external record: CYP3A4 IC50 0.0453 uM; CYP2D6 IC50 0.6404 uM. Isoform and assay context differ, so no cross-record ranking.'],
['Why selected','Strongest connection to the existing product pattern among the new candidates, with defined active identity and multiple recorded CYP activity values. It remains conditional because AChE evidence, matched assay context, pair absence, and feasibility are missing.'],
['Required checks','Measured interpretable AChE assay; PBO species/system/endpoint confirmation; same-isoform same-system CYP comparison; complete pair-table absence check; procurement, purity, stock, formulation compatibility, A-only/B-only/AxB controls and null model.'],
['Caveat','AChE inhibition plus CYP inhibition does not establish synergy. The proposed work is a test hypothesis only.'],
['Sources','PubChem bifenthrin https://pubchem.ncbi.nlm.nih.gov/compound/6442842 | PubChem PBO https://pubchem.ncbi.nlm.nih.gov/compound/5794 | DrugBank CYP3A category https://go.drugbank.com/categories/DBCAT000934 | NCATS PBO https://drugs.ncats.io/drug/LWK91TU9AH']]
for r in final: ws.append(r)
fmt(ws,[34,120])

wb.save(out)
print(out)
