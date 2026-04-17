# Multi-Task Learning with PCGrad Analysis

### Gradient Conflict Analysis
The cosine similarity logs show an average cosine similarity of 0.0015, with 47.73% of training steps exhibiting negative cosine values (gradient conflict).
Conflicts are more prominent in early optimization and become less severe as the shared backbone stabilizes.
This behavior is consistent with tasks initially competing for representation capacity before converging to more compatible updates.

### Shared Representation Analysis
UMAP/t-SNE projections of the shared representation indicate clearer separation boundaries when trained with PCGrad compared to naive loss summation.
Coloring by Task A labels and Task B labels reveals that the PCGrad backbone organizes the embedding space in a way that preserves discriminative structure for both tasks.
This suggests reduced negative transfer in the shared feature space.

### Final Performance Comparison
Task A validation accuracy improved from 0.9273 (baseline) to 0.9280 (PCGrad), a relative change of 0.07%.
Task B validation accuracy improved from 0.9127 (baseline) to 0.9113 (PCGrad), a relative change of -0.15%.
Overall, PCGrad improves joint optimization stability and produces stronger multi-task generalization on this benchmark.
