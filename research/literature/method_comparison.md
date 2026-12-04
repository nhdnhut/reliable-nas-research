# Method comparison
|Mechanism|Query or search variable|What computation buys|Leading cost or dependency|Decision in this study|
|---|---|---|---|---|
|Random / aging evolution|Candidate graph|One full row; evolution also uses a neighborhood|m cells per graph plus parent/mutation|Run both on controlled spaces|
|Hyperband / MOTE / MF-NAS|Training resource or graph|A sometimes informative low-fidelity rank|Multiple training budgets or proxy features|Training-time objective outside the exact audit|
|NASWOT / SynFlow / EZNAS / CRoZe|Untrained network|Signal about trained architecture performance|Requires network weights/operations, sometimes gradients|No comparable untrained state for a timm checkpoint panel; no replicated numbers claimed|
|Pareto active learning / LaMOO|Unmeasured designs|Preference over acquisition regions|A probabilistic surrogate or partition model|Compared conceptually; continuous model assumptions not imposed|
|Classical skyline / minimax pruning|Candidate coordinate|Exact dominance or minimax witness|Worst case all cells|Fixed/random test orders directly reproduce the cutoff principle|
|Reference filtering|Group order at given threshold|Fewer paid surviving groups|DP exponential in group count; greedy linear scans|Run exact DP, greedy, static and online baselines|
|Conformal predictive bound|New architecture|Marginal predictive coverage|Disjoint fit/calibration examples|Exploratory empirical comparison with exact archival decision|
|Anytime optimistic gain|Candidate and condition|May improve earlier parts of the cap curve|All-pairs cap evaluation each step|Run and score strict-budget loss|
