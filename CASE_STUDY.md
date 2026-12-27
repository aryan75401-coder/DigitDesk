# What slips past a digit review queue?

On shifted images, logistic regression let 85 wrong predictions through. The random forest let through six but sent 314 of the 360 images to review. A lower escape count costs reviewer time.

## Inspect the result

Run from the repository root with Python 3.9 or later. The check reads [predictions.csv](predictions.csv) using the standard library. Run without the -O flag to keep assertions enabled.

```sh
python check_results.py
```

```text
Model / batch      Review   Missed
Forest   clean       63        1
Forest   shifted    314        6
Logistic clean       56        2
Logistic shifted    179       85
```

## Try a change

Compare the dashboard models at a common review budget. Report both missed errors and the number of reviews.

## Scope

The handwritten digits are real and the one-pixel shift is synthetic. The split does not establish performance on new writers.

[Portfolio](https://aryan75401-coder.github.io/#DigitDesk) · [Project setup](README.md)
