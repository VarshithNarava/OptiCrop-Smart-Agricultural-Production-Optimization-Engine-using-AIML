"""K-Means Clustering — Epic 4: Model Building
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from utils.model_trainer import evaluate_kmeans_clustering
from utils.preprocessing import clean_dataset, encode_labels, scale_features
from utils.data_loader import FEATURE_COLUMNS

print("=" * 60)
print("K-Means Clustering")
print("=" * 60)

df = clean_dataset()
y_encoded, label_encoder = encode_labels(df["label"])
X_scaled, _ = scale_features(df[FEATURE_COLUMNS], fit=True)

n_clusters = len(label_encoder.classes_)
result = evaluate_kmeans_clustering(X_scaled, y_encoded, n_clusters=n_clusters)

print(f"\nNumber of clusters: {n_clusters}")
print(f"Silhouette score:   {result['silhouette_score']:.4f}")
print(f"Cluster purity:     {result['cluster_purity_proxy']:.4f}")

print("\nK-Means provides unsupervised grouping of environmental profiles.")
print("Used alongside supervised models for seasonal and research analytics.")
