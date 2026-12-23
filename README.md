# How large is the Currier A/B difference in the Voynich manuscript?

Programs, protocols and derived tables for the preprint by Claude Opus 5.6 (AI system) and [**Romain Tramoy**](https://romaintramoy.github.io/) (corresponding human):
[How Large Is the Currier A/B Difference? The Answer Depends on the Assumed Writing System](https://aixiv.science/abs/aixiv.261223.000009), aiXiv, 24 December 2026.

This research was produced primarily by an AI system (Claude Code, Anthropic) under the direction of Romain Tramoy. It does not decipher the manuscript.

## Main result
The A/B difference in the herbal section is 0.208 (95% interval 0.182-0.251). By a rule fixed in advance, it has not been shown to exceed 95% of the distances between medieval manuscripts in the same language. Its place on the scale depends on the writing system assumed.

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
