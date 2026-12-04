# Risk register
|Risk|Impact|Control and remaining exposure|
|---|---|---|
|Repeated training or inference images across splits|Biased uncertainty|Image IDs remain within partitions per split; splits may overlap across repeats. Aggregate by assignment.|
|Unseen validation rows influence order|Incorrect cost claims|Only paid references and already observed candidate cells are passed to scheduling. Offline scoring runs separately.|
|Weak baseline exaggerates method|False superiority|Online, hardest-first, greedy, exact hindsight order, uniform, evolutionary and exhaustive comparators.|
|History hidden in reported costs|Inflated efficiency|Cold totals and incremental queries stored separately.|
|Selective claims after observing outcomes|False confidence|Primary endpoints frozen before runs, additional diagnostics marked exploratory, unfavorable effects retained.|
|Benchmark inaccessible or resale restricted|Replication or release risk|Ship numerical measurements and hashes; source images, commercial weights and third-party papers excluded.|
|Tiny effect mistaken for deployment importance|Misleading recommendation|Report raw paired query changes, SD, intervals, ties, CPU timings and transfer regret.|
|Gap duplicates prior work|Weak novelty|Explicit comparisons with minimax/skyline/cover, robust proxy papers and active evaluation.|
