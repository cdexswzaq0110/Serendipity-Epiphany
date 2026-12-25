# Features, Pipeline, Candidate Models and Evaluation

Details for Gates 2D to 3E.

---

## 1. Feature engineering

**Use a few features that are explainable, verifiable and available at inference, so the model has less to discover by itself.**

| Family | Examples | Risk and check |
|---|---|---|
| Totals | Total area, total spend, total interactions | Double counting, mixing in future periods |
| Ratios | Price/area, success/attempts, debt/income | Zero or tiny denominators, truncation |
| Time differences | Account age, days since last event | **The reference time must be the prediction time** |
| Interactions | Quality × area, plan × usage | Explosion of dimensions; filter by hypothesis and ablation |
| State flags | HasGarage, IsNew, WasOverdue | The definition must be stable and rebuildable online |
| Group aggregates | A customer's historical average, a region's median | **Use only history visible at the time;** build with OOF |
| Cyclical | sin/cos of month, weekday, hour | First confirm the cycle really exists |
| Ordered copy of a category | Quality grade → ordinal | The business defines the order; do not invent codes |

### Procedure

1. **Write the hypothesis first:** what mechanism does it represent, and when is it available at inference?
2. Implement `fit/transform` inside a transformer. Compute any statistic only on the training fold.
3. Handle division by zero, nulls, unseen categories and date boundaries explicitly.
4. Keep a **feature manifest:** name, formula, source, owner, online availability.
5. Use an **OOF ablation** to compare the baseline with baseline + feature family. Save the mean, std and segment changes.
6. **Delete** features with no stable gain, no explanation or no way to rebuild online.

**Gate 2D:** every feature kept has a formula, source, availability at prediction time and ablation evidence, with no train/serve skew.

---

## 2. Pipeline

Wrap feature engineering, imputation, encoding, scaling and the model into **one serializable estimator**.

| Column type | Standard path | When to adjust |
|---|---|---|
| Stable numeric | median → scaler | Trees usually do not need scaling |
| Right-skewed and non-negative | median → log1p → scaler | Negative values need Yeo-Johnson |
| Strong outliers | median → RobustScaler / clipping | Learn the clipping threshold from the train fold only |
| Low or medium cardinality category | mode/Missing → OneHot(handle_unknown) | Use min_frequency for rare classes |
| High cardinality category | Native categorical, hashing, OOF target encoding | Prevent leakage strictly; check memory |
| Ordinal | Explicit order mapping + unknown policy | One-hot can be kept alongside for other models |

- **If the column list depends on statistics or cardinality, it too must be built inside the fold.**
- **Save the full pipeline, not just the model.**
- Confirm sparse/dense compatibility, column order and feature name output.
- Write smoke tests for an unseen category, an all-empty column, a single-row batch and a multi-row batch.

**Gate 2E:** the pipeline can fit and predict directly on a raw-like DataFrame; cross-validation needs no pre-fitted external object; predictions agree after serialization.

---

## 3. Baseline

Build in order, and **at each level save fold scores, OOF, training time, model size and segment metrics**:

1. **Dummy:** mean/median, most_frequent or the current business rule
2. **Linear:** Ridge or Logistic, to check one-hot, scaling and linear signal
3. **Sparse:** Lasso or Elastic Net, to see regularization and feature sparsity
4. **Tree:** Random Forest, Extra Trees or a small boosting model, to confirm there is non-linear room

**Gate 3A:** the whole baseline is reproducible, OOF covers every row with no NaN, and the model clearly beats the dummy and the current rule. If not, **go back to the problem and data**; do not go on to tuning.

---

## 4. Candidate models

| Family | Suits | Strength | Main risk |
|---|---|---|---|
| Ridge / Logistic | High-dimensional one-hot, near-linear, small to medium data | Fast, stable, explainable | Underfits non-linearity and interactions |
| Lasso / Elastic Net | Sparse features and variable selection | Shrinks coefficients, cheap | Unstable choice among collinear features |
| Random / Extra Trees | Non-linear, quick baseline | Little preprocessing, robust | Poor extrapolation, larger models |
| XGBoost / LightGBM | Strong general tabular baseline | Non-linearity, interactions, high performance | Overfits small data; needs regularization |
| CatBoost | Many or high-cardinality categories | Native categories, less encoding | Training cost and version compatibility |
| SVR / Kernel Ridge | Small data, smooth non-linearity | A different error structure | O(n²) to O(n³), sensitive to scale |
| GLM / Tweedie | Counts, rates, positive long tail | Clear distribution assumptions | Biased if the assumption is wrong |
| Neural network | Large data, embeddings, multimodal | Flexible and expressive | Often not worth it on small tabular data |

### Choosing candidates

- Take **3-5 models with different inductive biases**. Do not run every package.
- Keep at least one linear and one boosting model. Add CatBoost when categories are complex.
- **Compare the correlation of OOF errors.** An ensemble needs diverse errors, not many model names.
- Also compare latency, memory, training cost, interpretability and maintenance.

**Gate 3B:** every candidate has a clear hypothesis and cost budget. A model that adds no score, stability or complementary errors does not enter the champion set.

---

## 5. Discipline for CV and OOF

| Level | Must check | Purpose |
|---|---|---|
| Overall | OOF primary metric, fold mean/std | The main comparison |
| Seeds | Mean/std and rank stability across seeds | Estimates split variance |
| Segments | Price band, region, customer group, time, amount missing | Finds local degradation |
| Residual | Bias, heteroscedasticity, large-error cases | Produces the next feature or loss hypothesis |
| Operations | Latency, memory, coverage | Confirms it can be deployed |

- Compare models on **the same folds**. Paired fold differences tell you more than two independent averages.
- For classification, **choose the threshold on validation or OOF**. Never tune it on test or future data.
- If decisions depend on probabilities, also check the calibration curve, Brier score and ECE.

**Gate 3C:** the champion's improvement is larger than fold and seed noise, and no key segment degrades unacceptably. Otherwise treat it as unproven.

---

## 6. Tuning

**With limits, a budget and validation.**

1. First confirm the feature set, loss, split and model family. **Do not use tuning to cover up data problems.**
2. Use the learning curve and overfitting gap to decide between more capacity and more regularization.
3. Start with a broad random search or Optuna, then narrow it. Use a log scale for most continuous parameters.
4. Every trial runs the full fold-local pipeline. Early stopping looks only at that fold's validation.
5. Keep the search space, sampler seed, trial history, and the best and **second-best** regions.
6. Finally validate the whole selection process with nested CV or a frozen holdout.

**Budget rule:** give each model a fixed number of trials or amount of time first, and add more only to those that reach the front consistently. Full nested tuning is expensive, so **at least keep a frozen holdout as an honest gate**.

**Gate 3D:** the tuned result still holds across several folds and seeds or in the frozen evaluation; the search history is saved; **the report is not just the best trial**.

---

## 7. Ensembles and calibration

**Add a second layer only when OOF shows stable complementarity and a strict meta evaluation passes.**

1. Check the correlation of candidates' OOF residuals. Do not keep every highly similar model.
2. Start with a fixed average, or an OOF-weighted blend with non-negative weights summing to 1.
3. Learn weights with meta cross-fitting: learn the blend on meta-train, evaluate on meta-valid.
4. **Base predictions for stacking must be OOF,** and the stacker needs outer cross-fitting too.
5. Calibrate classification probabilities with Platt or isotonic, also cross-fitted.

| Method | Complexity | Use when |
|---|---|---|
| Simple mean | Low | Models share a scale and complement each other |
| Non-negative weighted blend | Low to medium | Cross-fitting beats the best single model and weights are stable |
| Linear calibration | Medium | Independent meta folds reduce bias |
| Ridge / linear stacking | Medium | Outer cross-fitting wins consistently |
| Non-linear stacker | High | Enough data, strict nested evaluation, a clear gain |

**Gate 3E:** the ensemble improves consistently in outer/meta cross-fitting, weights do not drift wildly, and the cost is acceptable. If not, **fall back to the best single model or a simple blend. Refusing complexity is a mature decision too.**

---

## 8. Interpretability and risk

**For choosing a method, ten traps, stability checks and the report format, see [`interpretability.md`](interpretability.md).**

Three things to remember here:

1. **Compute on validation or OOF, not train.** On train you measure what the model memorized.
2. **Measure rank stability across folds and seeds.** An unstable ranking is a picture, not a conclusion.
3. **Importance is model behaviour, not causal evidence.** Never write "this feature causes the result".

Precondition: **do not do this before Gate 1 passes.** Explaining a model with leakage only explains the leak.

**Gate 3F:** see the full checklist in `interpretability.md`. The core is naming at least three main failure modes with affected segments and sample sizes, and a report with no unlabelled causal wording.
