# When Does a Follow Become a Preference?

**A Cyberlogic Account of Identity, Social Ties, and Inferred Routines**

Replication materials for the manuscript by Jifar Wakuma Ayana, Jianguo Ding,
and Huansheng Ning (corresponding author).

## Overview

A social interaction may signal support for a person rather than interest
in a topic. This study examines how recommendation systems generalize
such engagement and how the scope of a preference correction affects
later decisions. The materials cover:

- Analytical classification checks and paired Monte Carlo simulations.
- A replay test for shared-score exclusion versus feed-only adjustment.
- Exploratory validation on the public KuaiSAR recommendation logs.
- Reproducible tables, sensitivity analyses, and publication figures.

The simulations illustrate mechanisms under stated model assumptions.
The observational analysis examines predictive differences; it does not
identify viewers' motives or establish a causal effect of a platform
intervention.

## Repository layout

| Location | Contents |
| --- | --- |
| `replication/` | Simulation, analytical checks, seed-level summaries, aggregate results, and Figures 2–4 |
| `analysis/` | Replay and threshold checks, pinned data retrieval, KuaiSAR analyses, Figure 5, and verification |
| `analysis/results/` | Aggregate CSV files behind the KuaiSAR analyses |
| `Fig1_source/` | Editable TikZ and SVG sources for the conceptual Figure 1 |
| `plot_style.py` | Shared Matplotlib typography and colours |
| `check_figures.py` | Verification of plotted estimates and confidence intervals against the CSVs |
| `docs/online-resource.txt` | Detailed design, data provenance, field documentation, and manuscript mapping |

No unpublished manuscript PDF, individual-level KuaiSAR records, or
licensed font files are included.

## Quick start (CPU; no dataset download)

Python 3.12.16 was used for the analysis. Create an isolated environment
and install the pinned dependencies from the repository root.

```bash
python -m venv .venv
# On Linux/macOS:
source .venv/bin/activate
# On Windows PowerShell, use .venv\Scripts\Activate.ps1 instead.
python -m pip install -r requirements.txt
python restore_results.py
python replication/verify.py
python analysis/verify.py
python replication/figures.py
python analysis/figure5.py
python check_figures.py
```

The two larger synthetic CSV snapshots are compressed with XZ to keep the
repository manageable. The restore script expands them losslessly, verifies
the SHA-256 hashes of the original CSV bytes, and refuses to replace a
different existing result. All other original CSVs remain directly readable.
Run the verification and plotting commands with assertions enabled (do not
use `python -O`). The verification scripts check the supplied aggregates,
rather than independently downloading or rerunning the full KuaiSAR analysis.

## Reproduce the synthetic experiments

Use a fresh clone or preserve a copy of the supplied results because
the scripts overwrite their own output CSVs.

```bash
python replication/experiment.py
python replication/verify.py
python analysis/replay.py
python analysis/threshold.py
python analysis/verify.py
```

The main simulation uses 100 independent seeds (30170–30269), 512
histories per seed, a 40-position warm-up, and an 80-position evaluation.
Policies and sensitivity scenarios use matched random streams. No GPU or
external records are required. See [the simulation guide](replication/README.txt)
for policy definitions, parameters, estimands, and table mappings.

## Reproduce the KuaiSAR analysis

The original dataset is available from [Zenodo](https://doi.org/10.5281/zenodo.8181109).
The scripts use the full Parquet conversion documented in
[the online resource](docs/online-resource.txt), pinned to the immutable
revision in `analysis/get_data.py`. The four expected SHA-256 hashes are
listed in `analysis/SHA256SUMS`. Download the four files only if needed.
The scripts verify file integrity before analysis.

```bash
python analysis/get_data.py
python analysis/kuaisar.py
python analysis/robustness.py
python analysis/verify.py
python analysis/figure5.py
```

If you already have the four matching Parquet files, supply their directory:

```bash
python analysis/kuaisar.py /path/to/kuaisar-parquet
python analysis/robustness.py /path/to/kuaisar-parquet
```

The code uses four DuckDB threads with a 4 GB database memory limit.
Allow additional RAM for Python, temporary files, and space for the raw
download. The downloaded tables are kept in `analysis/data/` by default
and excluded from version control. No viewer-level extracts are exported.
Source definitions, time windows, smoothing, assumptions, bootstrap
intervals and eligibility restrictions are documented in the online resource.

## Reproduce the figures

```bash
python restore_results.py
python replication/figures.py
python analysis/figure5.py
python check_figures.py
```

Figures 2–5 use Matplotlib and are exported to `figures/` as editable
SVG, vector PDF, EPS, and 600 dpi PNG files. The plotting checks verify all
plotted Figure 4 positions and Figure 5 estimates, endpoint coordinates,
and displayed sample sizes. Times New Roman is used when installed.
Set `FIGURE_FONT_DIR` to a directory of licensed TTF fonts if necessary;
otherwise a serif fallback is used. Font metrics can affect label spacing.

Figure 1 is a standalone conceptual diagram. See
[the editable LaTeX project](Fig1_source/README.txt). No simulation or
observational results are plotted in Figure 1.

## Data availability, attribution and reuse

This repository provides source code, synthetic outcomes and aggregate
KuaiSAR-derived summaries. Individual-level rows are not redistributed.
For the observational analysis, cite:

Sun, Z., Si, Z., Zang, X., Leng, D., Niu, Y., Song, Y., Zhang, X., & Xu, J. (2023).
*KuaiSAR: A Unified Search And Recommendation Dataset*. Proceedings of the
32nd ACM International Conference on Information and Knowledge Management.
[Paper DOI](https://doi.org/10.1145/3583780.3615123) ·
[Dataset DOI](https://doi.org/10.5281/zenodo.8181109) ·
[Official project](https://kuaisar.github.io/).

The dataset and KuaiSAR-derived outputs follow
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
The repository includes attribution to the original authors and the
Parquet conversion provider. See [the notices](NOTICE.md) for the scope
of those terms. A separate software license has not yet been selected.

## Citation

Use the accompanying manuscript title and authors when citing this work.
A machine-readable citation is available in `CITATION.cff`.
The manuscript is prepared for submission to *Information Systems Frontiers*;
no acceptance, publication, or article DOI is claimed.
