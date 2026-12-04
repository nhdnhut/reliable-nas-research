# Notation
|Symbol|Meaning|
|---|---|
|A, n|Finite candidate configurations and their count|
|c_i, b|Known parameter count of candidate i and admissible device size cap|
|G, m|Fixed set of evaluation environments and its cardinality|
|q_ij|Accuracy of trained configuration i on the fixed sample and condition j, in [0,1]|
|k, T_k(x)|Number of worst conditions and their mean accuracy|
|F(b)|Best tail accuracy among all candidates meeting b|
|S, U_i(S)|Observed conditions in row i and tight upper bound given them|
|I_i|Highest fully verified tail score among earlier rows in size order|
|H, h, w_j|Disjoint reference rows, reference count and positive cost of condition j|
|N_I(S)|Number of references for which the upper bound after subset S exceeds I|
|D_I(S)|Minimum remaining total reference evaluation cost from S|
|B|Evaluation budget in cell-cost units, distinct from device cap b|
