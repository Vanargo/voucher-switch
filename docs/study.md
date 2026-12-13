# Study specification · Voucher Switch

[Russian research notes](research.md) · [Data](data.md) · [Protocol 1.0](protocol.md) · [Software specification 1.0](design.md) · [Clarifications](decisions.md)

## Question and evidence

Would targeting the largest predicted change in response beat targeting high response probability at the same fixed number of offers? The unit is a row of the public test set. Repeated features can belong to distinct rows. Neither identity, redemption cost, response window nor profit can be recovered from these fields.

[Zhong et al., KDD 2022, §§3–4](https://arxiv.org/pdf/2207.09920v3) describe platform-targeted training data and randomized test assignments. The [public release](https://github.com/kailiang-zhong/DESCN/tree/main/data/Lazada_dataset) determines the file counts. The training groups may differ for reasons unrelated to treatment. A direct training-group difference would conflate selection and response. The predictions propose lists. The evaluation uses separate observations.

[Imai and Li, §§2.3 and 3.1](https://imai.fas.harvard.edu/research/files/indtreat.pdf) compare rules under equal budgets. [Baier and Stöcker](https://doi.org/10.1007/s11573-021-01068-3) discuss profit uplift, a different outcome. [Liu et al., §4.2.1](https://arxiv.org/pdf/2406.00335) examine duplicate processing. [Zhu et al.](https://proceedings.mlr.press/v267/zhu25s.html) examine heterogeneity in ranking evaluation. A [Lazada example](https://www.uplift-modeling.com/en/latest/tutorials/lazada-vouchers-data-analysis.html) already illustrates ranking metrics. Here we report both sides of a recipient switch and how conclusions depend on assignment assumptions at a specified budget. No claim of priority or new statistical theory.

The targeted review used English web and arXiv searches on 13 December 2026. The [search log](research.md#L30) records queries, counts of returned snippets, DOI checks, selection and limitations. The search covered accessible primary studies, related work and implementations. It could miss studies in closed indexes.

## Data contract

Use the authors’ original ZIP. The [release fingerprints](data.md#L11) include exact byte sizes and SHA-256 values for the archive and both tables. Accept only the named CSV members and LICENSE under lzd_data_public/. Reject duplicate member names. Ignore macOS metadata. Keep identifiers as nonempty strings. Check distinct keys within each part and no intersection. Require binary label and is_treat and 83 finite numeric features f0 through f82. Zero is a value.

| Set | Rows | Assigned / other | Positive assigned / other | Distinct profiles |
|---|---:|---:|---:|---:|
| Train | 926669 | 205480 / 721189 | 11638 / 6810 | 903954 |
| Test | 181669 | 94682 / 86987 | 3503 / 2893 | 179232 |

A profile hashes 83 little-endian binary64 values after normalizing signed zeros. Check cross-set matches directly. Keep the 4,388 matching test records for the primary analysis. Neither matching profiles nor distinct IDs establish independent people.

The two largest standardized assignment-group mean differences in test were f44 and f43. They were selected after inspecting assignments. Their groups (0,0), (1,0), (0,1) in f43,f44 order contain 14,489/13,215, 60,578/57,538 and 19,615/16,234 assigned/unassigned records. The [exploratory table](data.md#L44) gives Pearson’s statistic 129.992 on 2 degrees of freedom. This finding could reflect assignment, selection or feature construction. The archive had previously been read for checks, including labels. It is not a hidden holdout or an externally registered trial.

## Fixed lists

Fit one classifier per training arm. Use only the 83 features. The primary [histogram gradient boosting](https://scikit-learn.org/1.7/modules/generated/sklearn.ensemble.HistGradientBoostingClassifier.html) pair uses log loss, learning rate 0.1, 100 iterations, 15 leaves, minimum 50 samples per leaf, L2 strength 1, 255 bins, seed 20261213, no early stopping or categorical inference. The alternative [logistic models](https://scikit-learn.org/1.7/modules/generated/sklearn.linear_model.LogisticRegression.html) have intercept, L2, C=1, lbfgs, tolerance 0.0001 and 1000 iterations with [scaling](https://scikit-learn.org/1.7/modules/generated/sklearn.preprocessing.StandardScaler.html) fitted separately in each arm. Non-convergence stops the run. [Keep test outcomes out of learning](https://scikit-learn.org/stable/common_pitfalls.html).

For m1 and m0 predicted with and without assignment, P takes the top K by m1 and U by m1−m0. Break ties in ascending SHA-256 order over UTF-8 voucher-switch-v1| followed by the exact key, then by key bytes. R averages over uniform K-subsets, hence each record has weight K/N. A replacement adds one record and removes one. Both lists have K entries and twice the replacement count changes membership.

## Computation

For A−B define d=A−B at each row, Z=dY using binary response Y, and assignment T. The fixed-list target per 10,000 rows is 10000/N times the sum of d times the individual difference Y(1)−Y(0). This requires consistency, no interference, features available before assignment, fixed lists and no distorting selection within comparison groups. Real assignment and feature timing remain uncertain.

S0 conditions on the observed number treated with uniform assignment across the whole table. S1 assumes independent uniform assignment within each of the three exploratory groups conditional on treated counts. For group h use w=N_h/N. Include zero contributions in the arm means and use sample variances with divisor n−1.

```text
D = 10000 sum_h w_h (mean(Z_h1) − mean(Z_h0))
V = 10000² sum_h w_h² (var(Z_h1)/n_h1 + var(Z_h0)/n_h0)
interval = D ± c sqrt(V)
```

See [Liu and Yang, theorem 2 and remark 2](https://arxiv.org/pdf/1908.01628). Large-sample coverage is conditional and omits uncertainty in group selection, retraining and changes of population. The [Bonferroni method](https://www.itl.nist.gov/div898/handbook/prc/section4/prc473.htm) gives c at normal quantile 1−0.05/6 for the three primary comparisons within each scenario, separately. Other runs use 0.975.

S2 assumes binary potential outcomes, consistency and no interference without specifying assignment. For treated records the possible difference is [Y−1,Y], otherwise [−Y,1−Y]. Multiply by d, sum minima and maxima separately and scale by 10000/N. The resulting bounds include zero and carry no confidence level.

## Decision and sensitivity

H1 concerns U−P in S1 at 18,166 offers. Require the lower endpoint strictly above zero. A negative upper endpoint favors P. Otherwise the result is inconclusive. H2 checks whether the S0 and S1 decisions differ. Report sign and width changes without testing the difference between estimates. Identical policies have exact difference zero. Missing arms prevent estimation. Fewer than two rows per arm preclude sample variance. For different rules do not infer a winner with zero estimated variance or fewer than 20 nonzero contributions in either arm across the population. The threshold is a precaution, without a guarantee of adequacy.

Run U−P, U−R and P−R for S0, S1 and S2 at 5, 10, 20, 30 and 50% rounded down. Also change one factor at 10% at a time, using the alternative classifiers or excluding matching test profiles and reranking 177,281 rows for 17,728 offers. The latter changes the population. Report all outcomes. [Trial criteria](decisions.md) also require beating random choice. No live deployment recommendation. Known post-assignment features preclude proposing such lists.

## Acceptance

The [eight-row fixture and unequal-group example](design.md#L29) check 2 replacements, D=5000, V=12500000, bounds [0,5000], abstention and a weighted difference of zero. Compare exact counts and numeric values within 1e−9 + 1e−9 times the absolute reference. Reconstruct totals and second moments independently from grouped counts. Check the three-comparison identity, reversal, edge budgets, forbidden inputs, corrupted outputs and replay.

The test strategy follows [NASA §5.3](https://www.nasa.gov/reference/5-3-product-verification/) for requirement checks and the public [US DoD guide §2.3.1](https://www.cto.mil/wp-content/uploads/2025/02/TE_of_AIES_Guidebook_Final_26Feb25.pdf#page=52) for documenting data, model conditions and tests. The project-specific thresholds are local choices.
