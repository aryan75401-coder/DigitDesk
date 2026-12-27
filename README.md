# DigitDesk | Handwriting review audit

How many digit recognition errors would slip through a review queue if a scanner shifted each crop one pixel? This project combines Python, pandas, scikit-learn and SQLite with an interactive offline dashboard.

**Try it.** Download the repository and open index.html in a browser. Choose a model, move the threshold and inspect high-confidence mistakes. Reset to restore the original validation cutoff. The dashboard uses recorded predictions.

## Findings

On the original 360 digits, the random forest sent 63 images to review and missed one error. After a one-pixel shift, it sent 314 to review and missed six errors. Those six represent **6 of only 46 accepted predictions**. Looking at the error count alone hides the drop in throughput.

| Model | Input | Accuracy before routing | Review queue | Errors among accepted |
|---|---|---:|---:|---:|
| Logistic regression | Original | 96.11% | 56 | 2 / 304 |
| Logistic regression | Shifted | 41.39% | 179 | 85 / 181 |
| Random forest | Original | 95.28% | 63 | 1 / 297 |
| Random forest | Shifted | 51.94% | 314 | 6 / 46 |

[SQL aggregation](audit.sql) · [Summary](summary.csv) · [Per-image audit](predictions.csv)

## Reproduce

Tested with Python 3.12. The dataset ships with scikit-learn.

~~~sh
python -m pip install -r requirements.txt
python -m unittest -v
python pipeline.py --budget 0.15 --out output
python dashboard.py output
~~~

Open output/index.html. Rerunning replaces the predictions table in output/audit.sqlite and regenerates both CSVs. Use a separate output directory for each experiment.

## Experiment design

- Data from E. Alpaydin and C. Kaynak, [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository, via scikit-learn's 1,797-image digits subset. Source dataset under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Stratify by digit into 1,078 training, 359 validation and 360 test images. This is a sample split within the bundled subset. Writers can overlap. Scaling is fitted on training images only.
- Set the threshold from sorted validation scores at index floor(0.15 × 359), accepting ties. The 15% budget applies to validation only. Model scores are uncalibrated. Reviewer accuracy is unknown.
- Shift the 8 × 8 test images right one pixel with zero padding and discard the rightmost column. Keep original IDs, labels and thresholds fixed.
- Calculate accepted error using accepted predictions as the denominator. SQLite returns NULL if none are accepted. Unit tests cover this case, budget ties, partition overlap and image boundaries.

This benchmark covers single digits. Full forms need segmentation and scanner validation. A useful follow-up is training with translations and measuring errors under the same review budget.
