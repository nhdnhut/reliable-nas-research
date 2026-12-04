# Known limitations
1. Prospective training costs do not disappear when fewer validation environments are evaluated. Training cost is excluded from post-training accounting.
2. New corruptions can reverse every architecture-level decision. Robustness holds only over a named suite.
3. Statistical intervals describe random panels sampled from fixed tables. Repeated seeds are not independent corpora, and the fresh MLP uses the same underlying digits corpus as the CNN.
4. Online hardest-first estimates group difficulty from selected completed rows. Exactness is unaffected, while its efficiency can change on other suites.
5. Hardware cost factors, rounding and different class counts matter for timm. Whole-catalogue timings were not measured on ImageNet images.
6. Distinct backbone IDs cannot isolate architecture from pretraining; parameter counts in timm have limited precision.
7. Clean reproduction of the online study was performed with the already installed pinned packages. A fresh network install on other platforms was not verified.
8. Checkpoints resume at the fit or panel/seed boundary. After changing source code or configurations, rebuild with --rebuild or use a clean work directory. Do not run concurrent writers into the same checkpoint directory.
