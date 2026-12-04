# Decisions
* A predictor is allowed to change the order of measurements. It cannot discard a row in the exact policy unless a measured upper bound permits this. This design makes the central claim falsifiable by exhaustive comparison.
* Optimize an order over the joint profiles on h example rows. At a fixed incumbent the next test need not be the one with the lowest mean: it matters which surviving rows it can rule out. Dynamic programming is a benchmark for empirical order optimization in a small suite. A greedy comparator uses immediate rejection per cost.
* Uniform reference cost and deployment cap are distinct. Report cold and incremental work. A presumed stock of free calibration models would favor the hypothesis.
* Record budget trajectories and separate model fitting from inference. Finishing with an exact envelope does not imply the best decision at 10% budget.
* For extra diagnostics, record the decision time in DECISION_LOG.md. The exploratory statistical model and real-time inference trial were added after primary results.
