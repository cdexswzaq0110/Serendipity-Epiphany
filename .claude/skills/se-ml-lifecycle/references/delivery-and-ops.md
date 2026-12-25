# Packaging, MLOps, Testing and Release

Details for Gates 4A to 4C.

---

## 1. Final fit and inference contract

1. Lock the champion config, data version, code commit and dependencies.
2. Fit on the full training data using the confirmed strategy. **Do not look at the frozen holdout again to tune.**
3. Save the full pipeline, feature manifest, schema, label mapping and threshold.
4. Write the batch or online inference contract: columns, dtype, order, nullable, output and **error behaviour**.
5. Run a **golden dataset regression test:** predictions agree before and after serialization.
6. Produce the model card, metrics, segment risk, latency, size, owner and rollback version.

| Artifact | At least |
|---|---|
| Model / pipeline | transformers + estimator + threshold / calibrator |
| Run summary | data / code / env / config / metrics / cost / decision |
| OOF prediction | row id, fold, truth, prediction, segment |
| Feature manifest | name, type, formula, source, online availability |
| Interpretability report | method and parameters, global/local, stability, failure modes, where not to use it |
| Inference contract | request/response schema, policy for errors and missing values |
| Model card | purpose, where not to use it, risk, fairness, monitoring and owner |

**Gate 4A:** a clean environment can load the artifact and produce finite, schema-valid predictions on a raw-like sample; hashes, versions and golden tests match.

---

## 2. Experiment ledger

Every run must answer: what changed, why, what happened and what was decided?

| Field | Content |
|---|---|
| run_id / time | Unique ID, start and end time, owner |
| data | Dataset hash, schema version, rows, time range |
| code / env | Git commit / dirty, Python, packages, hardware |
| **hypothesis** | Why this change might reduce a particular kind of error |
| **change** | The **single** main difference in feature, model, parameter or split |
| evaluation | Folds, seeds, primary/secondary/segment metrics |
| cost | Training time, inference latency, model size |
| decision | Accept or reject, the reason, the next experiment |

### Review questions

- Does the gain come from **the same folds**?
- Is it **larger than the noise**?
- **Which segment got worse?**
- Does it widen the train/serve gap?
- **If you remove the most complex part, how much of the gain is left?**

---

## 3. What to track

| Level | Content |
|---|---|
| Data | source, hash, schema, rows, time range, missing, label distribution |
| Code / Env | Git branch/commit/dirty, Python, libraries, container/hardware |
| Config | features, split, folds, seeds, model parameters, thresholds |
| Metrics | fold/OOF, std, CI, segments, calibration, latency, size |
| Artifacts | pipeline, OOF/test predictions, importance, plots, summary |
| Decision | hypothesis, accept/reject, champion/challenger, owner |

**Choosing tools:** for one person, start with experiment tracking, local artifacts, Git and hashes. For a team or production, add a remote store, registry, DVC or feature store, and CI/CD. **Solve lineage first; do not start by stacking platforms.**

### Promotion gate

| Check | Pass condition |
|---|---|
| Correctness | Schema, unit, integration and golden prediction tests pass |
| Performance | Frozen or nested evaluation meets the target, and the gain is larger than noise |
| Segments | No key group degrades beyond its threshold |
| Operations | Latency, throughput, memory, cost and availability meet targets |
| Risk | Privacy, security, fairness, fallback and human review are done |
| Reproducibility | Data, code, environment and model artifacts and lineage are complete |
| Rollback | The previous version can be deployed; the switch method and owner are clear |

---

## 4. Testing strategy

**Guard the largest risks with the fewest tests.**

| Layer | Minimum cases |
|---|---|
| Schema | Missing column, extra column, dtype, range, duplicate ID, invalid target |
| Cleaning | Semantic missing, unknown category, impossible value, date boundary |
| Feature | Formula, division by zero, fit before transform, availability at prediction time |
| Pipeline | Raw frame fit/predict, sparse/dense, serialization round trip |
| CV / OOF | Times each row is held out, no fold overlap, group/time boundary |
| Metric | Hand-calculated result on small known input, sample weight |
| Inference | Single row and batch, column order, NaN/inf, output schema |
| Regression | Golden dataset prediction tolerance |

**Gate 4B:** when a test fails, you **may not** delete it, loosen it to a meaningless tolerance or hard-code a prediction. Fix the common root cause and run again.

> This matches the discipline of `se-debug`: first build a reproducible failure, then change code.

---

## 5. Deployment, monitoring, retraining and rollback

| Monitor | Examples | Response |
|---|---|---|
| Service | latency, error, timeout, throughput, resources | Scale, degrade, roll back |
| Schema / quality | missing column, dtype, range, missing values, unknown category | Block or quarantine the batch |
| Covariate drift | PSI, KS, JS distance, category ratio | Investigate source and segment |
| Prediction drift | Score distribution, coverage, threshold rate | Check for product or data changes |
| Performance | MAE/AUC/log loss, calibration, segment | Challenger or retrain once labels arrive |
| Concept drift | The X→y relationship itself changes | New data, features, model or rules |
| Fairness | Group differences in error rate or coverage | Assess risk; adjust threshold or process |

### Retraining policy (choose one or combine)

- **Time-based:** retrain every week or month. Suits stable problems where data keeps accumulating.
- **Performance-based:** retrain when labels arrive and performance falls below a threshold.
- **Drift-based:** **drift does not always mean performance dropped,** so confirm with a challenger.
- **Event-based:** re-validate whenever the product, pricing, process, sensor or data source changes.

**Every retrain is a new run and never overwrites the old model.** Shadow or canary first, then promote.

### Rollback

Keep the previous production artifact, schema and settings. Define automatic and manual triggers, the steps to switch, how to backfill data, and who owns the post-mortem.

**Gate 4C:** before release there is a dashboard, alert owner, label feedback, retrain rule, fallback and a **rollback rehearsal**. **A model without monitoring is not production-ready.**

---

## 6. Minimum model card

| Section | Content |
|---|---|
| Model details | Name, version, owner, date, framework, artifact URI |
| Intended use | Users, decision, prediction time, scope |
| **Not intended** | Forbidden uses, OOD, low coverage, high-risk situations |
| Training data | Source, period, samples, hash, label, cleaning and split |
| Evaluation | Metric, folds, frozen result, segments, uncertainty |
| Features | Main families, sensitive columns, availability, leakage controls |
| **Interpretability** | Method and parameters, global top 10 and rank stability, representative local cases, result of the protected-attribute proxy check |
| **Limitations** | Known failure modes, bias, missing data, extrapolation |
| Operations | Latency, threshold, monitoring, retraining, fallback, rollback |
| Governance | Reviewer, promotion record, privacy/security/fairness |

"Not intended" and "Limitations" are the heart of a model card. "No known limitations" usually means nobody thought hard about it.

---

## 7. Project skeleton

```
project/
├─ README.md            # Problem, data, how to run, results, limits
├─ requirements.txt     # Pinned dependencies
├─ config/              # Experiment settings; no secrets
├─ data/raw/            # Raw data, usually not committed
├─ data/processed/      # Processed data that can be rebuilt
├─ notebooks/           # Exploration; move real logic into src
├─ src/data.py          # schema, cleaning, features, pipeline
├─ src/train.py         # CV, models, tuning, artifacts
├─ src/predict.py       # batch / online inference
├─ tests/               # Few but critical data and pipeline tests
├─ reports/             # EDA, model card, decision log
└─ artifacts/<run_id>/  # model, OOF, metrics, predictions
```

- Pin Python and package versions. **A seed guarantees only part of reproducibility,** so also record hardware and libraries.
- Config files hold folds, seed, feature set and model parameters. Tokens and API keys go **only in environment variables**.
- **Raw data is read-only.** Code rebuilds every cleaning step; nobody overwrites a CSV by hand.
- Start with functions and the standard Pipeline. Add abstractions only when requirements settle (`se-minimal-implementation`).

**Gate 1A:** a new environment can follow the README to install, read sample data and run one smoke test. `git status` shows no raw data, tokens, large model files or local databases.

---

## 8. Limits of this workflow

In these cases keep the governance and validation principles, but **design the split, features and model separately**:

- **Time series:** seasonality, forecast horizon, backtesting, lag availability, hierarchy.
- **NLP / CV:** label quality, augmentation, pretrained models, GPU, content safety.
- **Causal inference:** treatment, counterfactual, identification assumptions. **Ordinary predictive importance cannot replace it.**
- **Recommendation / ranking:** user-item split, negative sampling, ranking metrics, online experiments.
- **High-risk domains** (medical, financial, hiring): stricter regulation, review, fairness, privacy and human-in-the-loop.

> Get the whole workflow running once, then add tools as risk and scale require. **Do not build a platform just because you want to do MLOps.** First prove that the data, validation and model process are correct.
