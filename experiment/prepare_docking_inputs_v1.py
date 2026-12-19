"""Build the receptor and ligand files for the docking experiment.

Two human enzymes are docked, not one. CYP3A4 is the enzyme the rest of this
report is built around. CYP2C19 is here because Hedges et al., 2019
(Xenobiotica, PMID 29779438) measured the highest intrinsic clearance of
permethrin and deltamethrin at CYP2C19, not CYP3A4. Running the same procedure
at the enzyme the literature calls the main route is the test of whether the
argument depends on the enzyme that was chosen.

What this script writes, per enzyme:

  receptor   chain A of the crystal structure, waters and crystallisation
             additives removed, the haem kept because it forms the floor of
             the active site, polar hydrogens added at pH 7.4
  reference  the co-crystallised ligand, pulled out of the same chain, which
             is what the re-docking check in run_docking_v1.py aims at
  box        centred on that ligand, 24 A on a side for CYP3A4 and 22 A for
             CYP2C19, which covers the active site of each

and, per ligand, a 3D conformer built from the PubChem SMILES with a fixed
random seed so the file is the same on every run.

The compound CIDs are the ones this project already resolved, in
`data/pubchem_cid_map_v1.csv`, so the docked molecule and the assay records
refer to the same PubChem entry.

Needs: rdkit, openbabel (obabel on PATH). See requirements.txt.

Outputs (../data): docking_inputs_v1.csv, docking/*.pdbqt, docking/*.pdb
Log (cwd): docking_inputs_log_v1.md
"""

import csv
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
WORK = os.path.join(DATA, "docking")
PUG = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/"
RCSB = "https://files.rcsb.org/download/"

# Structure choice. Both are human, both carry a ligand in the active site so
# that the procedure can be checked by re-docking it, and chain A is used in
# both. The box edge is set by hand from the span of the co-crystal ligand
# plus clearance, and is written here rather than computed so that it cannot
# drift between runs.
RECEPTORS = [
    {"enzyme": "CYP3A4", "pdb": "3NXU", "chain": "A", "ligand": "RIT",
     "resolution_a": "2.00", "box_edge": 24,
     "ligand_name": "ritonavir",
     "why": "human CYP3A4 with a ligand bound in the active site at 2.00 A"},
    {"enzyme": "CYP2C19", "pdb": "4GQS", "chain": "A", "ligand": "0XV",
     "resolution_a": "2.87", "box_edge": 22,
     "ligand_name": "(2-methyl-1-benzofuran-3-yl)(4-hydroxy-3,5-dimethyl"
                    "phenyl)methanone",
     "why": "the human CYP2C19 structure with an inhibitor bound at 2.87 A"},
]

# Ligands. The five study compounds carry the CIDs already recorded in
# pubchem_cid_map_v1.csv. The controls are named with the measurement that
# makes them controls, so that the choice can be checked rather than taken on
# trust. A positive control that nobody measured is not a control.
LIGANDS = [
    {"name": "permethrin", "cid": 40326, "role": "study compound",
     "control_for": "NA", "evidence": "NA", "evidence_pmid": "NA"},
    {"name": "deltamethrin", "cid": 40585, "role": "study compound",
     "control_for": "NA", "evidence": "NA", "evidence_pmid": "NA"},
    {"name": "bifenthrin", "cid": 6442842, "role": "study compound",
     "control_for": "NA", "evidence": "NA", "evidence_pmid": "NA"},
    {"name": "piperonyl butoxide", "cid": 5794, "role": "study compound",
     "control_for": "NA", "evidence": "NA", "evidence_pmid": "NA"},
    {"name": "prallethrin", "cid": 9839306, "role": "study compound",
     "control_for": "NA", "evidence": "NA", "evidence_pmid": "NA"},
    {"name": "ketoconazole", "cid": 47576, "role": "positive control",
     "control_for": "CYP3A4",
     "evidence": "most potent inhibitor of midazolam alpha-hydroxylation in "
                 "human liver microsomes, IC50 0.12 uM",
     "evidence_pmid": "10563513"},
    {"name": "ticlopidine", "cid": 5472, "role": "positive control",
     "control_for": "CYP2C19",
     "evidence": "potent inhibitor of CYP2C19 in human liver microsomes, "
                 "Ki 3.7 uM; weak on CYP2C9, Ki 38.8 uM",
     "evidence_pmid": "9390115"},
    {"name": "D-glucose", "cid": 5793, "role": "negative control",
     "control_for": "both",
     "evidence": "hydrophilic sugar with no reported inhibition of either "
                 "enzyme; included as a floor for the score, not as a "
                 "measured non-binder",
     "evidence_pmid": "NA"},
]

DROP_RESIDUES = {"HOH", "DMS", "GOL", "EDO", "SO4", "PO4", "CL", "NA", "ACT"}


def fetch(url, path, binary=False):
    if os.path.exists(path):
        return False
    req = urllib.request.Request(url, headers={"User-Agent":
                                               "docking-prep/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    mode = "wb" if binary else "w"
    with open(path, mode) as f:
        f.write(data if binary else data.decode("utf-8"))
    return True


def smiles_for(cid):
    url = (PUG + f"compound/cid/{cid}/property/SMILES,IsomericSMILES,"
                 f"MolecularFormula/JSON")
    with urllib.request.urlopen(url, timeout=60) as r:
        p = json.load(r)["PropertyTable"]["Properties"][0]
    return (p.get("SMILES") or p.get("IsomericSMILES"),
            p.get("MolecularFormula"))


def split_structure(spec):
    """Chain A protein plus haem into one file, the co-crystal ligand into
    another. Waters and crystallisation additives are dropped: they are not
    part of the site, and leaving them in would block it."""
    src = os.path.join(WORK, spec["pdb"] + ".pdb")
    rec_lines, lig_lines = [], []
    for line in open(src):
        if not line.startswith(("ATOM", "HETATM")):
            continue
        if line[16] not in (" ", "A"):      # alternate location
            continue
        if line[21] != spec["chain"]:
            continue
        res = line[17:20].strip()
        if res in DROP_RESIDUES:
            continue
        (lig_lines if res == spec["ligand"] else rec_lines).append(line)
    rec = os.path.join(WORK, f"{spec['pdb']}_receptor.pdb")
    ref = os.path.join(WORK, f"{spec['pdb']}_reference_ligand.pdb")
    with open(rec, "w") as f:
        f.write("".join(rec_lines) + "END\n")
    with open(ref, "w") as f:
        f.write("".join(lig_lines) + "END\n")

    xyz = [[float(l[30 + 8 * i:38 + 8 * i]) for i in range(3)]
           for l in lig_lines]
    centre = [round(sum(v[i] for v in xyz) / len(xyz), 3) for i in range(3)]
    span = [round(max(v[i] for v in xyz) - min(v[i] for v in xyz), 1)
            for i in range(3)]
    return rec, ref, centre, span, len(rec_lines), len(lig_lines)


def obabel(args):
    out = subprocess.run(["obabel"] + args, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError("obabel failed: " + out.stderr[-400:])
    return out.stderr.strip().splitlines()[-1] if out.stderr else ""


def build_ligand(name, smiles, path_sdf, path_pdbqt):
    """SMILES to a 3D conformer to pdbqt, with the embedding seed fixed."""
    from rdkit import Chem
    from rdkit.Chem import AllChem
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise RuntimeError(f"RDKit could not read the SMILES for {name}")
    mol = Chem.AddHs(mol)
    params = AllChem.ETKDGv3()
    params.randomSeed = 20261219        # fixed: the conformer must not drift
    if AllChem.EmbedMolecule(mol, params) != 0:
        raise RuntimeError(f"no conformer could be embedded for {name}")
    AllChem.MMFFOptimizeMolecule(mol, maxIters=2000)
    Chem.MolToMolFile(mol, path_sdf)
    obabel([path_sdf, "-O", path_pdbqt])
    heavy = sum(1 for a in mol.GetAtoms() if a.GetSymbol() != "H")
    rot = AllChem.CalcNumRotatableBonds(mol)
    return heavy, rot


def main():
    os.makedirs(WORK, exist_ok=True)
    rows, notes = [], []

    print("receptors")
    for spec in RECEPTORS:
        pdb = os.path.join(WORK, spec["pdb"] + ".pdb")
        got = fetch(RCSB + spec["pdb"] + ".pdb", pdb)
        rec, ref, centre, span, n_rec, n_lig = split_structure(spec)
        rec_q = os.path.join(WORK, f"{spec['pdb']}_receptor.pdbqt")
        ref_q = os.path.join(WORK, f"{spec['pdb']}_reference_ligand.pdbqt")
        obabel([rec, "-O", rec_q, "-xr", "-p", "7.4"])
        obabel([ref, "-O", ref_q, "-p", "7.4"])
        spec["centre"] = centre
        print(f"  {spec['enzyme']:8} {spec['pdb']} chain {spec['chain']} "
              f"{'(downloaded)' if got else '(cached)':13} "
              f"receptor atoms {n_rec:5}  ligand atoms {n_lig:3}  "
              f"centre {centre}  ligand span {span}  box {spec['box_edge']} A")
        notes.append(
            f"| {spec['enzyme']} | {spec['pdb']} | {spec['resolution_a']} | "
            f"{spec['ligand']} ({spec['ligand_name']}) | {n_rec} | {n_lig} | "
            f"{centre[0]}, {centre[1]}, {centre[2]} | {spec['box_edge']} |")

    print("\nligands")
    for lig in LIGANDS:
        smiles, formula = smiles_for(lig["cid"])
        stem = lig["name"].replace(" ", "_").replace("-", "_")
        sdf = os.path.join(WORK, stem + ".sdf")
        pq = os.path.join(WORK, stem + ".pdbqt")
        heavy, rot = build_ligand(lig["name"], smiles, sdf, pq)
        rows.append({"ligand": lig["name"], "pubchem_cid": lig["cid"],
                     "molecular_formula": formula, "smiles": smiles,
                     "heavy_atoms": heavy, "rotatable_bonds": rot,
                     "role": lig["role"], "control_for": lig["control_for"],
                     "control_evidence": lig["evidence"],
                     "control_evidence_pmid": lig["evidence_pmid"],
                     "pdbqt": os.path.relpath(pq, DATA)})
        print(f"  {lig['name']:20} CID {lig['cid']:<9} {formula:14} "
              f"heavy {heavy:3}  rotatable {rot:3}  {lig['role']}")

    with open(os.path.join(DATA, "docking_inputs_v1.csv"), "w",
              encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\nwrote data/docking_inputs_v1.csv: {len(rows)} ligands")

    with open(os.path.join(HERE, "docking_inputs_log_v1.md"), "w",
              encoding="utf-8") as f:
        f.write("# Docking inputs\n\n")
        f.write("Written by `experiment/prepare_docking_inputs_v1.py`.\n\n")
        f.write("## Structures\n\n")
        f.write("| enzyme | PDB | resolution (A) | co-crystal ligand | "
                "receptor atoms | ligand atoms | box centre (x, y, z) | "
                "box edge (A) |\n")
        f.write("|---|---|---|---|---|---|---|---|\n")
        f.write("\n".join(notes) + "\n\n")
        f.write("Chain A in both. Waters, DMSO and glycerol removed; the haem "
                "kept, because it forms the floor of the active site and a "
                "box without it is not the site. Polar hydrogens added at pH "
                "7.4 by Open Babel.\n\n")
        f.write("## Why two enzymes\n\n")
        f.write("CYP3A4 is the enzyme the rest of this report is built "
                "around. CYP2C19 is here because Hedges et al., 2019 "
                "(Xenobiotica, PMID 29779438) measured the highest intrinsic "
                "clearance of permethrin and deltamethrin at CYP2C19 rather "
                "than CYP3A4. If the pattern across compounds only appears at "
                "the enzyme this project chose first, that is worth "
                "knowing.\n\n")
        f.write("## Controls\n\n")
        f.write("| ligand | role | for | evidence | PMID |\n|---|---|---|---|---|\n")
        for r in rows:
            if r["role"] != "study compound":
                f.write(f"| {r['ligand']} | {r['role']} | {r['control_for']} | "
                        f"{r['control_evidence']} | {r['control_evidence_pmid']} |\n")
        f.write("\nThe negative control is a floor, not a measured "
                "non-binder: no assay in this project tested D-glucose "
                "against either enzyme. One decoy is a weak negative control "
                "and the report says so.\n\n")
        f.write("## Caveats that must reach the report\n\n")
        f.write("1. The PubChem entry for permethrin (CID 40326) carries no "
                "stereochemistry, so the docked molecule is not cis- or "
                "trans-permethrin. PMID 29537356 reports that the human "
                "clearance route differs between the two isomers, so this "
                "run cannot speak to that difference.\n")
        f.write("2. A conformer built from SMILES is one low-energy "
                "structure, not the bound conformation, and the receptor is "
                "held rigid. Both approximations favour ligands that fit the "
                "crystal conformation of the site.\n")
        f.write("3. The haem iron is treated as an ordinary atom type by "
                "AutoDock Vina. Coordination to the iron, which is how azole "
                "inhibitors such as ketoconazole actually bind CYP3A4, is "
                "not modelled.\n")
    print("wrote experiment/docking_inputs_log_v1.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
