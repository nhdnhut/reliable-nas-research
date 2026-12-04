# Independent code-path review
This is a self-audit with separate code paths, not peer review by an outside researcher.
|Severity / state|Question|Check and disposition|
|---|---|---|
|Resolved|Could an optimistic cutoff change the answer?|Enumerated all binary toy panels, ties, and all permitted tail counts up to the tested dimensions. Full and pruned frontiers match; separate direct scorer replays 390 example trace blocks and checks individual queried values against input cells.|
|Resolved|Does the order DP actually optimize its stated objective?|Compared its cost with all permutations for m=2..5, different tail sizes, weighted costs and random reference rows. The reference optimum is narrower than a globally optimal policy.|
|Resolved|Could an aggregate score conceal a join or seed leak?|Five public timm blobs are hash-verified. Full preprocessing joins exclude the one unmatched pipeline. Sampling disallows repeat backbone identifiers across history/candidates in a draw. The search interface reveals only requested cells.|
|Resolved|Did one membership change during the anchor ablation?|The exploratory h sweep changes candidate identities as h varies. A separate nested-history supplement holds the original candidate IDs fixed and varies only reference membership.|
|Resolved|Can independent code recover the headline?|An independent loop with direct incumbent checks recomputed the full timm online evaluation count. Example traces now include reference count to disambiguate variants.|
|Resolved|Are correlation and calibration being confused with exact recovery?|The diagnostic reports two separate empirical events plus decision loss. Multiplicity applies only to the original four conditional sign tests.|
|Major / open|Does the method work on deeper, controlled cell spaces or accelerate training from scratch?|No run on the inaccessible official NAS-Bench-201 robustness tables. Model-zoo checkpoints mix training recipes. This release is an audit of validation inference.|
|Major / open|Do finite-panel guarantees imply new-shift robustness?|Held-out image and transformation tests show measurable losses. No population guarantee or simultaneous conformal guarantee is asserted.|
|Minor / open|How broadly do throughput and costs transfer?|One live CPU timing setup, nine repeated timings of the same 32-candidate draw. Weighted timm costs are a scenario, not measured latency.|
|Minor / open|Can a paper claim full algorithmic novelty?|Classic minimax cutoffs, skyline evaluation and pipelined test ordering are close prior work. Global priority remains unestablished.|
|Critical|Known correctness blockers in the reported fixed-table results|None identified by the independent code paths. The audit cannot certify absence of software errors.|

Checks: python -m unittest discover -s tests -v; python scripts/audit.py; python scripts/reproduce_naswot.py. The release validation also reran from a clean unpacked copy and compared deterministic primary columns. Exact commands appear in README and Makefile.
