## 1 eksperimentas – atsitiktinis porų padalijimas (80/20)

| Modelis | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) | F1 (weighted) | F1 Minor | F1 Moderate | F1 Major |
|---|---|---|---|---|---|---|---|---|
| B0: dažniausia klasė | 0.746 | 0.249 | 0.333 | 0.285 | 0.638 | 0.000 | 0.855 | 0.000 |
| B1: taisyklės | 0.752 | 0.524 | 0.344 | 0.307 | 0.653 | 0.000 | 0.857 | 0.064 |
| B2: logistinė regresija | 0.542 | 0.462 | 0.587 | 0.451 | 0.587 | 0.235 | 0.640 | 0.476 |
| P: LightGBM | 0.890 | 0.860 | 0.758 | 0.796 | 0.887 | 0.669 | 0.929 | 0.789 |
| P: LightGBM (subalansuoti svoriai) | 0.843 | 0.712 | 0.845 | 0.760 | 0.852 | 0.627 | 0.891 | 0.761 |

Geriausias modelis: **P: LightGBM**

## 2 eksperimentas – nauji vaistai (10 % vaistų neįtraukta į mokymą)

| Modelis | Accuracy | Precision (macro) | Recall (macro) | F1 (macro) | F1 (weighted) | F1 Minor | F1 Moderate | F1 Major |
|---|---|---|---|---|---|---|---|---|
| B0: dažniausia klasė | 0.729 | 0.243 | 0.333 | 0.281 | 0.615 | 0.000 | 0.843 | 0.000 |
| B1: taisyklės | 0.738 | 0.547 | 0.348 | 0.312 | 0.638 | 0.000 | 0.848 | 0.088 |
| B2: logistinė regresija | 0.528 | 0.458 | 0.563 | 0.436 | 0.569 | 0.193 | 0.612 | 0.504 |
| P: LightGBM | 0.761 | 0.656 | 0.547 | 0.581 | 0.751 | 0.374 | 0.845 | 0.522 |
| P: LightGBM (subalansuoti svoriai) | 0.694 | 0.521 | 0.597 | 0.538 | 0.713 | 0.283 | 0.795 | 0.536 |

Geriausias modelis: **P: LightGBM**

## Tikimybių kalibravimas (1 eksperimento testo imtis)

| Rodiklis | LightGBM | Bazinis (klasių dažniai) |
|---|---|---|
| Brier balas (mažiau – geriau) | 0.1624 | 0.3990 |
| Log-loss (mažiau – geriau) | 0.2814 | 0.6928 |
| ECE (mažiau – geriau) | 0.0170 | 0.0000 |
