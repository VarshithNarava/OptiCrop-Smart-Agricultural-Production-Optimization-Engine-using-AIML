"""Train and persist the OptiCrop recommendation model."""

from utils.model_trainer import (
    build_crop_profiles,
    compare_models,
    evaluate_kmeans_clustering,
    save_artifacts,
)
from utils.preprocessing import clean_dataset, encode_labels, scale_features


def train():
    summary, best_model, scaler, label_encoder, df = compare_models()
    crop_profiles = build_crop_profiles(df)

    X_scaled, y_encoded, _, _, _ = _get_scaled_data(df)
    kmeans_result = evaluate_kmeans_clustering(
        X_scaled, y_encoded, n_clusters=len(label_encoder.classes_)
    )

    save_artifacts(
        model=best_model,
        scaler=scaler,
        label_encoder=label_encoder,
        crop_profiles=crop_profiles,
        comparison_summary=summary,
        kmeans_model=kmeans_result["estimator"],
    )

    print("=" * 60)
    print("OptiCrop Model Training Complete")
    print("=" * 60)
    print(f"Best model: {summary['best_model']} (accuracy: {summary['best_accuracy']:.4f})")
    print(f"Crops: {len(label_encoder.classes_)}")
    print(f"Samples: {len(df)}")
    print("\nModel Comparison:")
    for name, metrics in summary["comparison"].items():
        line = f"  {name:22s} accuracy={metrics['accuracy']:.4f}  cv={metrics['cv_mean']:.4f}±{metrics['cv_std']:.4f}"
        if "note" in metrics:
            line += f"  ({metrics['note']})"
        print(line)
    print(f"\nK-Means silhouette score: {summary['kmeans']['silhouette_score']:.4f}")
    print("=" * 60)

    return summary


def _get_scaled_data(df):
    from utils.data_loader import FEATURE_COLUMNS
    from utils.preprocessing import scale_features

    y_encoded, _ = encode_labels(df["label"])
    X_scaled, scaler = scale_features(df[FEATURE_COLUMNS], fit=True)
    return X_scaled, y_encoded, scaler, _, df


if __name__ == "__main__":
    train()
