# Report figures log v1

- date: 2026-12-19
- matplotlib: 3.11.2
- figures built: 7

## Built

- `fig_01_db_coverage.png`
- `fig_02_psychiatric_landscape.png`
- `fig_03_variability.png`
- `fig_04_mechanism_chain.png`
- `fig_05_integration_map.png`
- `fig_06_literature_support.png`
- `fig_07_combination_axes.png`

## Skipped, input not collected yet

None.

## Design rules applied

- Magnitude is encoded with one blue hue, light to dark; identity uses the categorical slots in fixed order.
- No figure carries two y-scales. Measures with different units are put in separate panels or separate figures.
- Absence is drawn, not dropped: a grey cell means the database holds no record, and a zero bar stays in figure 6.
- Every figure is a static PNG for print, so there is no hover layer and one colour mode; axis and direct labels stand in for a table view.
