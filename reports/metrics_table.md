## 1 eksperimentas – atsitiktinis porų padalijimas (80/20)

| Modelis | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) | F1 (weighted) | F1 Minor | F1 Moderate | F1 Major |
|---|---|---|---|---|---|---|---|---|
| B0: dažniausia klasė | 0.746 | 0.249 | 0.333 | 0.285 | 0.638 | 0.000 | 0.855 | 0.000 |
| B1: taisyklės | 0.752 | 0.526 | 0.344 | 0.307 | 0.653 | 0.000 | 0.857 | 0.064 |
| B2: logistinė regresija | 0.521 | 0.450 | 0.558 | 0.430 | 0.568 | 0.200 | 0.619 | 0.472 |
| P: LightGBM | 0.887 | 0.848 | 0.762 | 0.794 | 0.885 | 0.669 | 0.927 | 0.788 |
| P: LightGBM (subalansuoti svoriai) | 0.835 | 0.699 | 0.841 | 0.748 | 0.844 | 0.607 | 0.885 | 0.754 |

Geriausias modelis: **P: LightGBM**

## 2 eksperimentas – nauji vaistai (10 % vaistų neįtraukta į mokymą)

| Modelis | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) | F1 (weighted) | F1 Minor | F1 Moderate | F1 Major |
|---|---|---|---|---|---|---|---|---|
| B0: dažniausia klasė | 0.738 | 0.246 | 0.333 | 0.283 | 0.626 | 0.000 | 0.849 | 0.000 |
| B1: taisyklės | 0.745 | 0.545 | 0.346 | 0.309 | 0.645 | 0.000 | 0.853 | 0.073 |
| B2: logistinė regresija | 0.532 | 0.436 | 0.501 | 0.416 | 0.582 | 0.136 | 0.641 | 0.470 |
| P: LightGBM | 0.763 | 0.613 | 0.547 | 0.571 | 0.756 | 0.329 | 0.847 | 0.537 |
| P: LightGBM (subalansuoti svoriai) | 0.719 | 0.541 | 0.610 | 0.564 | 0.732 | 0.332 | 0.809 | 0.550 |

Geriausias modelis: **P: LightGBM**

## Tikimybių kalibravimas (1 eksperimento testo imtis)

| Rodiklis | LightGBM | Bazinis (klasių dažniai) |
|---|---|---|
| Brier balas (mažiau – geriau) | 0.1655 | 0.3990 |
| Log-loss (mažiau – geriau) | 0.2851 | 0.6928 |
| ECE (mažiau – geriau) | 0.0068 | 0.0000 |
