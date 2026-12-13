# Which recipients change, and what is the estimated gain?

[Русская версия](results.ru.md) · [Interactive summary](../examples/lazada.html) · [Full comparison table](../examples/results.csv)

13 December 2026 · [Protocol 1.0](protocol.md) · [Software 1.1](revision.md) · [Study methods](study.md)

## Primary finding

For the 181,669 public Lazada test records, P ranked predicted response with a voucher. U ranked the difference between response predictions with and without a voucher. Each list held 18,166 records. They shared 9,969 and disagreed on 16,394. Switching from P to U would replace 8,197 recipients, or 45.12% of the list.

All differences below are responses per 10,000 test records. In the primary grouped analysis (S1), adding the U-only recipients contributes +2.44 and dropping the P-only recipients contributes −3.93. Their sum is −1.49 after rounding. This comparison concerns hypothetical offers in a fixed archive. No customers were contacted.

| Comparison | S0, overall assignment | S1, within groups | S2, possible range |
|---|---:|---:|---:|
| U − P | −5.02 [−15.96, 5.91] | −1.49 [−12.44, 9.45] | −450.71 to 451.70 |
| U − R | 1.15 [−9.62, 11.93] | −2.87 [−13.65, 7.91] | −887.87 to 912.06 |
| P − R | 6.17 [−6.17, 18.52] | −1.37 [−13.67, 10.92] | −888.36 to 911.56 |

Source [comparison rows 11–19](../examples/results.csv#L11). R averages random lists at the same budget. Brackets give approximate simultaneous 95% intervals within each assignment scenario. S2 drops the random assignment assumption. Its limits have no assigned probability.

**H1 received no support.** The primary U−P interval includes both losses and gains. **H2 did not occur.** Accounting for groups moved the estimate by +3.53 and increased interval width by 0.027. The sign and the inconclusive decision stayed the same. Neither observation establishes equivalence. Neither rule clearly outperformed random choice at 10%. The [criteria for proposing a new trial](decisions.md) failed.

## Sensitivity

| Budget or change | Offers | Replacements | S0, U − P | S1, U − P |
|---|---:|---:|---:|---:|
| 5% | 9,083 | 4,400 | 1.04 | 3.78 |
| 10% primary | 18,166 | 8,197 | −5.02 | −1.49 |
| 20% | 36,333 | 13,554 | −7.13 | −3.62 |
| 30% | 54,500 | 18,503 | −10.18 | −6.83 |
| 50% | 90,834 | 27,020 | −8.09 | −4.90 |
| 10% logistic models | 18,166 | 12,052 | −3.16 | 1.80 |
| 10% excluding matches | 17,728 | 7,694 | −8.96 | −6.15 |

Source [all 63 rows](../examples/results.csv). Every grouped U−P interval includes zero. The 5% estimate and the alternative model estimate are positive in S1. Excluding 4,388 overlapping profiles changes the population to 177,281 and yields a more negative estimate. In S0 alone, descriptive intervals favor P over U at 30% and after excluding matches. They favor P over R at 20%, 30%, 50% and after excluding matches. Selecting the best budget retrospectively would change the question.

The [assignment groups](data.md#L44) were selected after inspection. The intervals omit selection uncertainty. Feature timing, the assignment procedure in the released records, repeated people and response meaning are unresolved. The results cannot support a rollout, sales estimate or profit calculation. A future study would need documented pre-offer features, assignment probabilities, response definition and follow-up window.

## Files

Each results row identifies a population and model pair (case), size n, offers k, scenario and contrast. The primary flag selects the simultaneous intervals. The columns added and removed are signed contributions to U−P. Changed share divides twice the replacements by n, replaced share divides replacements by k. Ties count all equal scores crossing a cutoff. Blank fields are unavailable or inapplicable. The local cells table splits group, assignment and U/P membership into counts and positive outcomes. The public summary omits these detailed counts to limit disclosure. [Run evidence](evidence.json) and [checks](checks.md) document repeatability.
