# Decision log
|Stage|Decision and alternatives|Reason and consequence|
|---|---|---|
|Literature|Refine the initial uncertainty-guided evolutionary NAS proposal to partial evaluation of trained models.|Robust proxy prediction, multi-objective search, active Pareto learning and proxy-guided multi-fidelity NAS already have close precedents. The narrower objective has a checkable ground truth.|
|Benchmark access|Use measured CNN tables, a separate timm panel and a new MLP replication.|The official large architecture-robustness archives could not be obtained. timm supplies diverse checkpoints; it cannot identify pure architecture effects.|
|Before main replay|Freeze objective, unit costs, cold-history accounting, DP minus hardest-first, seed block, statistics and held-out assessment in protocol.md.|Decision value must be compared with a strong cheap order, not just exhaustive work. Protocol file was written locally before outcomes; there is no external preregistration timestamp.|
|Before fresh runs|Use two training seeds per architecture and three split seeds. Fix all transformations and hyperparameters.|Enables within-split comparison and independent-image assessment in an inexpensive CPU study.|
|Data QA|Enforce complete preprocessing metadata when assembling timm.|Detected 1,555 valid matches rather than 1,556. Corrected intake assertion before the experiments; no outcome was used to exclude a row.|
|After primary results|Add an exploratory one-sided conformal screen, whole-table audit, aging search, nested-anchor check and live inference timing.|Tests the initial calibration idea directly and distinguishes table arithmetic from measured inference savings. Results are reported separately.|
|Audit|Add history count to saved first-seed traces, rerun main without modifying the policy and verify it independently.|Multiple history-count variants are otherwise ambiguous. New traces identify each block directly.|
|Delivery|Prepare a self-contained local repository and scientific PDF. Preserve rights on original project material pending PI licensing.|Public reuse of historical material requires its rights holders' decision. No dataset or paid compute was purchased.|

The GitHub create-repository submission was rejected by automatic approval review because explicit authorization to create persistent state in the account was required. No repository was created and no project file was transmitted to GitHub. The requested local-delivery path was used.
