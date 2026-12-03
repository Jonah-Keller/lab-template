# Statistics playbook

Which question needs which design, test or model, and which established package (and lab helper) does it. Use it with `/plan-analysis` before any model is fitted and with `/stats-check` after.

Rules that apply everywhere:

1. **Write the plan first** (`docs/analysis_plan.md`): estimand, primary outcome, primary model, testing families, sensitivity ladder. Anything decided after seeing results is labelled post hoc.
2. **Report effect sizes with 95% CIs**, not only P values. P values are two-sided. "No significant difference" is not "no difference": give the CI.
3. **One primary outcome and one primary analysis.** Everything else is secondary (with a declared multiplicity family) or exploratory (no adjusted P; say so).
4. **Use a package, not hand-rolled maths.** Lab helpers (`stats/python/labstats`, `stats/R`) are thin wrappers that fix the house conventions; they never replace the package.
5. **Seed 42** for anything random (matching order, bootstrap, MI, CV), from `config/study.yaml`.
6. **Counts under `privacy.min_cell` are masked** in every output that leaves the machine (`suppress_small`).

Helper names are the same in both languages (Python `labstats.<module>.<fn>`, R `<fn>` after `source(vendor/stats/R/load.R)`).

---

## 1. Describe the cohort

| Question | Do | R | Python | Lab helper |
|---|---|---|---|---|
| Baseline characteristics by group | Table 1: mean (SD) or median [IQR], n (%), **SMD** (not P values) | `gtsummary::tbl_summary`, `tableone::CreateTableOne` | `tableone` (PyPI) | `table_one()` (both; masks small cells) |
| How did we get from source to analysed cohort? | CONSORT / STROBE flow with counts at every exclusion | figlib `fl_consort` | figlib `consort` | stage 01 writes `results/01_cohort/consort.csv` |
| Missingness | Count and % missing per variable, by group; pattern | `mice::md.pattern`, `naniar` | `pandas.isna().mean()` | Table 1 adds a "missing" row |

Normality is judged from the histogram and the question, not a Shapiro test (large n rejects everything, small n nothing). Skewed (length of stay, NIHSS, costs, biomarkers): median [IQR].

## 2. Compare groups

| Outcome | 2 independent groups | >2 independent groups | Paired / repeated | Effect size to report |
|---|---|---|---|---|
| Continuous, roughly normal | Welch t-test (`t.test`, `scipy.stats.ttest_ind(equal_var=False)`) | ANOVA (`aov`, `statsmodels ols + anova_lm`) | paired t (`t.test(paired=TRUE)`, `ttest_rel`) | mean difference (95% CI); Cohen's d |
| Continuous, skewed / ordinal | Wilcoxon rank-sum (`wilcox.test`, `mannwhitneyu`) | Kruskal-Wallis (`kruskal.test`, `scipy.stats.kruskal`) | Wilcoxon signed-rank (`wilcoxon`) | Hodges-Lehmann shift or median difference (95% CI) |
| Binary | chi-square, or Fisher if any expected cell < 5 (`chisq.test`, `fisher.test`; `scipy.stats.chi2_contingency`, `fisher_exact`) | chi-square | McNemar (`mcnemar.test`, `statsmodels mcnemar`) | risk difference and risk ratio / OR (95% CI) |
| Ordinal scale (mRS, GOS-E) | **Shift analysis**: proportional odds (Section 4) | same | — | common OR (95% CI) + Grotta bars (figlib `grotta`) |

Adjusting for confounders turns any of these into a regression (Section 3/4). For >2 groups follow-up comparisons, declare the family and adjust (Tukey for ANOVA contrasts, BH otherwise).

## 3. Association and prediction (continuous outcome)

| Question | Model | R | Python | Lab helper |
|---|---|---|---|---|
| Is X associated with continuous Y, adjusted? | Linear regression | `lm` + `broom::tidy(conf.int=TRUE)` | `statsmodels.formula.api.ols` | `fit_one(model="ols")` |
| Two continuous variables, unadjusted | Pearson (linear, normal) or Spearman (monotone) with 95% CI | `cor.test` | `scipy.stats.pearsonr(...).confidence_interval()`, `spearmanr` | — |
| Non-linear dose-response | Restricted cubic spline, 3-5 knots at Harrell percentiles | `rms::rcs` or `splines::ns` in the model | `patsy cr()` / `bs()` in a formula | figlib `spline` panel |
| Agreement between two measurements | Bland-Altman limits; ICC | `blandr`, `irr::icc` | `pingouin.intraclass_corr` | — |

Check: residuals vs fitted (linearity, constant variance), influential points (Cook's D), and VIF when covariates are correlated. Do not dichotomise a continuous exposure unless a clinical cut-point is the question.

## 4. Binary, ordinal and count outcomes

| Outcome | Model | R | Python | Report | Lab helper |
|---|---|---|---|---|---|
| Binary (death, hemorrhage, good outcome) | Logistic | `glm(family=binomial)` | `smf.logit` | OR (95% CI); if outcome common (>10%) also adjusted risk difference / RR via `marginaleffects` (R) or g-computation | `fit_one(model="logit")` |
| Binary, rare outcome or few events | Firth penalised logistic | `logistf` | `firthlogist` | OR (95% CI) | — |
| Ordinal (mRS 0-6 shift) | Proportional odds | `MASS::polr`, `ordinal::clm` | `statsmodels OrderedModel` | common OR (95% CI); check PO (Brant / `clm` nominal test); if violated, report dichotomised mRS 0-2 as well | `fit_one(model="ordinal")` |
| Count, rate (seizures, admissions) | Poisson with log(person-time) offset; negative binomial if overdispersed (variance >> mean) | `glm(family=poisson)`, `MASS::glm.nb` | `smf.poisson`, `smf.negativebinomial` | IRR (95% CI) | `fit_one(model="poisson"/"negbin", offset=)` |
| Many zeros | zero-inflated / hurdle | `pscl::zeroinfl` | `statsmodels ZeroInflatedPoisson` | — | — |

**Events per variable**: about 10 events (outcome cases for logistic; the smaller of events/non-events) per model degree of freedom is the floor for an unpenalised model. Below that, reduce covariates (use the DAG), use Firth, or penalise.

## 5. Time to event

| Question | Model | R | Python | Lab helper |
|---|---|---|---|---|
| Survival curves by group | Kaplan-Meier + log-rank; at-risk table | `survival::survfit`, `survdiff` | `lifelines.KaplanMeierFitter`, `logrank_test` | figlib `km` |
| Adjusted hazard ratio | Cox PH | `survival::coxph` | `lifelines.CoxPHFitter` | `fit_cox`, `cox_table` (adds PH test, n, events) |
| PH violated (Schoenfeld P < 0.05, crossing curves) | Time-varying coefficient (`tt()`), stratify on the violating covariate, split follow-up, or report RMST difference | `coxph(... + tt(x))`, `survRM2::rmst2` | `CoxTimeVaryingFitter`, `lifelines.utils.restricted_mean_survival_time` | `fit_cox(strata=)` |
| A competing event prevents the outcome (death before re-bleed) | Cumulative incidence (Aalen-Johansen) + Fine-Gray subdistribution HR **and** cause-specific Cox | `tidycmprsk::cuminc`, `crr`; `survival::finegray` | `lifelines.AalenJohansenFitter`; Fine-Gray not in lifelines (use R) | figlib `km(cumulative_incidence=True)` |
| Exposure starts after time zero (treatment given later) | Avoid immortal-time bias: landmark analysis or time-varying exposure (counting-process data) | `survival::tmerge`, `survSplit` | `lifelines.utils.to_long_format` + `CoxTimeVaryingFitter` | labkit `landmark_days` pattern |
| Clustered / recurrent events | robust SE clustered on patient or site; frailty; Andersen-Gill | `coxph(cluster=)`, `frailty()` | `CoxPHFitter(cluster_col=)` | `fit_cox(cluster=)` |

Time zero must be the same moment eligibility is met and exposure is assigned (target-trial emulation). Report median follow-up (reverse KM), events per group, and the PH check.

## 6. Confounding: matching, weighting, adjustment

| Step | R | Python | Lab helper |
|---|---|---|---|
| Choose covariates from a DAG (confounders, not mediators or colliders) | `dagitty` (adjustment sets) | `dagitty.net` | `/plan-analysis` draws it in `docs/analysis_plan.md` |
| Propensity score | `glm(binomial)`; `WeightIt` | `statsmodels Logit` | `propensity_scores` |
| 1:1 nearest-neighbour matching, caliper 0.2 SD of logit PS | **`MatchIt::matchit`** (also optimal, full, exact matching) | greedy matcher | `ps_match` (R, MatchIt) / `match_nearest` (Py) |
| Inverse probability weights (ATE / ATT), stabilised, report max weight and ESS | `WeightIt::weightit` | — | `iptw_weights` |
| Balance: SMD before and after, target \|SMD\| < 0.1 | **`cobalt::bal.tab`, `love.plot`** | — | `balance_table` + figlib `love`, `ps_mirror` |
| Outcome model in matched / weighted data | `coxph(..., cluster = subclass)` or `weights=`, robust SE | `CoxPHFitter(cluster_col= / weights_col=, robust=True)` | `fit_cox(cluster=, weights=)` |
| Doubly robust | `WeightIt` + covariates in outcome model; `AIPW`, `tmle` | `zepid` | — |

State the estimand (ATE vs ATT). Matching discards unmatched treated patients: report how many, and that the estimand moved. Never test balance with P values.

## 7. Repeated measures and clustering

| Data | Model | R | Python |
|---|---|---|---|
| Repeated measures per patient (trajectories) | Linear mixed model, random intercept (+ slope) | `lme4::lmer`, `lmerTest` | `statsmodels.mixedlm` |
| Binary/count repeated | GLMM or GEE (population-average) | `lme4::glmer`; `geepack::geeglm` | `statsmodels GEE` |
| Patients within sites/surgeons | random intercept for site, or robust SE clustered on site | `lmer(... + (1|site))` | `mixedlm(groups=site)` |

Report the fixed effect (95% CI) and the ICC or random-effect variance. figlib `trajectory` plots model-based means with CI bands.

## 8. Multiple testing

1. **Declare families before fitting** in `config/study.yaml` (`testing.families`): name, method, members. Example: `primary` (one test, no adjustment), `secondary_outcomes` (BH), `subgroups` (interaction P, BH, exploratory), `proteins` (BH across all assays).
2. The primary analysis is not adjusted. Secondary families use **Benjamini-Hochberg** (`bh`, `bh_by`) unless the family is a handful of co-primary claims (Bonferroni/Holm).
3. Subgroups: test **interaction** (exposure x subgroup), not P values within each subgroup; show a forest (figlib `forest`).
4. Omics (proteins, genes): BH within the declared family; report q values; volcano (figlib `volcano`); pathway enrichment with `fgsea` / `decoupler` on the full ranked list, not on the significant subset.

Code: `require_family("secondary_outcomes", study)` refuses an undeclared family; `run_batch(..., family=)` fits and adjusts in one go.

## 9. Missing data

| Situation | Do | R | Python |
|---|---|---|---|
| < 5% missing in covariates, plausibly MCAR | Complete-case is acceptable; say so | — | — |
| More, or missing depends on observed data (MAR) | **Multiple imputation** (m >= 20, include the outcome and the event indicator / Nelson-Aalen in the imputation model), fit in each, pool with Rubin's rules | `mice` + `pool()` | `statsmodels.imputation.mice.MICE` |
| Missing outcome / loss to follow-up | Report it by group; IPCW or tipping-point analysis as sensitivity | `ipw`, `WeightIt` | — |

Never impute the exposure or outcome silently. Report the analysed n in every table and figure legend.

## 10. Sample size and power

Retrospective cohort: the sample is fixed, so report the **minimum detectable effect** at 80% power, or the precision (expected CI width), not a post hoc power for the observed effect.
- Two proportions / means: R `pwr::pwr.2p.test`, `power.t.test`; Python `statsmodels.stats.power`.
- Time to event: required **events** (Schoenfeld): `powerSurvEpi::ssizeCT`, or events = (z_a + z_b)^2 / (p(1-p) log(HR)^2).
- Logistic / Cox: check events per variable (Section 4).
- Prediction models: `pmsampsize` (Riley et al.).

## 11. Sensitivity analyses (the ladder)

Declare in `config/study.yaml` (`sensitivity.ladder`) and run with `run_cox_ladder` (stage 05). A standard ladder:

| Level | What it tests |
|---|---|
| L0 Unadjusted | crude association |
| L1 Minimal (age, sex) | demographic confounding |
| L2 Fully adjusted (DAG set) | the primary analysis |
| L3 PS matched | model dependence / extrapolation |
| L4 IPTW | a different estimand (ATE) and weighting |
| + Complete case vs MI | missing data |
| + Alternative outcome / exposure definition, landmark, exclude early events | misclassification, reverse causation |
| + Negative-control outcome | residual confounding |
| + **E-value** for the primary estimate (`evalue`) | how strong an unmeasured confounder would have to be |

The headline estimate should be stable across the ladder; if it is not, that is the finding.

## 12. Prediction models (if the question is "who will", not "does X cause")

Penalised regression (`glmnet`; `sklearn` / `statsmodels`), internal validation by bootstrap optimism correction, discrimination (C statistic with CI), **calibration** (slope, intercept, plot), decision-curve analysis (`dcurves`). Report with **TRIPOD+AI**. Never report only AUC.

## 13. Reporting checklists

| Design | Checklist |
|---|---|
| Cohort, case-control, cross-sectional | **STROBE** (and RECORD for routinely collected data: TriNetX, Epic Cosmos, UK Biobank, claims) |
| Target-trial emulation | TARGET guideline |
| Randomised trial secondary analysis | **CONSORT** (+ the trial's SAP) |
| Prediction model | **TRIPOD+AI** |
| Diagnostic accuracy | STARD |
| Systematic review / meta-analysis | PRISMA (`metafor`) |
| Omics / biomarker discovery | REMARK (prognostic markers); MIQE etc. for assays |

`/reviewer-pass` walks the checklist for the chosen design.

## 14. Effect-size phrasing (journal style)

Text never types a number. Producers write raw values to `results/stats_manifest.yaml` with `write_stats` (`est_ci`, `p_value`, `n_pct`, `value`); the manuscript cites `{{ stat("primary_hr") }}` and the builder formats it with figlib (`fmt_est_ci`, `fmt_p`) in the journal's style: NEJM "0.78 (0.66 to 0.92)", JAMA "0.78 (95% CI, 0.66-0.92)".
