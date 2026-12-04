# Ablations and failure analysis
All main comparisons use paired draws. At a fixed tail count every exact policy must match the fully evaluated frontier. The contrasts below report mean cost or loss; file columns identify units.
## Cost of an order at k=1
Full queries every cell. Fixed and random_order prune with the listed order and one shuffled order per row respectively. Online uses completed rows. Hard, greedy and DP purchase eight external reference rows. Random_full consumes whole rows; area schedules the largest optimistic archive improvement.

| dataset | area | dp | fixed | full | greedy | hard | online | random_full | random_order |
|---|---|---|---|---|---|---|---|---|---|
| digits | 77.35 | 104.40 | 86.29 | 144.00 | 104.42 | 104.43 | 56.85 | 144.00 | 80.33 |
| fashion | 90.48 | 110.36 | 93.42 | 144.00 | 110.36 | 110.67 | 63.58 | 144.00 | 92.88 |
| fresh_digits | 119.59 | 123.82 | 156.95 | 192.00 | 123.82 | 123.54 | 76.77 | 192.00 | 123.08 |
| timm | 259.35 | 202.72 | 343.18 | 480.00 | 202.72 | 206.82 | 165.12 | 480.00 | 259.80 |
| usps | 74.38 | 101.58 | 81.38 | 144.00 | 101.58 | 101.67 | 53.42 | 144.00 | 76.88 |
## Changing the objective to the bottom-two mean
Two adverse conditions can be needed for a certificate, increasing the value of subsequent queries. Greedy can show zero immediate rejection on early prefixes. The exact reference recurrence remains valid.

| dataset | area | dp | fixed | full | greedy | hard | online | random_full | random_order |
|---|---|---|---|---|---|---|---|---|---|
| digits | 97.87 | 122.35 | 111.56 | 144.00 | 122.35 | 121.78 | 80.03 | 144.00 | 100.75 |
| fashion | 104.75 | 130.06 | 114.28 | 144.00 | 130.05 | 129.94 | 82.17 | 144.00 | 106.78 |
| fresh_digits | 149.07 | 148.14 | 169.62 | 192.00 | 148.15 | 147.93 | 99.82 | 192.00 | 151.43 |
| timm | 338.30 | 281.18 | 385.68 | 480.00 | 281.15 | 281.43 | 241.12 | 480.00 | 338.57 |
| usps | 91.35 | 118.86 | 95.21 | 144.00 | 119.58 | 118.75 | 72.96 | 144.00 | 93.42 |
## Anchor count with the primary candidate set fixed
The smallest CNN panel supports at most 12 references beside 24 fixed candidates. The second figure includes only queries on the candidates. More anchors can decrease residual evaluation cost without repaying their own acquisition.

| dataset | h | mean_paid | mean_online |
|---|---|---|---|
| digits | 2 | 69.65 | 57.65 |
| digits | 4 | 80.55 | 56.55 |
| digits | 8 | 104.40 | 56.40 |
| digits | 12 | 128.32 | 56.33 |
| fashion | 2 | 76.85 | 64.85 |
| fashion | 4 | 87.56 | 63.56 |
| fashion | 8 | 110.36 | 62.36 |
| fashion | 12 | 134.12 | 62.12 |
| fresh_digits | 2 | 90.29 | 78.29 |
| fresh_digits | 4 | 100.55 | 76.55 |
| fresh_digits | 8 | 123.82 | 75.82 |
| fresh_digits | 16 | 171.50 | 75.50 |
| timm | 2 | 176.55 | 166.55 |
| timm | 4 | 184.72 | 164.72 |
| timm | 8 | 202.72 | 162.72 |
| timm | 16 | 240.60 | 160.60 |
| usps | 2 | 65.75 | 53.75 |
| usps | 4 | 77.61 | 53.61 |
| usps | 8 | 101.58 | 53.58 |
| usps | 12 | 125.42 | 53.42 |
## Early deployment at a quarter of the full budget
Mean loss in accuracy points relative to the oracle at every distinct cap, averaged over caps. A cap with no evaluated candidate receives zero.

| dataset | area | dp | fixed | full | greedy | hard | online | random_full | random_order |
|---|---|---|---|---|---|---|---|---|---|
| digits | 12.51 | 54.17 | 4.86 | 8.41 | 54.17 | 54.17 | 3.16 | 11.33 | 5.02 |
| fashion | 17.19 | 43.01 | 4.68 | 5.43 | 43.01 | 43.01 | 3.71 | 7.75 | 4.43 |
| fresh_digits | 16.95 | 41.32 | 1.49 | 1.58 | 41.32 | 41.32 | 0.82 | 4.80 | 1.30 |
| timm | 27.96 | 6.86 | 12.12 | 14.32 | 6.86 | 7.01 | 2.26 | 6.29 | 8.23 |
| usps | 13.28 | 59.70 | 3.75 | 6.45 | 59.70 | 59.70 | 2.79 | 13.48 | 3.84 |
## Unequal condition costs
timm weights 20/4/20/3/12 approximate relative group sizes. Each technique is measured on exactly the same source table. Gross paid units and remaining candidate work have distinct meanings.

| method | paid | candidate | full |
|---|---|---|---|
| dp | 1794.40 | 1322.40 | 5664.00 |
| full | 5664.00 | 5664.00 | 5664.00 |
| greedy | 1794.40 | 1322.40 | 5664.00 |
| hard | 1885.55 | 1413.55 | 5664.00 |
| online | 1336.20 | 1336.20 | 5664.00 |
## Known losses and mechanism
An oracle ordering offers a diagnostic floor for the same sweep. Rows that actually improve a prefix are fully evaluated regardless of order. Historical optimization can only affect the first sufficient witness on other rows. The online comparator lies close to this floor on the large public table. This bounds the possible practical benefit of more elaborate ordering in that setting.
On fresh architectures the sign of the primary DP-minus-hardest contrast reverses. Availability of cheap historical data is consequential; the primary analysis charges it. Generalization gaps for each held-out condition are in results/tables/transfer.csv. The evolutionary arm is an exploratory whole-row search and does not have the exact completion guarantee at a small budget.
The graph and zero-cost scores are not components of the exact bound, so dropping them from that rule is not an ablation. NASWOT was numerically reproduced in a distinct comparator check, not evaluated as an exact witness. The calibration comparator separately changes the pruning rule and pays for its references. See results/tables/conformal.csv and the full manuscript for its failure rate.
