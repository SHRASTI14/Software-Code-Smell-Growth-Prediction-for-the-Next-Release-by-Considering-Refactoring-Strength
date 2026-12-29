# Code Smell Growth Prediction

Code and data for the paper "Software Code Smell Growth Prediction for the Next Release by Considering Refactoring Strength: An Information-Theoretic Approach".

One notebook, `code_smell_growth_models.ipynb`, fits six models to 13 open-source Java projects (125 releases).

| Model | Equation | Input | Weibull parameters estimated with |
| --- | --- | --- | --- |
| Model 1 | Equation 3 | Release index t | Not used |
| Model 2 | Equation 4 | Cumulative Shannon entropy H(t) | Not used |
| Model 3 | Equation 4 | Weibull-smoothed H(t) | Least squares |
| Model 4 | Equation 4 | Weibull-smoothed H(t) | Particle Swarm Optimization |
| Model 5 | Equation 4 | Weibull-smoothed H(t) | Differential Evolution |
| Model 6 | Equation 4 | Weibull-smoothed H(t) | Grid search with multi-start initialization |

The output of every model is the cumulative number of code smells.

## Rolling forecast

The notebook also tests how well each model forecasts the next release. Each model is fitted to releases 1 to n and forecasts release n + 1. The step is repeated until the last release. The first fit uses 4 releases, because the growth model has 4 parameters. This gives 73 forecasts per model. Only releases 1 to n are used in each step, also for the Weibull parameters, the limit for A and the next value of H(t).

## How to run

**Google Colab:** open the notebook, upload `data/code_smell_counts.csv` and select **Runtime > Run all**.

**On your computer:**

```
pip install -r requirements.txt
jupyter notebook code_smell_growth_models.ipynb
```

The run takes about one minute. The results are saved in the `results` folder.

## Files

| File | Content |
| --- | --- |
| `code_smell_growth_models.ipynb` | Calculates the totals and the entropy, runs all six models and writes the Excel files |
| `data/code_smell_counts.csv` | Input data: counts of the five code smells, one row per release |
| `build_dataset.py` | Counts the code smells from the smell label files (the label files are not included) |
| `results/calculated_dataset.csv` | Counts, totals and entropy for each release, calculated by the notebook |
| `results/model_results.csv` | R, y, k, b, R² and RMSE for each model and project |
| `results/weibull_parameters.csv` | A, λ and q for Models 3 to 6 |
| `results/cumulative_entropy.csv` | Entropy values used as input in Models 2 to 6 |
| `results/predictions.csv` | Predicted code smells for t = 1 to 30 |
| `results/rolling_forecasts.csv` | Forecast, error and parameters for each step of the rolling forecast |
| `results/rolling_forecast_metrics.csv` | RMSE, MAE and MAPE of the rolling forecasts for each model and project |
| `results/calculated_dataset.xlsx` | The calculated dataset as an Excel file |
| `results/estimated_values_all_models.xlsx` | Comparison of the fitted models: metrics, parameters, entropy input and predictions |
| `results/rolling_forecast_comparison.xlsx` | Comparison of the rolling forecasts: errors, forecast values, and R, y, k and b of each step |

## Input data

The input file has only the smell counts. The releases of each project must be in time order.

| Column | Meaning |
| --- | --- |
| `project`, `release` | Project name and release label |
| `CC`, `CDSP`, `GC`, `LM`, `SC` | Number of Complex Class, Class Data Should be Private, God Class, Long Method and Spaghetti Code smells |

Read `release` as text. Otherwise Qpid release 0.10 becomes 0.1.

## Calculated data

The notebook calculates these columns before it runs the models:

| Column | Meaning |
| --- | --- |
| `release_index` | Position of the release in the project, starting at 1 (t) |
| `total_smells` | Sum of the five counts |
| `cumulative_total_smells` | Running sum of `total_smells` within the project (x) |
| `shannon_entropy` | Shannon entropy of the five smell types in the release, with log base 2 |
| `cumulative_shannon_entropy` | Running sum of `shannon_entropy` within the project (H(t)) |

## How the smells are counted

Each label file has one row per class or method and a TRUE or FALSE label. The count is the number of TRUE labels in the file for that smell and release.

- **Long Method:** there are no label files for Incubating, Nutch, Qpid, Wicket, Xerces and HSQLDB 2.2.4 to 2.2.8. Long Method is set to 0 there. This does not mean that these releases have no Long Method smells.
- **God Class:** there are no label files for ArgoUML. The counts come from the project CSV file.
- **Class Data Should be Private, Ant 1.6.0:** the count of 5 comes from the project CSV file, because the label file is not consistent with the other releases.

## Notes

- The upper limit for the Weibull parameter A is 2 times the largest observed cumulative entropy. In the fit to all releases, A reaches this limit in 11 of the 13 projects.
- Models 3 to 6 find the same Weibull parameters, so their results are the same. The exception is Nutch, where the cumulative entropy does not change after the first release. Model 3 gives a slightly different curve there.
- For future releases, Model 2 adds the average entropy per release of the project. Models 3 to 6 use the fitted Weibull curve.
- R, y and k can differ slightly (in the fourth decimal of R and y) with other library versions. R² and RMSE stay the same.
