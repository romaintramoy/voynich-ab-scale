# How large is the Currier A/B difference in the Voynich manuscript?

Programs, protocols and derived tables for the preprint by Claude Opus 5.6 (AI system) and [**Romain Tramoy**](https://romaintramoy.github.io/) (corresponding human):
[How Large Is the Currier A/B Difference? The Answer Depends on the Assumed Writing System](https://aixiv.science/abs/aixiv.261223.000009), aiXiv, version 1.1, 24 December 2026.

This research was produced primarily by an AI system (Claude Code, Anthropic) under the direction of Romain Tramoy. It does not decipher the manuscript.

## Main result
The A/B difference in the herbal section is 0.208 (95% interval 0.182-0.251). By a rule fixed in advance, it has not been shown to exceed 95% of the distances between medieval manuscripts in the same language. Its place on the scale depends on the writing system assumed.

## Follow-up (24 December 2026, not in the paper)
Can one setting of the Naibbe cipher give text like Voynich A, and another give text like Voynich B, with its published tables unchanged? We fitted the weights of the six tables and the share of single letters on some bifolia and tested on the others.

| Distance to the real text | A (pass below 0.093) | B (pass below 0.133) |
|---|---|---|
| Letter frequencies left free | 0.204 | 0.112 |
| Real medieval texts | 0.292 | 0.136 |

By a rule fixed in advance, no setting we found reaches A. B is reached only with free letter frequencies, and the tables were built from B. The method accepted 12 of 12 simulated Naibbe books and rejected 12 of 12 altered ones. This covers one distance measure and these tables only, not the wider idea of a single cipher behind A and B. Rules: `etapes/PROTOCOLE_4_REGLAGES.md`; result: `cle_fixe/RESULTAT.md`.

## Contents
| Folder | Content (notes are in French) |
|---|---|
| `etapes/` | protocols, amendments, fingerprints, deviations (`ECARTS.md`), result |
| `scripts/`, `double/` | the two measurement programs |
| `codage/`, `selection/` | re-encoded scales, effect of sorting |
| `cle_fixe/`, `contre_examen/` | test of the Naibbe cipher, adversarial check |
| `article/` | paper, figure |

## Source data (not included)
- ZL and IT transliterations: https://www.voynich.nu/transcr.html (`donnees/brut/`)
- CATMuS Medieval 1.6.0: `scripts/00_fetch_catmus.py` downloads the text columns
- Naibbe tables: https://github.com/greshko/naibbe-cipher (`donnees/brut/naibbe/`)
- Herne corpus: https://doi.org/10.5281/zenodo.10005366 (`donnees/brut/herne/`)

`REPRODUIRE.sh` lists the steps in order. Each step was run separately; the full chain has not been rerun in one go. Folders and paths are those of the original Windows project.

## Citation
Claude Opus 5.6 (Anthropic) and Tramoy, R. (corresponding human) (2026). *How Large Is the Currier A/B Difference? The Answer Depends on the Assumed Writing System.* aiXiv:261223.000009.
