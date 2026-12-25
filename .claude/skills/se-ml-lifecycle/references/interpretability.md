# Model Interpretability

**What you explain is not the model but the decision.** An explanation without a named reader and purpose is a bar chart nobody can use.

Precondition: **explaining a model with a broken validation design only explains its leakage.** Do not start before Gate 1 passes.

---

## 1. Ask four questions first

| # | Question | If you get it wrong |
|---|---|---|
| 1 | **Who will read it?** Regulator, domain expert, engineer or end user | Wrong language: they cannot understand or use it |
| 2 | **What must it answer?** "What does the model rely on overall?" or "why this result for this case?" | A global method cannot answer a local question |
| 3 | **What will they decide?** Release, manual review, change features, appeal | The output drives no decision |
| 4 | **Is causality needed?** | **Predictive importance is never causality.** If you need it, design an experiment |

### What each reader gets (see `rules/register.md`)

| Level | Reader | Give | Do not give |
|---|---|---|---|
| **L1** | Business, end users, regulators | Reason codes, contrasts ("if income were X higher, the result would flip") | SHAP values, feature names |
| **L2** | Domain experts, reviewers | Contribution and direction by feature family, and whether it matches domain knowledge | Raw one-hot columns |
| **L3** | Engineering, data science | Full attribution, rank stability, background data settings, method parameters | Nothing withheld |

**The only legitimate path between L1 and L3 is L2.** Handing a SHAP plot straight to the business is a common mistake.

---

## 2. Two levels

| | Global | Local |
|---|---|---|
| Question | What does the model rely on **overall**? | Why did **this case** get this result? |
| Use | Choosing features, finding leakage, comparing with domain knowledge | Manual review, answering complaints, appeals, debugging one case |
| Methods | Permutation importance, SHAP global summary, PDP | SHAP local, LIME, counterfactual |
| Trap | The average hides segment differences | One case does not generalize to all |

**You need both.** Global alone cannot answer a complaint. Local alone cannot show whether the model makes sense overall.

---

## 3. Choosing a method

### By model family

| Model | First choice | Why | Watch for |
|---|---|---|---|
| Linear / GLM | Coefficients plus standardized effect sizes | They are the explanation | Scale first; one-hot has a baseline class; collinearity makes coefficients unstable or flips their sign |
| Tree / boosting | **TreeSHAP** | Exact and fast | `feature_perturbation` set to `tree_path_dependent` or `interventional` **gives different answers**. Record which you chose |
| Any model | Permutation importance | Model-agnostic, tied directly to the metric | Run it on **validation**, not train; collinear features mask each other |
| Any model | KernelSHAP | Model-agnostic | Slow and approximate; sample large data |
| Black box | Global surrogate | Approximates it with an explainable model | **You must report fidelity** (the surrogate's R² or accuracy against the original). A surrogate with low fidelity explains a different model |

### By question

| You want to know | Use |
|---|---|
| Which features matter | Permutation importance (tied to the metric) + global SHAP (tied to predictions) |
| How a feature affects predictions | PDP (average) + ICE (individual, shows heterogeneity) |
| Why this case | Local SHAP + ranked top-k reason codes |
| What would flip it | **Counterfactual / actionable recourse** |
| Where the model is systematically wrong | **Residual slices**, usually the best source of the next engineering hypothesis |
| Whether two features interact | SHAP interaction values + 2D PDP |

---

## 4. Ten traps

This is the most important section here. Every one of these produces a conclusion that looks professional and is wrong.

1. **Importance is not causality.**
   The model relying on X does not mean X causes Y. X may be a proxy for Y, a downstream result or a product of a shared cause.
   → Write only "the model relies on". For causality, design an experiment.

2. **Collinear features split the importance.**
   With two features correlated at 0.95, permutation importance may be near 0 for each, because shuffling one leaves the other to fill in.
   → Cluster features first, permute **groups**, and do not draw conclusions about a single column.

3. **Computing importance on train.**
   It shows what the model memorized, not what it learned.
   → **Always compute on validation or OOF.**

4. **With correlated features, PDP invents samples that do not exist.**
   Fixing the area at 200 m² while sweeping "rooms = 1" describes a home that does not exist, so the output there means nothing.
   → Check that real data supports the swept region. For correlated features use ALE or stay within the supported range.

5. **The SHAP background dataset changes the answer.**
   Everyone, one segment or a zero baseline each give different attributions.
   → **Record how the background was chosen** and state it in the report.

6. **Reporting only `mean(|SHAP|)` loses direction.**
   A feature that pushes half the people up and half down looks "very important" after taking absolute values, yet you do not know what it does.
   → Also report the distribution of direction, or read the beeswarm plot.

7. **Importance from a single model is unstable.**
   A different seed or fold can change the ranking a lot.
   → **Compute rank stability across folds and seeds** and report only the stable part.

8. **Explaining an invalid model.**
   In a model with leakage, the "important feature" is the leak.
   → This is actually **a good way to find leakage**. When a column that should not matter ranks first, it is usually a leak.

9. **A post-hoc explanation is not how the model really works.**
   SHAP is the output of an attribution framework, not a recording of the mechanism. It is normal for two methods to give different explanations.
   → For high-risk uses, prefer an **inherently interpretable** model to a black box explained afterwards.

10. **Answering an individual with a global explanation.**
    "Overall, income matters most" does not answer "why was I refused?".
    → Use local explanation and a counterfactual for individual cases.

---

## 5. Stability checks (without them, do not report)

```
For each candidate explanation:
  1. Recompute across folds    → rank correlation of the top 10 (Spearman)
  2. Recompute across seeds    → same
  3. Recompute by segment      → is the ranking consistent in the main segments?
  4. Use a different method    → do the top 5 from permutation and SHAP overlap?
```

How to judge:

| Observation | Conclusion |
|---|---|
| High rank correlation across folds, top 5 overlap across methods | May be reported as [confirmed] |
| Stable across folds but methods disagree | Report as [inferred] and say what each method gave |
| Unstable across folds | **Do not report a ranking.** Say only "no stable dominant feature" [confirmed: rank correlation 0.2 across 5 folds] |
| Run only once | [unverified]. This is a picture, not a conclusion |

---

## 6. Attaching evidence grades (see `rules/evidence-grades.md`)

```
The model relies mainly on loan_amount and credit_history
  [confirmed: permutation importance on OOF, 5 folds × 3 seeds,
   rank correlation of the top 3 is 0.91; commands and output in artifacts/run_0042/]

A high debt ratio raises the predicted default value
  [inferred: SHAP rises monotonically in this range, but interaction with income not ruled out]

Lowering the debt ratio would lower the actual default rate
  [candidate: this is a causal claim, which predictive importance cannot support.
   It needs an A/B test or quasi-experimental design]

Whether the explanation is stable for people over 45
  [unknown: only 87 OOF samples in that segment, so the ranking is not reliable]
```

**The most common mistake is writing the third in the tone of the first.**

---

## 7. Regulation and high-risk uses

Do this only when needed. Do not front-load it in a prototype. These are engineering pointers, not legal advice; confirm the actual obligations with a specialist.

| Situation | What it needs |
|---|---|
| Regulated decisions such as credit, hiring or insurance | Case-level **reason codes** (readable, open to appeal), and evidence that the model does not use protected attributes |
| Having to explain "why was it refused?" | A local explanation plus a **counterfactual** (what would flip it), and the advice must be **actionable** ("lower your age" is not) |
| Fairness review | Error rate, coverage and calibration by group, not just the overall metric |
| Manual review process | An explanation readable within the reviewer's time budget, usually **top-3 reason codes** and not a full SHAP plot |

**Proxies for protected attributes are the key point.** Removing the gender column does not mean the model does not use gender; a postcode may carry it. Check by seeing whether the protected attribute can be predicted from the remaining features.

---

## 8. Deliverable

An interpretability report contains at least:

```markdown
## Method and settings
- Model family, explanation method, version
- How the SHAP background was chosen, and the feature_perturbation setting
- Which data it was computed on (OOF / validation / frozen holdout)

## Global
- Top 10 features + direction + rank stability across folds/seeds [evidence grade]
- Where it matches or conflicts with domain knowledge (conflicts are usually the most valuable finding)
- Results by feature group (after handling collinearity)

## Local
- At least 3 representative cases: one typical, one borderline, one with a large error
- Each with top-k reason codes and a counterfactual

## Failure modes
- At least three: what kind of input makes the model wrong, and in which direction
- Affected segments and sample sizes

## Where not to use it
- OOD conditions, low-coverage ranges, decisions it should not be used for

## What cannot be claimed
- State explicitly: this report establishes no causal relationship
```

Also update `Not intended`, `Limitations` and `Features` in the **model card**.

---

## Gate 3F (full version)

It passes only when **all** of these hold:

- [ ] Gate 1 has passed (**explaining an invalid model is meaningless**)
- [ ] The explanation method suits the model family, and its parameters (background, perturbation mode) are recorded
- [ ] Global importance was computed on validation or OOF, **not train**
- [ ] Collinearity was handled: conclusions are about feature **groups**, not single columns
- [ ] Rank stability across folds and seeds was measured, and nothing unstable was reported as a conclusion
- [ ] At least 3 local cases with counterfactuals and actionable advice
- [ ] **At least three main failure modes** can be named, with affected segments and sample sizes
- [ ] The report has **no causal wording**, or every causal claim is marked [candidate] with the experiment it needs
- [ ] `Limitations` and `Not intended` in the model card were updated
