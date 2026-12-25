# Judgement, Metrics and Common Mistakes

Read this when you are stuck, facing a choice or want to check whether you have drifted.

---

## Choosing a metric

| Task | Common | Note |
|---|---|---|
| Regression | MAE, RMSE, RMSLE, MAPE, R² | RMSE punishes large errors; MAPE is unstable near 0; RMSLE looks at relative error |
| Binary | ROC-AUC, PR-AUC, log loss, F1 | With extreme imbalance prefer PR-AUC. **Choose the threshold separately, by cost** |
| Probability | Log loss, Brier, ECE | Good ranking does not mean calibrated probabilities |
| Operations | Latency, throughput, coverage, manual review rate | Offline scores are only part of the product's metrics |

---

## Twelve principles

1. If the validation design is wrong, no score means anything, however good it looks.
2. Data semantics are usually worth more than a different model. First ask why the NaN exists.
3. OOF is the common language of model comparison, error analysis and ensembles.
4. A baseline is not a beginner's model but the quality floor for every change.
5. Tuning can only refine the right direction. It cannot repair a wrong target or leakage.
6. Feature engineering starts with an explainable hypothesis and ends with ablation.
7. A public leaderboard, a single holdout or a single seed cannot be the only evidence.
8. Do not use stacking that has not passed outer/meta cross-fitting.
9. Importance is not causality. The model card must state failure modes and where not to use it.
10. It is reproducible only with the full pipeline and data, code and environment lineage saved.
11. Production metrics include latency, cost, coverage, drift, fairness and rollback, not just AUC or RMSE.
12. When the gain is smaller than the noise or the maintenance cost, stopping is the best optimization.

> Mature ML engineering is not about finding the fanciest model. It is about giving every data and model decision **trustworthy validation, a reproducible record and a way back**.

## Common mistakes and fixes

| Mistake | Consequence | Fix |
|---|---|---|
| Impute, scale or encode on the full data first | Optimistic validation | Put everything fitted into the pipeline and refit in each fold |
| Random split on time data | Future information in train | Rolling or expanding time split |
| The same customer in train and valid | The model memorizes the entity | GroupKFold |
| Tuning rules by looking at test or a leaderboard | Selection leakage, does not generalize | Frozen holdout or nested CV |
| `fillna(0)` for every NaN | Destroys business meaning | Semantic missing values plus fold imputation |
| Reporting only the best fold or trial | Hides variance and selection bias | OOF, mean/std, all trials |
| Changing five things at once | You cannot tell what helped | One main hypothesis plus an ablation ledger |
| Reading importance as cause | Wrong business decisions | Say only "the model relies on"; causality needs an experiment |
| Saving only `model.pkl` | Train/serve skew | Full pipeline, schema and environment |
| No rollback | Hard to recover from failure | Versioned artifacts and a rehearsal |

---

## Diagnosis order in the optimization loop

| Priority | Diagnosis | Next step |
|---|---|---|
| **P0** | Leakage, split, schema or label errors | **Stop optimizing.** Restore trust in validation first |
| P1 | Underfit: train and valid both poor | Features, capacity, non-linearity, loss |
| P1 | Overfit: train good, valid poor | Regularization, simplify, more data, group/time split |
| P1 | One segment is weak | Data quality, coverage, segment features or model |
| P2 | Large residuals concentrated in outliers | Check for errors, robust loss, transform, rule boundary |
| P2 | Model errors complement each other | Non-negative blend, cross-fitted stacking |
| P3 | Improvement on only one seed | More repeats; **reject unstable changes** |

**When P0 appears, stop all optimization.** If validation cannot be trusted, no conclusion further down holds.
