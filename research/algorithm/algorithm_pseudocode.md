# Size-ordered search
1. Sort candidate IDs by increasing parameter count, breaking ties by stable ID. Set incumbent to minus infinity.
2. At each new row, obtain an order. Online takes ascending observed mean among fully scored candidate rows, with the listed order as its initial fallback. Historical hardest-first uses h full reference rows. The DP plan minimizes the survivor-cost recurrence in the proofs, breaking ties by historical mean then column ID.
3. Query the next unobserved condition and update the optimistic tail score by assigning maximum accuracy to every missing condition. If a complete row improves the incumbent, retain it. A partial upper bound at most the incumbent terminates the row.
4. On every completed size group emit its current incumbent. Stop at the last candidate, or return a partial archive at the strict budget. A query which would exceed the budget cannot count toward that snapshot.
5. A missing or invalid input score prevents a complete-case comparison. Loaders reject out-of-range, infinite and NaN scores. The oracle rejects duplicate queries. Stage output is written after whole seed-panel checkpoints; a partially written temporary checkpoint is never resumed.

Implementation: src/reliable_nas/search.py. Data assembly: panel.py. Replay and offline scoring: evaluate.py. The experimental runner serializes paired draw IDs via deterministic seeds and observation traces for the first main draw.
