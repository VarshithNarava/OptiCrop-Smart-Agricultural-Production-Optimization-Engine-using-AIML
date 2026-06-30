"""OptiCrop: Smart Agricultural Production Optimization Engine."""

import os
from pathlib import Path

from flask import Flask, jsonify, render_template, request

from utils.analytics import (
    generate_research_charts,
    get_correlation_analysis,
    get_crop_environment_profiles,
    get_dataset_summary,
    get_npk_yield_insights,
    get_sustainability_recommendations,
)
from utils.model_service import assess_crop_suitability, get_available_crops, get_crop_profiles, recommend_crops
from utils.preprocessing import validate_input
from utils.seasonal_crops import (
    extract_crops_by_season,
    extract_seasonal_profiles_from_data,
    extract_seasonal_recommendations,
    get_kmeans_seasonal_clusters,
)

BASE_DIR = Path(__file__).resolve().parent


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "opticrop-dev-key")

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/dashboard")
    def dashboard():
        summary = get_dataset_summary()
        return render_template("dashboard.html", stats=summary)

    @app.route("/crops")
    def crops_page():
        profiles = get_crop_profiles()
        sorted_profiles = dict(sorted(profiles.items()))
        return render_template("crops.html", profiles=sorted_profiles)

    @app.route("/about")
    def about_page():
        return render_template("about.html", crops=get_available_crops())

    @app.route("/how-it-works")
    def how_it_works():
        return render_template("how_it_works.html")

    @app.route("/recommend")
    def recommend_page():
        return render_template("recommend.html")

    @app.route("/seasonal")
    def seasonal_page():
        season_data = extract_crops_by_season()
        profiles = extract_seasonal_profiles_from_data()
        return render_template(
            "seasonal.html",
            seasons=season_data["seasons"],
            profiles=profiles,
        )

    @app.route("/suitability")
    def suitability_page():
        crops = get_available_crops()
        selected_crop = request.args.get("crop", "").strip().lower()
        if selected_crop and selected_crop not in crops:
            selected_crop = ""
        return render_template("suitability.html", crops=crops, selected_crop=selected_crop)

    @app.route("/research")
    def research_page():
        summary = get_dataset_summary()
        charts = generate_research_charts()
        insights = get_npk_yield_insights()
        recommendations = get_sustainability_recommendations()
        profiles = get_crop_environment_profiles()
        correlation = get_correlation_analysis()
        return render_template(
            "research.html",
            summary=summary,
            charts=charts,
            insights=insights,
            recommendations=recommendations,
            profiles=profiles,
            correlation=correlation,
        )

    @app.route("/api/recommend", methods=["POST"])
    def api_recommend():
        try:
            data = _parse_input(request.get_json())
            result = recommend_crops(data)
            return jsonify({"success": True, **result})
        except (TypeError, ValueError, KeyError) as exc:
            return jsonify({"success": False, "error": str(exc)}), 400

    @app.route("/api/suitability", methods=["POST"])
    def api_suitability():
        try:
            payload = request.get_json()
            crop = payload.get("crop", "").strip()
            if not crop:
                return jsonify({"success": False, "error": "Crop is required."}), 400
            data = _parse_input(payload)
            result = assess_crop_suitability(data, crop)
            if "error" in result:
                return jsonify({"success": False, **result}), 400
            return jsonify({"success": True, **result})
        except (TypeError, ValueError, KeyError) as exc:
            return jsonify({"success": False, "error": str(exc)}), 400

    @app.route("/api/crops")
    def api_crops():
        return jsonify({"crops": get_available_crops()})

    @app.route("/api/seasonal")
    def api_seasonal():
        season = request.args.get("season")
        try:
            result = extract_crops_by_season(season)
            return jsonify({"success": True, **result})
        except ValueError as exc:
            return jsonify({"success": False, "error": str(exc)}), 400

    @app.route("/api/seasonal/recommend", methods=["POST"])
    def api_seasonal_recommend():
        try:
            data = validate_input(request.get_json() or {})
            result = extract_seasonal_recommendations(data)
            return jsonify({"success": True, **result})
        except (TypeError, ValueError, KeyError) as exc:
            return jsonify({"success": False, "error": str(exc)}), 400

    @app.route("/api/seasonal/clusters")
    def api_seasonal_clusters():
        clusters = get_kmeans_seasonal_clusters()
        if clusters is None:
            return jsonify({"success": False, "error": "K-Means model not trained yet."}), 404
        return jsonify({"success": True, **clusters})

    @app.route("/api/research/summary")
    def api_research_summary():
        return jsonify({
            "summary": get_dataset_summary(),
            "insights": get_npk_yield_insights(),
            "recommendations": get_sustainability_recommendations(),
            "correlation": get_correlation_analysis(),
        })

    return app


def _parse_input(payload: dict) -> dict:
    if not payload:
        raise ValueError("Request body is required.")
    return validate_input(payload)


app = create_app()

if __name__ == "__main__":
    models_exist = (BASE_DIR / "models" / "crop_model.pkl").exists()
    if not models_exist:
        print("Training model (first run)...")
        from train_model import train
        train()
    app.run(debug=True, host="0.0.0.0", port=5000)
