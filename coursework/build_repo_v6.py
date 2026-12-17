import csv, hashlib, os, shutil, traceback
import fnmatch
LIMIT=100*1024*1024
CTD_URL="http://ctdbase.org/reports/CTD_chem_gene_ixns.csv.gz"
EXACT_EXCLUDE={"MOPAC_Water_Orbitals_Colab.ipynb","SCIENCE_AGENT_SKILLS_INSTALL_POSTMORTEM.md","skills-lock.json","claude_0928.zip","_an.txt","_an2.txt","_an3.txt","_raw.txt","_pptx_dump.txt","_pptx_dump_u8.txt","_xlsx_dump.txt","_atlas_downloads.html","learning_pdf_text.txt","dotplot_fixed.png","heatmap_fixed.png","tidy_expression_fixed.csv","tissue_classification.csv","E-MTAB-513-configuration.xml","E-MTAB-513-tpms.tsv","GSE208338_family.soft.gz"}
EXCLUDE_GLOBS=["00_*.pdf","w*-*.pptx","w*-*.pdf","week4-*.pptx","~$*.pptx","INCB_*.md"]
DATA_EXACT={"GSE251778_Mokhtari_rna_counts.csv.gz","GSE251778_sample_columns.csv","INCB_Green_List_36th_EN.pdf","INCB_Yellow_List_65th_EN.pdf","ctd_chemical_first_v4.csv","ctd_gene_chemical_v4.csv","ctd_incb_hits_v4.csv","ctd_pyrethroid_hits_v4.csv","gene_annotation.csv","gene_ids_v3.csv","union_gene_ids_v1.csv","Insecticide_Ingredient_Combinations_Classroom_screened_extended_final.xlsx","Insecticide_Ingredient_Combinations_Classroom_screened_extended_final_VGSC_analysis.xlsx","Insecticide_Ingredient_Combinations_Classroom_screened_extended_final_external_db.xlsx","kegg_compound_ids_v2.csv","kegg_gene_pathways_v1.csv","string_network_full_v1.tsv","string_network_physical_v1.tsv","string_version_v1.json","enrichr_datasetStatistics_v2.json","enrichr_results_v2.csv","enrichr_targeted_hits_v1.csv","enrichr_targeted_coverage_v1.csv","enrichr_lincs_gene_freq_v1.csv","enrichr_gene_hits_v2.csv","enrichr_input_genes_v2.txt","enrichr_library_names_v2.txt","string_ids_v1.csv","kegg_gene_entry_pathways_v1.csv"}
DATA_GLOBS=["kegg_entry_*_v1.txt","kegg_gene_entry_*_v1.txt","string_seed_*_v1.tsv","INCB_PubChem_*.xlsx"]
OLD_EXACT={"ctd_gene_chemical.csv","ctd_gene_chemical_v2.csv","ctd_gene_chemical_v3.csv","ctd_incb_hits.csv","ctd_incb_hits_v3.csv","ctd_pyrethroid_hits.csv","ctd_pyrethroid_hits_v3.csv","ctd_summary.md","ctd_summary_v2.md","ctd_summary_v3.md","ctd_query_errors.log","ctd_query_errors_v2.log","ctd_query_errors_v3.log","ctd_overlap_errors_v2.log","ctd_overlap_stats_v1.csv","gene_ids.csv","gene_ids_corrected.csv","gene_ids_v2.csv","gene_id_errors.log","gene_id_errors_corrected.log","gene_id_errors_v2.log","gene_id_errors_v3.log","union_gene_errors_v1.log","meta_check_errors_v1.log","fig_network_A_geo_genes_v1.png","fig_network_B_prallethrin_pair_v1.png","network_edges_used_v1.csv","network_notes_v1.md","Insecticide_Ingredient_Combinations_Classroom.xlsx","Insecticide_Ingredient_Combinations_Classroom_screened.xlsx","Insecticide_Ingredient_Combinations_Classroom_screened_extended.xlsx","Insecticide_Ingredient_Combinations_Classroom_screened_extended_IC50_clarified.xlsx","Insecticide_Ingredient_Combinations_Classroom_screened_extended_IC50_corrected.xlsx","kegg_compounds_v1.csv","kegg_compounds_exact_v1.csv","string_kegg_errors_v1.log"}
EXP_EXACT={"ctd_summary_v4.md","ctd_query_errors_v4.log","ctd_overlap_stats_v2.csv","ctd_overlap_stats_v2.md","ctd_pair_shared_genes_v2.csv","results_group_only_all.csv","results_group_only_all_annotated.csv","results_group_only_selected.csv","results_group_only_selected_annotated.csv","results_platform_group_all.csv","results_platform_group_all_annotated.csv","results_platform_group_selected.csv","results_platform_group_selected_annotated.csv","pydeseq2_analysis_report.md","pydeseq2_console_output.txt","model_selection_comparison.csv","structured_group_comparison.csv","volcano_pydeseq2.png","geo_comparison.csv","GEO_comparison_clean.md","geo_search_log.md","GSE251778_counts_validation.md","group_platform_crosstab.csv","sample_map.csv","sample_map_random10.csv","sample_map_quality_console.txt","sample_map_quality_report.md","annotation_failure_breakdown.md","selected_failed_annotation_ensembl_retry.csv","common_35_annotated.csv","candidate_experiments.csv","supplementary_validation.txt","query_log_v1.md","gene_evidence_table_v2.csv","gene_evidence_notes_v2.md","figure_notes_v5.md","enrichr_summary_v2.md","enrichr_targeted_summary_v1.md","enrichr_log_v2.md","enrichr_targeted_log_v1.md","meta_check_log_v2.md","fig_string_network_D_v5.png","fig_kegg_pathway_matrix_E_v5.png","fig_string_seed_panels_F_v5.png","fig_matrix_C_evidence_v3.png","fig_network_A_geo_genes_v3.png","fig_network_B_prallethrin_pair_v3.png","network_edges_used_v3.csv","network_notes_v3.md"}
MISSING_NAMES=sorted(DATA_EXACT|OLD_EXACT|EXP_EXACT)
def excluded(n):return n in EXACT_EXCLUDE or any(fnmatch.fnmatch(n,p) for p in EXCLUDE_GLOBS)
def match(n,e,g):return n in e or any(fnmatch.fnmatch(n,p) for p in g)
REPO="repo";UNCLASS="repo_unclassified_v2.txt"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def add_error(rs,p,e):rs.append(["",p,os.path.getsize(p) if os.path.isfile(p) else 0,"","read_error",f"{type(e).__name__}: {e}"])
def copy1(src,dst,rs):
 try:
  if os.path.exists(dst):raise FileExistsError("destination collision: "+os.path.relpath(dst,REPO).replace(os.sep,"/"))
  n=os.path.getsize(src);d=sha(src);os.makedirs(os.path.dirname(dst),exist_ok=True);shutil.copy2(src,dst)
  if sha(dst)!=d:raise RuntimeError("SHA-256 mismatch after copy")
  rs.append([os.path.relpath(dst,REPO).replace(os.sep,"/"),src,n,d,"copied",""])
 except Exception as e:add_error(rs,src,e)
def main():
 if os.path.exists(REPO) or os.path.exists(UNCLASS):raise FileExistsError("Refusing to run: repo or repo_unclassified_v2.txt already exists")
 os.makedirs(REPO);[os.makedirs(os.path.join(REPO,d)) for d in ["data","experiment","experiment/failed_attempts","skill","report"]]
 rs=[];un=[];dirs_top=[]
 for n in sorted(os.listdir(".")):
  if n in {REPO,UNCLASS}:continue
  if os.path.isdir(n):
   if n not in {"failed_attempts","data","experiment","geo_sample_map_output"}:
    rs.append(["",n,0,"","excluded_by_rule","directory not copied"]);dirs_top.append(n)
   continue
  if not os.path.isfile(n):continue
  try:size=os.stat(n).st_size
  except Exception as e:add_error(rs,n,e);continue
  if excluded(n):rs.append(["",n,size,"","excluded_by_rule","course material or personal work product"]);continue
  if size>LIMIT:
   try:
    h=sha(n);rs.append(["",n,size,h,"not_copied_too_large",f"original={n}; size={size} bytes; sha256={h}; over 100 MB"])
   except Exception as e:add_error(rs,n,e)
   continue
  if n=="CTD_chem_gene_ixns.csv.gz":
   try:
    h=sha(n);rs.append(["",n,size,h,"excluded_by_rule",f"CTD original not copied; size={size} bytes; sha256={h}; URL={CTD_URL}"])
   except Exception as e:add_error(rs,n,e)
  elif match(n,DATA_EXACT,DATA_GLOBS):copy1(n,os.path.join(REPO,"data",n),rs)
  elif n in OLD_EXACT:copy1(n,os.path.join(REPO,"experiment","failed_attempts","older_versions",n),rs)
  elif n.endswith(".py") or n in EXP_EXACT:copy1(n,os.path.join(REPO,"experiment",n),rs)
  elif n=="search_log.md":pass
  else:un.append((n,size))
 excluded_folders=[];valid_failed=[]
 # Special project folders are handled explicitly after top-level classification.
 for n in os.listdir("data") if os.path.isdir("data") else []:
  src=os.path.join("data",n)
  if os.path.isfile(src):
   try:size=os.stat(src).st_size
   except Exception as e:add_error(rs,src,e);continue
   if size>LIMIT:
    try:h=sha(src);rs.append(["",src,size,h,"not_copied_too_large",f"original={n}; size={size} bytes; sha256={h}; over 100 MB"])
    except Exception as e:add_error(rs,src,e)
   else:copy1(src,os.path.join(REPO,"data",n),rs)
 for n in os.listdir("geo_sample_map_output") if os.path.isdir("geo_sample_map_output") else []:
  src=os.path.join("geo_sample_map_output",n)
  if os.path.isfile(src):
   try:size=os.stat(src).st_size
   except Exception as e:add_error(rs,src,e);continue
   if size>LIMIT:
    try:h=sha(src);rs.append(["",src,size,h,"not_copied_too_large",f"original={n}; size={size} bytes; sha256={h}; over 100 MB"])
    except Exception as e:add_error(rs,src,e)
   else:copy1(src,os.path.join(REPO,"experiment","geo_sample_map_output",n),rs)
 if os.path.isdir("experiment"):
  for n in os.listdir("experiment"):
   src=os.path.join("experiment",n)
   if n=="search_log.md" and os.path.isfile(src):copy1(src,os.path.join(REPO,"experiment","search_log.md"),rs)
   else:un.append(("experiment/"+n,os.path.getsize(src) if os.path.isfile(src) else 0))
 if os.path.isfile("search_log.md"):
  copy1("search_log.md",os.path.join(REPO,"experiment","failed_attempts","older_versions","search_log_2026-10-07_old.md"),rs)
 if os.path.isdir("failed_attempts"):
  for child in os.listdir("failed_attempts"):
   p=os.path.join("failed_attempts",child)
   if os.path.isdir(p) and child.startswith("repo_build_"):
    rs.append(["",p,0,"","excluded_by_rule","repo build leftovers, not part of analysis"]);excluded_folders.append(child);continue
   if os.path.isdir(p):valid_failed.append(child)
  old_names={r[0].split("/")[-1] for r in rs if r[0].startswith("experiment/failed_attempts/older_versions/")}
  for child in valid_failed:
   for root,dirs,fs in os.walk(os.path.join("failed_attempts",child)):
    for n in fs:
     rel=os.path.relpath(os.path.join(root,n),"failed_attempts").replace(os.sep,"/")
     if n in old_names and rel.startswith("older_versions/"):raise RuntimeError("partial repo left in place: older_versions folder collision "+rel)
     copy1(os.path.join(root,n),os.path.join(REPO,"experiment","failed_attempts",rel),rs)
 with open(UNCLASS,"w",encoding="utf-8") as f:
  for n,s in sorted(un):f.write(f"{n}\t{s} bytes\n")
 for n in MISSING_NAMES:
  if not os.path.exists(n):rs.append(["",n,0,"","missing_in_source","listed input not present"])
 if not os.path.exists("CTD_chem_gene_ixns.csv.gz"):rs.append(["","CTD_chem_gene_ixns.csv.gz",0,"","missing_in_source","CTD original not found in project folder"])
 open(os.path.join(REPO,"skill","README_skill_todo.md"),"w",encoding="utf-8").write("skill 작성 예정\n");open(os.path.join(REPO,"report","README_report_todo.md"),"w",encoding="utf-8").write("Solar Pro4가 생성한 보고서가 들어갈 자리\n")
 open(os.path.join(REPO,"README.md"),"w",encoding="utf-8").write("# Pyrethroid-related blood transcriptome genes: public-database evidence integration\n\n## Structure\n- `data/`: public database and public-list source tables.\n- `experiment/`: analysis scripts, results, logs, notes, and final figures.\n- `experiment/failed_attempts/`: older versions and copied failed-attempt history.\n- `skill/`: placeholder.\n- `report/`: Solar Pro4 report placeholder.\n\n## Data sources\nGEO GSE251778, CTD, STRING v12.5, KEGG REST, PubChem, Enrichr, and INCB lists. Access dates are in `experiment/search_log.md`. The CTD original is not included; its URL and SHA-256 are in the `note` column of `MANIFEST.csv`.\n\n## Reproduction\nTODO: skill 완성 후 작성\n")
 with open(os.path.join(REPO,"MANIFEST.csv"),"w",encoding="utf-8-sig",newline="") as f:w=csv.writer(f);w.writerow(["path_in_repo","source_name","size_bytes","sha256","status","note"]);w.writerows(rs)
 act=[]
 for root,ds,fs in os.walk(REPO):
  for n in fs:
   q=os.path.relpath(os.path.join(root,n),REPO).replace(os.sep,"/")
   if q in {"README.md","MANIFEST.csv"} or n.startswith("README_"):continue
   act.append(q)
 cp=[r[0] for r in rs if r[4]=="copied"]
 if sorted(act)!=sorted(cp):raise RuntimeError("partial repo left in place: path-set mismatch only_actual="+repr(sorted(set(act)-set(cp))[:10])+" only_manifest="+repr(sorted(set(cp)-set(act))[:10]))
 if any(r[4]=="read_error" for r in rs):raise RuntimeError("partial repo left in place: read_error="+repr([r[1] for r in rs if r[4]=="read_error"]))
 if any(r[4]=="copied" and int(r[2])>LIMIT for r in rs):raise RuntimeError("partial repo left in place: oversized copied file")
 total=sum(os.path.getsize(os.path.join(root,n)) for root,ds,fs in os.walk(REPO) for n in fs)
 print("folder_counts:");[print(d,sum(len(fs) for _,_,fs in os.walk(os.path.join(REPO,d)))) for d in ["data","experiment","experiment/failed_attempts","skill","report"]];print("repo_bytes:",total);print("path_sets:",len(act),len(cp));print("status_counts:",{s:sum(r[4]==s for r in rs) for s in ["copied","not_copied_too_large","excluded_by_rule","missing_in_source","read_error"]});print("not_copied_too_large:",[(r[1],r[2]) for r in rs if r[4]=="not_copied_too_large"]);print("top_level_dirs_excluded:",dirs_top);print("missing:",[r[1] for r in rs if r[4]=="missing_in_source"]);print("unclassified:",un)
 if os.path.isfile(os.path.join(REPO,"experiment","search_log.md")):
  print("search_log_lines:",sum(1 for _ in open(os.path.join(REPO,"experiment","search_log.md"),encoding="utf-8")));print("search_log_sha_equal:",sha(os.path.join(REPO,"experiment","search_log.md"))==sha("experiment/search_log.md"))
 print("data_files:",[r[0] for r in rs if r[0].startswith("data/")]);print("geo_sample_map_output_files:",[r[0] for r in rs if r[0].startswith("experiment/geo_sample_map_output/")])
if __name__=="__main__":
 try:main()
 except Exception:print(traceback.format_exc(),end="");raise
