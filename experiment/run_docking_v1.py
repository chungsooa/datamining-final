"""Dock the five study compounds and three controls into two human enzymes.

The procedure is the same for both enzymes, which is the point: CYP2C19 is
here to test whether the pattern seen at CYP3A4 survives at the enzyme the
literature calls the main clearance route for these compounds (Hedges et al.,
2019, Xenobiotica, PMID 29779438).

Each enzyme is treated in two steps.

  1. Re-docking check. The co-crystallised ligand is docked back into its own
     site and the pose is compared with the crystal pose. If the procedure
     cannot put a ligand back where the crystallographer found it, nothing it
     says about other ligands is worth much. The check is run at all three
     seeds, and both the top-scored pose and the closest pose of the nine are
     reported, because they answer different questions: whether the search
     finds the pose at all, and whether the score picks it.

  2. Production runs. Every ligand, three seeds, same box, same settings.
     Three runs are not an error bar on the physics. They measure how much of
     the number comes from the stochastic search, and nothing else.

Scores from the two enzymes may not be compared with each other. They come
from different structures, different boxes and different site volumes, and
AutoDock Vina's score is not calibrated across targets. Comparison is within
one enzyme only. The same rule is written into the figure caption and into
SKILL.md.

Needs: vina on PATH (AutoDock Vina 1.2.x). See requirements.txt.

Inputs (../data): docking_inputs_v1.csv, docking/*.pdbqt
Outputs (../data): docking_results_v1.csv, docking_summary_v1.csv,
  docking_redock_validation_v1.csv, docking/poses/*.pdbqt
Log (cwd): docking_log_v1.md
"""

import csv
import math
import os
import re
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
WORK = os.path.join(DATA, "docking")
POSES = os.path.join(WORK, "poses")

SEEDS = [1, 2, 3]
EXHAUSTIVENESS = 16
NUM_MODES = 9
RMSD_PASS_A = 2.0          # the usual criterion for a re-docking check

RECEPTORS = [
    {"enzyme": "CYP3A4", "pdb": "3NXU", "box_edge": 24,
     "centre": (36.686, -15.694, 29.691), "reference": "RIT"},
    {"enzyme": "CYP2C19", "pdb": "4GQS", "box_edge": 22,
     "centre": (-80.543, 22.473, -43.355), "reference": "0XV"},
]

OUTPUTS = ["docking_results_v1.csv", "docking_summary_v1.csv",
           "docking_redock_validation_v1.csv"]


def read_csv(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(name, rows):
    with open(os.path.join(DATA, name), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def heavy_models(path):
    """Heavy-atom coordinates per model, in file order."""
    models, cur = [], []
    for line in open(path):
        if line.startswith(("ATOM", "HETATM")):
            el = (line[77:79].strip() or line[12:16].strip()[:1]).upper()
            if el.startswith("H"):
                continue
            cur.append((float(line[30:38]), float(line[38:46]),
                        float(line[46:54])))
        elif line.startswith("ENDMDL"):
            models.append(cur)
            cur = []
    if cur:
        models.append(cur)
    return models


def rmsd(a, b):
    """Heavy-atom RMSD, atoms matched by file order.

    The docked file is written from the input file, so atom i is atom i. No
    symmetry correction is applied: a ring flip that leaves the molecule in
    the same place still counts as a difference here, so these values are an
    upper bound on the real deviation. The log says so.
    """
    n = min(len(a), len(b))
    s = sum((a[i][0] - b[i][0]) ** 2 + (a[i][1] - b[i][1]) ** 2
            + (a[i][2] - b[i][2]) ** 2 for i in range(n))
    return math.sqrt(s / n)


def vina_version():
    out = subprocess.run(["vina", "--version"], capture_output=True, text=True)
    return out.stdout.strip().splitlines()[0] if out.stdout else "unknown"


def run_vina(receptor, ligand, centre, edge, seed, out_path):
    cmd = ["vina", "--receptor", receptor, "--ligand", ligand,
           "--center_x", str(centre[0]), "--center_y", str(centre[1]),
           "--center_z", str(centre[2]),
           "--size_x", str(edge), "--size_y", str(edge), "--size_z", str(edge),
           "--seed", str(seed), "--exhaustiveness", str(EXHAUSTIVENESS),
           "--num_modes", str(NUM_MODES), "--out", out_path]
    t0 = time.time()
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError("vina failed: " + (out.stderr or out.stdout)[-500:])
    affinities = [float(m.group(1)) for m in
                  re.finditer(r"^\s+\d+\s+(-?\d+\.\d+)\s", out.stdout,
                              re.MULTILINE)]
    return affinities, round(time.time() - t0, 1)


def main():
    if any(os.path.exists(os.path.join(DATA, n)) for n in OUTPUTS) \
            and "--overwrite" not in sys.argv:
        print("STOP: docking outputs already exist. Re-run with --overwrite "
              "if that is what you intend.")
        return 1
    os.makedirs(POSES, exist_ok=True)
    version = vina_version()
    print(f"engine: {version}")
    print(f"settings: exhaustiveness {EXHAUSTIVENESS}, {NUM_MODES} modes, "
          f"seeds {SEEDS}")

    ligands = read_csv("docking_inputs_v1.csv")
    print(f"ligands read from docking_inputs_v1.csv: {len(ligands)}")

    # ---- 1. re-docking check ---------------------------------------------
    valid_rows = []
    print("\nre-docking check")
    for rec in RECEPTORS:
        receptor = os.path.join(WORK, f"{rec['pdb']}_receptor.pdbqt")
        ref_q = os.path.join(WORK, f"{rec['pdb']}_reference_ligand.pdbqt")
        crystal = heavy_models(ref_q)[0]
        for seed in SEEDS:
            out_path = os.path.join(POSES,
                                    f"redock_{rec['pdb']}_seed{seed}.pdbqt")
            aff, secs = run_vina(receptor, ref_q, rec["centre"],
                                 rec["box_edge"], seed, out_path)
            poses = heavy_models(out_path)
            rmsds = [rmsd(crystal, p) for p in poses]
            best_i = min(range(len(rmsds)), key=lambda i: rmsds[i])
            row = {
                "enzyme": rec["enzyme"], "pdb": rec["pdb"],
                "reference_ligand": rec["reference"],
                "heavy_atoms": len(crystal), "seed": seed,
                "exhaustiveness": EXHAUSTIVENESS,
                "top_pose_affinity_kcal_per_mol": aff[0],
                "top_pose_rmsd_a": round(rmsds[0], 2),
                "closest_pose_rmsd_a": round(rmsds[best_i], 2),
                "rank_of_closest_pose": best_i + 1,
                "top_pose_under_2a": "yes" if rmsds[0] <= RMSD_PASS_A else "no",
                "any_pose_under_2a": "yes" if min(rmsds) <= RMSD_PASS_A else "no",
                "seconds": secs,
            }
            valid_rows.append(row)
            print(f"  {rec['enzyme']:8} seed {seed}  top pose RMSD "
                  f"{row['top_pose_rmsd_a']:5} A  closest "
                  f"{row['closest_pose_rmsd_a']:5} A at rank "
                  f"{row['rank_of_closest_pose']}  ({secs}s)")

    # ---- 2. production runs ----------------------------------------------
    rows = []
    print("\nproduction runs")
    for rec in RECEPTORS:
        receptor = os.path.join(WORK, f"{rec['pdb']}_receptor.pdbqt")
        for lig in ligands:
            stem = lig["ligand"].replace(" ", "_").replace("-", "_")
            lig_q = os.path.join(WORK, stem + ".pdbqt")
            for seed in SEEDS:
                out_path = os.path.join(
                    POSES, f"{rec['pdb']}_{stem}_seed{seed}.pdbqt")
                aff, secs = run_vina(receptor, lig_q, rec["centre"],
                                     rec["box_edge"], seed, out_path)
                rows.append({
                    "enzyme": rec["enzyme"], "pdb": rec["pdb"],
                    "ligand": lig["ligand"], "pubchem_cid": lig["pubchem_cid"],
                    "role": lig["role"], "control_for": lig["control_for"],
                    "heavy_atoms": lig["heavy_atoms"],
                    "rotatable_bonds": lig["rotatable_bonds"],
                    "seed": seed, "exhaustiveness": EXHAUSTIVENESS,
                    "box_edge_a": rec["box_edge"],
                    "best_affinity_kcal_per_mol": aff[0],
                    "worst_reported_mode_kcal_per_mol": aff[-1],
                    "modes_returned": len(aff),
                    "seconds": secs,
                    "engine": version,
                })
                print(f"  {rec['enzyme']:8} {lig['ligand']:20} seed {seed}  "
                      f"best {aff[0]:7.2f} kcal/mol  ({secs}s)")

    # ---- 3. per ligand and enzyme ----------------------------------------
    summary = []
    for rec in RECEPTORS:
        for lig in ligands:
            vals = [r["best_affinity_kcal_per_mol"] for r in rows
                    if r["enzyme"] == rec["enzyme"]
                    and r["ligand"] == lig["ligand"]]
            summary.append({
                "enzyme": rec["enzyme"], "pdb": rec["pdb"],
                "ligand": lig["ligand"], "role": lig["role"],
                "control_for": lig["control_for"],
                "runs": len(vals),
                "mean_best_affinity_kcal_per_mol": round(
                    statistics.fmean(vals), 2),
                "sd_across_seeds": round(statistics.pstdev(vals), 3),
                "min_kcal_per_mol": min(vals), "max_kcal_per_mol": max(vals),
                "spread_kcal_per_mol": round(max(vals) - min(vals), 2),
            })

    print("\nvalidation")
    print(f"  re-docking rows            {len(valid_rows)} "
          f"(expected {len(RECEPTORS) * len(SEEDS)})")
    print(f"  production rows            {len(rows)} "
          f"(expected {len(RECEPTORS) * len(ligands) * len(SEEDS)})")
    print(f"  summary rows               {len(summary)}")
    worst = max(s["spread_kcal_per_mol"] for s in summary)
    print(f"  largest spread across seeds {worst} kcal/mol")
    for rec in RECEPTORS:
        pos = [s for s in summary if s["enzyme"] == rec["enzyme"]
               and s["control_for"] == rec["enzyme"]]
        neg = [s for s in summary if s["enzyme"] == rec["enzyme"]
               and s["role"] == "negative control"]
        if pos and neg:
            print(f"  {rec['enzyme']}: positive control "
                  f"{pos[0]['mean_best_affinity_kcal_per_mol']}, negative "
                  f"control {neg[0]['mean_best_affinity_kcal_per_mol']} "
                  f"kcal/mol")

    write_csv("docking_results_v1.csv", rows)
    write_csv("docking_summary_v1.csv", summary)
    write_csv("docking_redock_validation_v1.csv", valid_rows)
    print(f"\nwrote data/docking_results_v1.csv ({len(rows)} rows), "
          f"docking_summary_v1.csv ({len(summary)}), "
          f"docking_redock_validation_v1.csv ({len(valid_rows)})")

    write_log(version, valid_rows, summary, rows)
    print("wrote experiment/docking_log_v1.md")
    return 0


def write_log(version, valid_rows, summary, rows):
    L = []
    L.append("# Docking: two enzymes, same procedure\n")
    L.append(f"Engine: {version}. Exhaustiveness {EXHAUSTIVENESS}, "
             f"{NUM_MODES} modes, seeds {SEEDS}. Receptor rigid, ligand "
             f"flexible. Written by `experiment/run_docking_v1.py`.\n")

    L.append("\n## Re-docking check\n")
    L.append("| enzyme | PDB | seed | top pose RMSD (A) | closest pose RMSD "
             "(A) | rank of closest | top pose under 2 A |")
    L.append("|---|---|---|---|---|---|---|")
    for r in valid_rows:
        L.append(f"| {r['enzyme']} | {r['pdb']} | {r['seed']} | "
                 f"{r['top_pose_rmsd_a']} | {r['closest_pose_rmsd_a']} | "
                 f"{r['rank_of_closest_pose']} | {r['top_pose_under_2a']} |")
    by_enz = {}
    for r in valid_rows:
        by_enz.setdefault(r["enzyme"], []).append(r)
    L.append("")
    for enz, rs in by_enz.items():
        passed = sum(1 for r in rs if r["top_pose_under_2a"] == "yes")
        found = sum(1 for r in rs if r["any_pose_under_2a"] == "yes")
        L.append(f"- **{enz}**: the top-scored pose is within 2 A of the "
                 f"crystal pose in {passed} of {len(rs)} runs, and some pose "
                 f"in the returned set is within 2 A in {found} of {len(rs)}.")
    L.append("")
    L.append("RMSD is computed over heavy atoms matched by file order, with "
             "no symmetry correction, so a ring flip that leaves the molecule "
             "in place still counts as a deviation. These values are an upper "
             "bound.")

    L.append("\n## Mean score per ligand, by enzyme\n")
    L.append("| enzyme | ligand | role | mean best affinity (kcal/mol) | SD "
             "across 3 seeds | spread |")
    L.append("|---|---|---|---|---|---|")
    for s in summary:
        L.append(f"| {s['enzyme']} | {s['ligand']} | {s['role']} | "
                 f"{s['mean_best_affinity_kcal_per_mol']} | "
                 f"{s['sd_across_seeds']} | {s['spread_kcal_per_mol']} |")

    L.append("\n## Self-check\n")
    L.append("| check | expected | found |")
    L.append("|---|---|---|")
    L.append(f"| production runs | {len(RECEPTORS)} enzymes x 8 ligands x "
             f"{len(SEEDS)} seeds = {len(RECEPTORS) * 8 * len(SEEDS)} | "
             f"{len(rows)} |")
    L.append(f"| re-docking runs | {len(RECEPTORS) * len(SEEDS)} | "
             f"{len(valid_rows)} |")
    L.append(f"| largest spread across seeds | under 1.0 kcal/mol is steady | "
             f"{max(s['spread_kcal_per_mol'] for s in summary)} kcal/mol |")
    for rec in RECEPTORS:
        pos = [s for s in summary if s["enzyme"] == rec["enzyme"]
               and s["control_for"] == rec["enzyme"]]
        neg = [s for s in summary if s["enzyme"] == rec["enzyme"]
               and s["role"] == "negative control"]
        if pos and neg:
            ok = (pos[0]["mean_best_affinity_kcal_per_mol"]
                  < neg[0]["mean_best_affinity_kcal_per_mol"])
            L.append(f"| {rec['enzyme']}: positive control scores below the "
                     f"negative control | yes | "
                     f"{'yes' if ok else 'no'} "
                     f"({pos[0]['mean_best_affinity_kcal_per_mol']} vs "
                     f"{neg[0]['mean_best_affinity_kcal_per_mol']}) |")

    L.append("\n## Caveats that must reach the report\n")
    L.append("1. **The two enzymes may not be compared with each other.** "
             "Different structures, different box volumes, different "
             "resolutions. AutoDock Vina's score is not calibrated across "
             "targets, so the only comparison this run supports is between "
             "compounds inside one enzyme.")
    L.append("2. **A docking score is a prediction, not a measurement.** "
             "Everywhere else in this report, *measured* means a value "
             "somebody recorded from an experiment. These numbers are "
             "computed here, and the verb for them is *predicted*. They "
             "belong with the hypothesis, not with the evidence.")
    L.append("3. **Three seeds measure the search, not the chemistry.** The "
             "spread between seeds says how stable the number is under the "
             "stochastic search. It is not an experimental error bar and does "
             "not become one by being plotted as one.")
    L.append("4. **The receptor is rigid and the haem iron is an ordinary "
             "atom.** Azole inhibitors such as ketoconazole bind CYP3A4 by "
             "coordinating that iron, which this scoring function does not "
             "model, so the positive control is scored for shape and contact "
             "rather than for the bond that makes it potent.")
    L.append("5. **The permethrin entry carries no stereochemistry** (PubChem "
             "CID 40326), so these runs cannot distinguish cis- from "
             "trans-permethrin, which PMID 29537356 reports take different "
             "clearance routes in human liver.")
    L.append("6. **One decoy is a weak negative control.** D-glucose was not "
             "tested against either enzyme by anyone; it is included as a "
             "floor for the score.")
    with open(os.path.join(HERE, "docking_log_v1.md"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")


if __name__ == "__main__":
    sys.exit(main())
