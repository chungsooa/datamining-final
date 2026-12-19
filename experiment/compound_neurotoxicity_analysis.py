"""Analyze paired compound-exposure changes and map mixture evidence to AOPs.

Expected CSV files in data/ (see README section in the module docstring):
  measurements.csv, exposure_components.csv, chemical_targets.csv,
  target_pathways.csv, pathway_aops.csv
Optional: target_relations.csv for directed protein activation/inhibition.

Run: python compound_neurotoxicity_analysis.py --data data --out results

Mixture evidence scores are exploratory summaries, not synergy tests. A
pharmacological synergy analysis requires dose-response data for single agents
and mixtures, then an explicit reference model such as Bliss, Loewe, or HSA.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import seaborn as sns


REQUIRED = {
    "measurements": {"sample_id", "exposure_id", "phase", "feature_id", "feature_type", "value"},
    "components": {"exposure_id", "chemical_id", "dose", "unit"},
    "chemical_targets": {"chemical_id", "target_id", "activity_status", "confidence"},
    "target_pathways": {"target_id", "pathway_id", "pathway_name", "confidence"},
    "pathway_aops": {"pathway_id", "aop_id", "aop_name", "neurotoxicity_outcome", "confidence"},
}


def read_inputs(data_dir: Path) -> dict[str, pd.DataFrame]:
    filenames = {
        "measurements": "measurements.csv",
        "components": "exposure_components.csv",
        "chemical_targets": "chemical_targets.csv",
        "target_pathways": "target_pathways.csv",
        "pathway_aops": "pathway_aops.csv",
    }
    tables = {key: pd.read_csv(data_dir / name) for key, name in filenames.items()}
    for key, required in REQUIRED.items():
        missing = required - set(tables[key].columns)
        if missing:
            raise ValueError(f"{filenames[key]} missing columns: {sorted(missing)}")
    return tables


def paired_changes(measurements: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    m = measurements.copy()
    m["value"] = pd.to_numeric(m["value"], errors="coerce")
    wide = m.pivot_table(
        index=["sample_id", "exposure_id", "feature_id", "feature_type"],
        columns="phase", values="value", aggfunc="mean",
    ).reset_index()
    if not {"before", "after"}.issubset(wide.columns):
        raise ValueError("measurements.phase must contain both 'before' and 'after'.")
    wide["delta"] = wide["after"] - wide["before"]
    gene = wide["feature_type"].eq("gene_expression") & (wide["before"] > 0) & (wide["after"] > 0)
    wide["log2_fold_change"] = np.nan
    wide.loc[gene, "log2_fold_change"] = np.log2(wide.loc[gene, "after"] / wide.loc[gene, "before"])
    summary = wide.groupby(["exposure_id", "feature_id", "feature_type"], as_index=False).agg(
        n_pairs=("delta", "count"), mean_delta=("delta", "mean"),
        median_delta=("delta", "median"), sd_delta=("delta", "std"),
        mean_log2_fc=("log2_fold_change", "mean"),
    )
    return wide, summary


def best_pac50(assays: pd.DataFrame, out: Path) -> pd.DataFrame:
    if not {"endpoint", "value"}.issubset(assays.columns):
        return pd.DataFrame()
    rows = assays[
        assays["endpoint"].astype("string").str.upper().eq("PAC50")
        & pd.to_numeric(assays["value"], errors="coerce").notna()
    ].copy()
    if rows.empty:
        return rows
    rows["value"] = pd.to_numeric(rows["value"], errors="coerce")
    keys = ["chemical_id", "target_id"]
    cols = keys + [c for c in ["value", "activity_status", "confidence", "assay_id"] if c in rows]
    best = rows.sort_values("value", ascending=False).drop_duplicates(keys)[cols]
    best = best.rename(columns={"value": "best_pAC50"})
    best.to_csv(out / "best_pac50_by_chemical_target.csv", index=False)
    return best


def draw_change_bubbles(summary: pd.DataFrame, out: Path) -> None:
    data = summary.dropna(subset=["mean_delta"])
    if data.empty:
        return
    fig, ax = plt.subplots(figsize=(11, max(4, 0.42 * data.feature_id.nunique())))
    sns.scatterplot(data=data, x="mean_delta", y="feature_id", size="n_pairs",
                    hue="mean_delta", palette="vlag", sizes=(40, 350),
                    edgecolor="black", linewidth=0.3, ax=ax)
    ax.axvline(0, color="gray", lw=1, ls="--")
    ax.set(xlabel="Mean change (after − before)", ylabel="Feature",
           title="Paired molecular changes after exposure")
    fig.tight_layout(); fig.savefig(out / "exposure_change_bubble.png", dpi=180); plt.close(fig)


def draw_status_bubbles(assays: pd.DataFrame, out: Path) -> None:
    data = assays.copy()
    data["status_plot"] = data["activity_status"].fillna("Missing")
    data["confidence_plot"] = pd.to_numeric(data["confidence"], errors="coerce").fillna(0).clip(0, 1)
    dedup = [c for c in ["chemical_id", "target_id", "assay_id"] if c in data]
    if dedup:
        data = data.drop_duplicates(dedup)
    if data.empty:
        return
    fig, ax = plt.subplots(figsize=(12, max(4, 0.45 * data.target_id.nunique())))
    sns.scatterplot(data=data, x="chemical_id", y="target_id", hue="status_plot",
                    size="confidence_plot", sizes=(30, 260), alpha=.8, ax=ax)
    ax.tick_params(axis="x", labelrotation=45)
    ax.set(xlabel="Chemical", ylabel="Target", title="Assay availability and confidence")
    fig.tight_layout(); fig.savefig(out / "assay_status_confidence.png", dpi=180); plt.close(fig)


def build_network(tables: dict[str, pd.DataFrame], out: Path, data_dir: Path) -> None:
    components, assays = tables["components"], tables["chemical_targets"]
    pathways, aops = tables["target_pathways"], tables["pathway_aops"]
    graph = nx.DiGraph()
    for r in components.itertuples(index=False):
        graph.add_node(r.exposure_id, kind="exposure")
        graph.add_node(r.chemical_id, kind="chemical")
        graph.add_edge(r.exposure_id, r.chemical_id, relation="contains")
    for r in assays.itertuples(index=False):
        if pd.notna(r.target_id):
            graph.add_node(r.target_id, kind="target")
            graph.add_edge(r.chemical_id, r.target_id,
                           relation=getattr(r, "activity_status", "unknown"),
                           confidence=getattr(r, "confidence", np.nan))
    for r in pathways.itertuples(index=False):
        graph.add_node(r.pathway_id, kind="pathway", label=r.pathway_name)
        graph.add_edge(r.target_id, r.pathway_id,
                       relation=getattr(r, "role", "associated_with"),
                       confidence=getattr(r, "confidence", np.nan))
    for r in aops.itertuples(index=False):
        graph.add_node(r.aop_id, kind="aop", label=f"{r.aop_name}\n{r.neurotoxicity_outcome}")
        graph.add_edge(r.pathway_id, r.aop_id, relation="linked_to_aop",
                       confidence=getattr(r, "confidence", np.nan))
    relation_path = data_dir / "target_relations.csv"
    if relation_path.exists():
        relations = pd.read_csv(relation_path)
        for r in relations.itertuples(index=False):
            graph.add_node(r.source_target, kind="target")
            graph.add_node(r.target_target, kind="target")
            graph.add_edge(r.source_target, r.target_target,
                           relation=r.effect, confidence=getattr(r, "confidence", np.nan))
    if not graph:
        return
    pos = nx.spring_layout(graph, seed=7, k=.8)
    colors = {"exposure": "#666666", "chemical": "#E69F00", "target": "#56B4E9",
              "pathway": "#009E73", "aop": "#CC79A7"}
    labels = {n: graph.nodes[n].get("label", str(n)) for n in graph}
    fig, ax = plt.subplots(figsize=(15, 11))
    nx.draw_networkx_nodes(graph, pos, node_color=[colors.get(graph.nodes[n].get("kind"), "#BBBBBB") for n in graph],
                           node_size=850, alpha=.9, ax=ax)
    nx.draw_networkx_labels(graph, pos, labels=labels, font_size=8, ax=ax)
    nx.draw_networkx_edges(graph, pos, arrows=True, arrowsize=13, edge_color="#777777", ax=ax)
    edge_labels = {(u, v): d.get("relation", "") for u, v, d in graph.edges(data=True)}
    nx.draw_networkx_edge_labels(graph, pos, edge_labels=edge_labels, font_size=7, ax=ax)
    ax.set_title("Chemical–target–pathway–neurotoxicity AOP network"); ax.axis("off")
    fig.tight_layout(); fig.savefig(out / "compound_target_pathway_aop_network.png", dpi=180); plt.close(fig)


def run(data_dir: Path, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    t = read_inputs(data_dir)
    _, changes = paired_changes(t["measurements"])
    changes.to_csv(out / "exposure_changes.csv", index=False)

    assays = t["chemical_targets"].copy()
    assays["confidence"] = pd.to_numeric(assays["confidence"], errors="coerce").clip(0, 1)
    best_pac50(assays, out)
    (assays.groupby(["chemical_id", "target_id", "activity_status"], dropna=False)
     .agg(n_records=("activity_status", "size"), mean_confidence=("confidence", "mean"))
     .reset_index().to_csv(out / "target_availability.csv", index=False))

    evidence = t["components"].merge(assays, on="chemical_id", how="left")
    evidence["dose_numeric"] = pd.to_numeric(evidence["dose"], errors="coerce")
    evidence["exploratory_weight"] = evidence["dose_numeric"].fillna(0) * evidence["confidence"].fillna(0)
    (evidence.groupby(["exposure_id", "target_id"], dropna=False)
     .agg(n_component_evidences=("chemical_id", "count"), n_chemicals=("chemical_id", "nunique"),
          weighted_evidence=("exploratory_weight", "sum"),
          chemical_ids=("chemical_id", lambda s: ";".join(sorted(set(s.dropna())))),
          statuses=("activity_status", lambda s: ";".join(sorted(set(s.dropna().astype(str))))))
     .reset_index().to_csv(out / "mixture_target_evidence.csv", index=False))
    (evidence.dropna(subset=["target_id"]).groupby(["exposure_id", "target_id"])
     .agg(n_chemicals=("chemical_id", "nunique"),
          chemicals=("chemical_id", lambda s: ";".join(sorted(set(s)))),
          statuses=("activity_status", lambda s: ";".join(sorted(set(s.dropna().astype(str))))),
          mean_confidence=("confidence", "mean"))
     .reset_index().query("n_chemicals > 1").to_csv(out / "mixture_shared_targets.csv", index=False))
    (evidence.merge(t["target_pathways"], on="target_id", how="left", suffixes=("", "_pathway"))
     .merge(t["pathway_aops"], on="pathway_id", how="left", suffixes=("", "_aop"))
     .to_csv(out / "compound_pathway_aop_evidence.csv", index=False))

    draw_change_bubbles(changes, out)
    draw_status_bubbles(assays, out)
    build_network(t, out, data_dir)
    print(f"Done. Results saved to {out.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"), help="Directory containing input CSV files")
    parser.add_argument("--out", type=Path, default=Path("results"), help="Output directory")
    args = parser.parse_args()
    run(args.data, args.out)
