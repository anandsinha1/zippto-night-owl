# Zippto Night Owl: are late-night orders making or losing money?
**Answer: losing.** Rs -21.52 contribution margin per night order since launch, against Rs +97.17 by day.
## 1. Data quality
| Issue | Rows affected | Fix |
|---|---|---|
| Duplicate order_id | 3,702 extra rows | Keep one per order_id, preferring the app copy. Duplicate pairs agree on time once converted to IST |
| UTC timestamps (legacy_pos, trailing Z) | 102,224 raw rows | Add 5h30 before any date or hour logic |
| City spelling variants | 102,359 raw rows | Take city from the store master |
| Refunds as negative rows (id ends -R) | 10,005 after de-duplication | Not counted as orders; joined to the original order |
| Test orders (is_test, customer C_TEST_QA) | 917 raw, 900 after de-duplication | Excluded |
| Cancelled orders | 8,661 | Excluded |

Row counts: 340,249 raw; 336,547 after de-duplication; 335,647 after test orders; 326,986 after cancellations; **316,981 delivered orders** after removing refund rows.
## 2. Unit economics
Net revenue = 22% x (GMV - discount) + delivery fee. Subtract rider cost by IST hour, Rs 7 packaging and Rs 2,300 per night-enabled store per night (16 stores x 56 nights = Rs 20.6 lakh, including any empty store-nights).
| Per order since launch | Night | Day |
|---|---|---|
| Net revenue | Rs 113.71 | Rs 138.99 |
| Rider | Rs 58.00 | Rs 34.81 |
| Packaging | Rs 7.00 | Rs 7.00 |
| Night store | Rs 70.23 | Rs 0 |
| Contribution margin | Rs -21.52 | Rs 97.17 |

The cost sheet gives no day store cost, so the day figure is not fully loaded. Refunds are not deducted, following the cost sheet's revenue definition. Deducting 22% of refunds gives night Rs -24.36; deducting them in full gives Rs -34.44. City and hour-band detail is in the last table.
## 3. Experiment: free night delivery
**Randomisation.** 21,098 free vs 20,902 control (sample ratio p = 0.34); city mix p = 0.49; pre-launch orders and GMV balanced. Tenure differs by 3 days (p = 0.009), small in size; adjusting for tenure and pre-launch orders leaves the conclusions unchanged (night orders per user +0.097; total margin per user Rs -7.10, CI -12.28 to -1.93). Control paid Rs 25 at night, free group Rs 0; both paid Rs 15 by day.

**Effect.** Conversion +0.35 points (not significant). Night orders per user +0.097 (+14.9%). Night AOV unchanged. Margin per night order, before store cost, Rs 62.0 to Rs 37.3. Total margin per user Rs -7.47. All tests use one row per assigned user; ratio metrics use the delta method. Secondary metrics are not corrected for multiple testing.

**Novelty.** Strong. Lift fell from 37% (week 1) to 0% (week 8); the difference in weekly trend is highly significant. The 8-week average overstates what to expect from here.
## 4. Scenario: everyone pays the night fee
Control behaviour scaled to all users: Bengaluru Rs +7.6 per night order, Mumbai Rs -1.1, Gurugram Rs -46.4, Hyderabad Rs -43.3. Overall loss would fall from about Rs 6.3 lakh to Rs 3.7 lakh per 8 weeks, but nights would still lose money. This is an estimate, not a measured result.
## 5. Bonus
**Do night users order more by day?** No. Night users had 3.45 pre-launch orders against 3.40 for others, and 3.44 day orders each after launch for both. Difference in change: -0.053 orders (95% CI -0.114 to +0.008). This is observational: users chose whether to order at night.

**4-week night forecast** (city by weekday average of the latest 4 weeks): about 3,570 orders a week (Bengaluru 1,211; Mumbai 1,104; Gurugram 642; Hyderabad 613). Holding out weeks 7-8 gave 3.0% weekly and 8.3% daily error by city. It assumes no trend and no policy change, and does not model holidays such as New Year.
## 6. AI judgment
**Where AI helped.** Claude profiled the files, wrote the cleaning SQL, analysis, dashboard and drafts.

**How it was checked.** Duplicate and UTC counts were found in pandas profiling and again in SQL. Headline margins were re-aggregated in pandas (same cleaned table, so this does not test the cleaning rules). Pre-launch night orders are zero after time-zone conversion, which supports the UTC rule. The dashboard reproduces Q6 and Q8.

**Where AI was wrong.** Claude's first dashboard-extract query used "week" as a column alias, which DuckDB rejected; the dashboard then failed its test because no data file had been written. Renaming the alias fixed it and the night margin matched Q6.
