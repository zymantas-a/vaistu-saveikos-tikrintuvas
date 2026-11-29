## 1 eksperimentas – atsitiktinis porų padalijimas (80/20)

| Modelis | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) | F1 (weighted) | F1 Minor | F1 Moderate | F1 Major |
|---|---|---|---|---|---|---|---|---|
| B0: dažniausia klasė | 0.746 | 0.249 | 0.333 | 0.285 | 0.638 | 0.000 | 0.855 | 0.000 |
| B1: taisyklės | 0.752 | 0.531 | 0.343 | 0.306 | 0.652 | 0.000 | 0.857 | 0.061 |
| B2: logistinė regresija | 0.523 | 0.452 | 0.560 | 0.432 | 0.570 | 0.201 | 0.622 | 0.472 |
| P: LightGBM | 0.888 | 0.856 | 0.751 | 0.789 | 0.885 | 0.654 | 0.927 | 0.786 |
| P: LightGBM (subalansuoti svoriai) | 0.835 | 0.701 | 0.843 | 0.751 | 0.845 | 0.613 | 0.885 | 0.754 |

Geriausias modelis: **P: LightGBM**

## 2 eksperimentas – nauji vaistai (10 % vaistų neįtraukta į mokymą)

| Modelis | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) | F1 (weighted) | F1 Minor | F1 Moderate | F1 Major |
|---|---|---|---|---|---|---|---|---|
| B0: dažniausia klasė | 0.729 | 0.243 | 0.333 | 0.281 | 0.615 | 0.000 | 0.843 | 0.000 |
| B1: taisyklės | 0.738 | 0.551 | 0.348 | 0.310 | 0.637 | 0.000 | 0.848 | 0.084 |
| B2: logistinė regresija | 0.512 | 0.452 | 0.545 | 0.423 | 0.556 | 0.173 | 0.597 | 0.498 |
| P: LightGBM | 0.758 | 0.619 | 0.553 | 0.578 | 0.750 | 0.364 | 0.843 | 0.526 |
| P: LightGBM (subalansuoti svoriai) | 0.676 | 0.514 | 0.603 | 0.527 | 0.702 | 0.267 | 0.780 | 0.534 |

Geriausias modelis: **P: LightGBM**

## Tikimybių kalibravimas (1 eksperimento testo imtis)

| Rodiklis | LightGBM | Bazinis (klasių dažniai) |
|---|---|---|
| Brier balas (mažiau – geriau) | 0.1652 | 0.3990 |
| Log-loss (mažiau – geriau) | 0.2867 | 0.6928 |
| ECE (mažiau – geriau) | 0.0185 | 0.0000 |
