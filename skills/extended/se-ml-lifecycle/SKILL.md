---
name: se-ml-lifecycle
description: End-to-end workflow for machine learning projects in seven stages with gates. Covers problem definition, data contract and split, cleaning and features, pipeline and baseline, CV/OOF and tuning, interpretability and risk, then packaging, release and monitoring. The principle is define first, then validate, then automate, because no score means anything if the validation design is wrong. Use when starting an ML project, training or improving a model, handling data splits or leakage, choosing a metric, engineering features, comparing candidate models, explaining what a model relies on or why one prediction came out as it did, or taking a model to production.
metadata:
  tier: extended
---

# ML Lifecycle: Seven Stages with Gates

**This does not ask every project to use the same model. It is an order for decisions: define, then validate, then automate.** Each stage has input, actions, output and a gate. **Move on only when the gate passes.**

It applies to supervised learning on tabular data (regression and classification). For time series, ranking, images, text or RL, keep the governance and validation principles, but **design the split, features and model separately**.

## Priorities (the most important table)

```
correct split > no leakage > metric fits the goal > data semantics > baseline
              > features > model choice > tuning > ensemble
```

**Model complexity is rarely the first bottleneck.** When someone wants to jump straight to tuning, point out which items on the left they skipped.

## Where to start

| Situation | How |
|---|---|
| First time on this project | Go through the stages in order. Finish an MVP baseline before optimizing |
| **A model already exists** | **Audit again from the data contract, split and leakage.** Do not jump to tuning |
| Every experiment | Change one main hypothesis. Save the config, data fingerprint, OOF and result |
| Preparing for release | Run the production readiness, monitoring and rollback gates |

## Flow and gates

```
Problem definition and decision
   ↓ Gate 0  target, prediction time, metric and owner are clear
Data contract → split strategy → EDA
   ↓ Gate 1  schema, leakage, missing data and drift risks confirmed
Cleaning → feature engineering → fold-local preprocessing
   ↓ Gate 2  the pipeline can fit/predict; unknown category and missing value tests pass
Baseline → candidate models → CV/OOF → residual analysis
   ↓ Gate 3  improvement is stable across folds, seeds and segments
Tuning → ensemble / calibration → frozen evaluation
   ↓ Gate 3F interpretability: method fits, stable across folds, failure modes named, no causal misstatement
   ↓ Gate 4  the champion passes quality, cost, fairness and latency thresholds
Final fit → package → registry → deploy → monitor → retrain / rollback
```

---

## Stage 1: Problem definition - is a model worth building?

### Seven questions that must be answered

```
1 Decision         Who does what with the prediction, and when?
2 Prediction unit  Is one row a customer, transaction, house, device or event?
3 Target           How is the label produced? When is it known? Is it reliable and can it be backfilled?
4 Prediction time  Which columns are really available at inference?
5 Cost of errors   What do a FP, FN, overestimate and underestimate each cost?
6 Baseline         How well do current manual rules, the average or the old model do?
7 Constraints      Latency, cost, interpretability, fairness, regulation, privacy, deployment environment?
```

If question 1 has no answer, do not build a model. **"Accurate predictions" is not a business goal.**

**Gate 0:** the problem statement covers at least the input, target, prediction time, users, main metric, baseline, cost and **what is out of scope**.

**Common mistakes:** finding data before a problem; treating accuracy as the business goal; using columns that do not exist at inference; choosing only metrics that are easy to raise.

---

## Stage 2: Data contract and split

Details are in [`references/data-and-split.md`](references/data-and-split.md). These are the three rules people break most:

### Hard rule: everything that is fitted is fitted inside the training fold

Imputer, scaler, encoder, feature selection, target encoding, PCA, rare pooling, outlier threshold: **fit all of them only on the training fold.**

Fitting on the full data first is the most common leakage and the hardest to notice. Validation scores look optimistic, and you find out after release.

### The split must simulate future inference

The full table is in `references/data-and-split.md`. The three most common errors: **several rows per customer need GroupKFold** (not StratifiedKFold); **predicting the future forbids a random shuffle**; **final validation needs a frozen holdout or nested CV**, never repeated peeking followed by more changes.

**Save the fold assignment** so every candidate model uses the same split.

### OOF is the common language of every comparison

Every row must be predicted by a fold model that **never saw it**. Use OOF for model comparison, residual analysis and ensembles. **After choosing repeatedly on the same OOF, you may not call it an unbiased final score.**

**Gate 1:** code can rebuild the same folds; each row is validated the expected number of times; group, time and leakage unit tests pass; you can say what one row means in the real world.

---

## Stage 3: Cleaning, features and pipeline

Details are in [`references/modeling.md`](references/modeling.md). Three principles:

1. **Semantics first, numbers second.** Tell apart "the facility does not exist", "it exists but is unknown" and "the data was not collected". A blanket `fillna(0)` destroys business meaning.
2. **Every feature starts with a hypothesis:** what mechanism does it represent, and when is it available at inference? It ends with ablation evidence. Delete features with no stable gain, no explanation or no way to rebuild online.
3. **Save the full pipeline, not just the model.** Only then can inference reproduce the same processing.

**Gate 2:** the pipeline can fit and predict directly on a raw-like DataFrame, and `cross_validate` needs no pre-fitted external object; predictions agree after serialization; smoke tests cover unknown categories, an all-empty column and a single-row batch.

---

## Stage 4: Baseline and candidate models

**A baseline is not a beginner's model. It is the quality floor for every change.**

Build in order: dummy (mean, median, most_frequent or the current business rule), linear, sparse, tree. Save fold scores, OOF, training time, model size and segment metrics.

If a complex model leads only slightly, has larger variance or costs more, **the problem may be the data and validation, not a lack of sophistication**.

Choose **3-5 models with different inductive biases**. Do not run every package. Keep at least one linear model and one boosting model. Compare the **correlation** of OOF errors: an ensemble needs diverse errors, not many model names.

**Gate 3:** the champion's improvement is **larger than fold and seed noise**, and no key segment got unacceptably worse. Otherwise treat it as unproven.

---

## Stage 5: The optimization loop

**Make each optimization a small traceable experiment. Do not change data, features, model and folds together.**

```
check residuals / segments / learning curve
  → write one hypothesis
  → change one main factor
  → run with the same folds + seeds
  → compare OOF, std, segments, cost
  → accept / reject / revise
  → record the decision and artifacts
  → repeat until the marginal gain is below the cost, or risk rises
```

Diagnosis in priority order: **leakage, split or schema errors: stop optimizing and fix validation first**; underfitting: features and capacity; overfitting: regularization and split; one weak segment: data quality and coverage; **improvement on only one seed: reject it**. The full table is in [`references/principles.md`](references/principles.md).

**When to stop:** several rounds of gains below CV noise, clearly rising cost, a segment getting worse, or the requirement already met. **More complex is not more professional.**

Fill in the experiment ledger for every run (fields in [`references/delivery-and-ops.md`](references/delivery-and-ops.md)): run_id, data hash, code/env, hypothesis, **the single main change**, evaluation, cost, decision.

### Two limits on tuning and ensembles

- **Tuning can only refine the right direction. It cannot repair a wrong target or leakage.**
- **Use an ensemble only when it wins consistently in outer/meta cross-fitting.** Refusing complexity is a mature decision too, and a simple blend is often more reliable.

---

## Stage 6: Interpretability and risk

**What you explain is not the model but the decision.** For choosing a method, ten traps, stability checks and the report format, see [`references/interpretability.md`](references/interpretability.md).

### Answer four questions first

```
1 Who will read it?            Regulator / domain expert / engineer / end user
2 What must it answer?         "What does the model rely on overall?" or "why this one?"
3 What will they decide?       Release / manual review / change features / appeal
4 Is causality needed?         If so, predictive importance is never enough
```

**If question 3 has no answer, do not do it.** An explanation that drives no decision is a bar chart nobody reads.

### Precondition

**Do not do this before Gate 1 passes.** Explaining a model with leakage only explains the leak.

It also works the other way, as **a good way to find leakage**: when a column that should not matter much ranks first, it is usually a leak.

### Three hard rules

1. **Compute on validation or OOF, not train.** On train you measure what the model memorized.
2. **Measure rank stability across folds and seeds.** **Do not report** a ranking that is unstable across folds. Say only "there is no stable dominant feature".
3. **Importance is not causality.** Write only "the model relies on X". For causality you need an experimental design.

### You need both global and local, in different language

Global alone cannot answer a customer complaint. Local alone cannot show whether the model makes sense overall.

The reader decides what they get. **L1** (business, regulators): reason codes and counterfactuals. **L2** (domain experts): contribution and direction by feature **family**. **L3** (engineering): full attribution and method parameters. **Handing a SHAP plot straight to the business** is the most common mistake (`rules/register.md`).

**Gate 3F:** the method suits the model family and its parameters are recorded; computed on validation or OOF; collinearity handled by **group**; rank stability measured; at least 3 local cases with actionable counterfactuals; at least three failure modes with the affected segments; **no unlabelled causal wording in the report**; `Limitations` and `Not intended` in the model card updated.

---

## Stage 7: Packaging, release and monitoring

Details are in [`references/delivery-and-ops.md`](references/delivery-and-ops.md).

- **Final fit:** lock the champion config, data version, code commit and dependencies. Fit on the full training data using the confirmed strategy. **Do not look at the frozen holdout again to tune.**
- **Deliver:** the full pipeline (transformers, estimator, threshold or calibrator), run summary, OOF, feature manifest, inference contract, **interpretability report** and model card.
- **Golden dataset regression test:** predictions agree before and after serialization.
- **Monitor seven kinds:** service, schema and quality, covariate drift, prediction drift, performance, concept drift, fairness.
- **Every retrain is a new run and never overwrites the old model.** Shadow or canary first, then promote.
- **A model without monitoring is not production-ready.**

**Gate 4:** a clean environment can load the artifact and produce schema-valid predictions on a raw-like sample; hashes, versions and golden tests match; the dashboard, alert owner, retrain rule, fallback and a rollback rehearsal are all in place.

---

## Judgement

**The twelve principles, the metric table and common mistakes are in [`references/principles.md`](references/principles.md).** The three used most:

1. **If the validation design is wrong, no score means anything, however good it looks.**
2. **A baseline is not a beginner's model. It is the quality floor for every change.**
3. **When the gain is smaller than the noise or the maintenance cost, stopping is the best optimization.**

> Mature ML engineering is not about finding the fanciest model. It is about giving every data and model decision **trustworthy validation, a reproducible record and a way back**.

## Working with other skills

- Every conclusion carries an evidence grade (`rules/evidence-grades.md`). A CV score is **inferred**, because it estimates future data. A frozen holdout is closer to **confirmed**.
- Is the goal worth pursuing? Use `se-feasibility`.
- Cannot answer the seven questions? Use the decision tree mode of `se-clarify`.
- Running experiments in parallel? Use `se-scheduling`. A GPU or dataset is a shared resource that only one run may hold at a time.
- Hit a trap? Write a lesson with `se-epiphany`, especially a `dead_end` (tried A, fails because of B).

## Done when

- The seven questions are answered and the Gate 0 problem statement is written.
- The fold assignment is saved and can be rebuilt by code, and leakage tests pass.
- The pipeline can fit and predict on raw input, and predictions agree after serialization.
- The champion's improvement is larger than fold and seed noise, with segments checked.
- Every run in the ledger has a single main change and a decision.
- The interpretability report covers global, local, rank stability and at least three failure modes, with no unlabelled causal claim.
- The model card, inference contract, golden test and rollback path are complete.
