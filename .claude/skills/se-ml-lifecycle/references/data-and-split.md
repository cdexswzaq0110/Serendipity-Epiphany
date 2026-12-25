# Data Contract, Split and EDA

Details for Gate 1. **If this stage is wrong, no later score means anything.**

---

## 1. Take stock of the data

- Record the source system, extraction time, query version, licence and owner.
- Compute row and column counts, primary key uniqueness, missing targets, the data period and a SHA-256.
- Build a data dictionary: type, unit, allowed values, **when the value is created** and business meaning.
- Mark IDs, target, time, group, sensitive columns and **columns unavailable at inference**.

## 2. Data contract

| Contract item | Example | How to check |
|---|---|---|
| Row grain | One row per completed transaction | Primary key and duplicate checks |
| Target | SalePrice, known only after the sale | Must be non-empty and valid in train |
| Prediction time | The moment of listing | **Remove columns created after the sale** |
| Event time | Transaction date | Check split and label delay |
| Group | customer_id / device_id | The same group never spans train and valid |
| Schema version | v1.2 | Diff of columns, dtypes and ranges |

Schema validation covers the set of columns, dtype, range, nullable, unique and category policy.

**Data versioning:** for a small project, start with `SHA-256 + row count + extract timestamp`. Add DVC, LakeFS or a feature store for a team or large data. **Do not adopt a tool for the tool's sake.**

---

## 3. Split procedure

**Fix the validation design before looking at models.**

1. Decide the split unit, time boundary and group, **then** do EDA and feature statistics.
2. Save the fold assignment. Every candidate model uses the same split.
3. For small data, prefer 5 folds. If variance is high, repeat with 2-3 seeds, but control the cost.
4. Build OOF: every row is predicted by a fold model that never saw it.
5. Also keep a frozen holdout, or use nested CV to evaluate the whole model selection process.

### Which split fits?

| Situation | Split |
|---|---|
| Independent rows, regression | KFold (bin the target if it is very skewed) |
| Independent rows, classification | StratifiedKFold |
| Several rows per customer, device or patient | GroupKFold, or StratifiedGroupKFold for imbalanced classes |
| Predicting the future | Rolling or expanding time split, with a gap if labels arrive late. **Never shuffle** |
| Final validation | Frozen holdout or nested CV |

### Hard rule

Imputer, scaler, encoder, feature selection, target encoding, PCA, rare pooling, outlier threshold: **fit all of them on the training fold only.**

### Take care with target encoding

Compute it only inside the training fold, then apply it to validation. **Encoding the training rows themselves needs OOF, or leave-one-out with smoothing.** Target mean encoding on the full data is textbook leakage.

**Gate 2A:** code can rebuild the same folds; each row is validated the expected number of times; group, time and leakage unit tests pass.

---

## 4. EDA: every plot leads to a decision

| Plot or analysis | Question | Possible decision |
|---|---|---|
| Target histogram / ECDF | Skew, long tail, zeros, class balance? | log/Box-Cox, metric, stratification, class weight |
| Missing bar + heatmap | Does missing mean no facility, unknown or a process problem? | None/0, indicator, group median, fix the data |
| Numeric distribution | Extremes, truncation, scale, non-linearity? | log1p, winsorize, robust scaler, tree |
| Category frequency | High cardinality, rare classes, typos, new classes? | Pool rare, one-hot, native categorical |
| Feature vs target | Monotonic, interactions, anomalies? | Interaction, transform, residual analysis |
| Correlation / redundancy | Collinearity and repeated signal? | Regularization, drop duplicates |
| Train/valid/test drift | Do missing rates, distributions or class ratios change? | Re-split, sample weighting, monitoring |
| Segment metric | Which region, price band or customer group is worst? | New features, separate models, disclose the risk |

- Next to every plot write **Observation → Hypothesis → Action**, not just "correlated".
- Justify a target transform with the metric and residuals, not because the plot looks nicer.
- Correlation is not causality. Importance after one-hot encoding is not a business cause either.
- **If test has no labels you can check only covariate drift.** You may not claim performance has not drifted.

**Gate 2B:** every data problem has a decision or an explicitly accepted risk. Nobody selected features using the full-data target and then pretended to do CV.

---

## 5. Cleaning: semantics first, numbers second

### Order

```
1 Schema              columns, dtype, primary key, target, time, required columns
2 Duplicates          exact duplicate / key conflict / several versions of one event. Do not just drop_duplicates
3 Types               postcodes, months and type codes may be categorical even though they are numbers
4 Meaning of missing  "facility does not exist", "exists but unknown" or "not collected"
5 Impossible values   negative area, event before birth date, outside business limits
6 Categories          whitespace, case, typos, synonyms, policy for unknown classes
7 Outliers            check for data errors first, then keep / transform / weight / robust loss / exclude
```

| Problem | Do | Do not |
|---|---|---|
| Facility does not exist | categorical=`'None'`, matching count = 0 | Fill every NaN with the mean or 0 |
| Ordinary missing numeric | Training-fold median, with a missing flag if needed | Use the full-data mean |
| Numeric tied to a group | Group median inside the fold, then the fold's global median | Aggregate on the full data first |
| Unknown category | Mode or `Missing`, plus `handle_unknown` | Fail when test shows a new class |
| Extreme values | Check the source; log, robust loss or segment; sensitivity analysis | Delete them just because the score is bad |
| Target outliers | Define the business scope and objective rules, then compare with and without | Work backwards from test or a leaderboard |

**Gate 2C:** the cleaner handles nulls, unseen categories, extra or missing columns and extreme input. Rules are fitted only on training data and have minimal unit tests.
