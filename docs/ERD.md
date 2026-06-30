# OptiCrop — Entity Relationship Diagram

Logical data model for the Smart Agricultural Production Optimization Engine.

---

## Conceptual ERD

```mermaid
erDiagram
    ENVIRONMENTAL_CONDITION ||--o{ TRAINING_RECORD : "describes"
    CROP ||--o{ TRAINING_RECORD : "labels"
    CROP ||--o{ CROP_PROFILE : "has"
    ENVIRONMENTAL_CONDITION ||--o{ USER_INPUT : "captures"
    USER_INPUT ||--o| CROP_RECOMMENDATION : "generates"
    CROP_RECOMMENDATION ||--|{ RECOMMENDATION_ALTERNATIVE : "includes"
    CROP ||--o{ RECOMMENDATION_ALTERNATIVE : "ranked_as"
    CROP ||--o{ SUITABILITY_ASSESSMENT : "evaluates"
    USER_INPUT ||--o| SUITABILITY_ASSESSMENT : "triggers"
    SUITABILITY_ASSESSMENT ||--|{ PARAMETER_SCORE : "breaks_down"
    ML_MODEL ||--o{ CROP_RECOMMENDATION : "powers"
    ML_MODEL ||--o{ SUITABILITY_ASSESSMENT : "powers"
    CROP ||--o{ POLICY_INSIGHT_CROP : "referenced_in"
    POLICY_INSIGHT ||--|{ POLICY_INSIGHT_CROP : "lists"

    ENVIRONMENTAL_CONDITION {
        int condition_id PK
        float nitrogen_N
        float phosphorus_P
        float potassium_K
        float temperature
        float humidity
        float ph
        float rainfall
    }

    CROP {
        int crop_id PK
        string crop_name UK
        int sample_count
    }

    TRAINING_RECORD {
        int record_id PK
        int condition_id FK
        int crop_id FK
    }

    CROP_PROFILE {
        int profile_id PK
        int crop_id FK
        string parameter_name
        float mean_value
        float std_dev
        float min_value
        float max_value
    }

    USER_INPUT {
        int input_id PK
        string user_role
        datetime created_at
        int condition_id FK
    }

    CROP_RECOMMENDATION {
        int recommendation_id PK
        int input_id FK
        int recommended_crop_id FK
        float confidence_percent
    }

    RECOMMENDATION_ALTERNATIVE {
        int alternative_id PK
        int recommendation_id FK
        int crop_id FK
        int rank_order
        float confidence_percent
    }

    SUITABILITY_ASSESSMENT {
        int assessment_id PK
        int input_id FK
        int target_crop_id FK
        float combined_score
        float environmental_score
        float ml_confidence
        string suitability_level
        string productivity_potential
    }

    PARAMETER_SCORE {
        int score_id PK
        int assessment_id FK
        string parameter_name
        float actual_value
        string optimal_range
        float score
        string status
    }

    ML_MODEL {
        int model_id PK
        string algorithm
        float accuracy
        int n_estimators
        string model_file
        string scaler_file
    }

    POLICY_INSIGHT {
        int insight_id PK
        string category
        string title
        string description
    }

    POLICY_INSIGHT_CROP {
        int link_id PK
        int insight_id FK
        int crop_id FK
    }
```

---

## Simplified Domain View

```mermaid
erDiagram
    SOIL_NUTRIENTS ||--|| CLIMATE_DATA : "combined_in"
    SOIL_NUTRIENTS ||--o{ FIELD_CONDITION : "part_of"
    CLIMATE_DATA ||--o{ FIELD_CONDITION : "part_of"
    FIELD_CONDITION ||--o{ TRAINING_DATA : "recorded_in"
    CROP_TYPE ||--o{ TRAINING_DATA : "associated_with"
    CROP_TYPE ||--|| CROP_PROFILE_STATS : "defines"
    FIELD_CONDITION ||--o{ USER_QUERY : "submitted_as"
    USER_QUERY ||--o| RECOMMENDATION_RESULT : "Scenario_1"
    USER_QUERY ||--o| SUITABILITY_REPORT : "Scenario_2"
    CROP_TYPE ||--o{ SUITABILITY_REPORT : "target_crop"
    TRAINING_DATA ||--o{ RESEARCH_ANALYTICS : "Scenario_3"
    ML_ENGINE ||--o{ RECOMMENDATION_RESULT : "predicts"
    ML_ENGINE ||--o{ SUITABILITY_REPORT : "scores"

    SOIL_NUTRIENTS {
        float N
        float P
        float K
        float ph
    }

    CLIMATE_DATA {
        float temperature
        float humidity
        float rainfall
    }

    FIELD_CONDITION {
        int condition_id PK
    }

    CROP_TYPE {
        int crop_id PK
        string name
    }

    TRAINING_DATA {
        int record_id PK
    }

    USER_QUERY {
        int query_id PK
        string user_type
    }

    RECOMMENDATION_RESULT {
        int result_id PK
        string top_crop
        float confidence
    }

    SUITABILITY_REPORT {
        int report_id PK
        float overall_score
    }

    ML_ENGINE {
        int model_id PK
        string type
        float accuracy
    }

    RESEARCH_ANALYTICS {
        int analytics_id PK
        string chart_type
    }
```

---

## Entity Descriptions

| Entity | Description |
|--------|-------------|
| **ENVIRONMENTAL_CONDITION** | Soil NPK, pH, temperature, humidity, and rainfall values |
| **CROP** | One of 22 supported crop types (rice, maize, cotton, etc.) |
| **TRAINING_RECORD** | A labeled row from the 2,200-sample dataset |
| **CROP_PROFILE** | Statistical ranges (mean, min, max) per crop per parameter |
| **USER_INPUT** | Farmer, researcher, or policymaker field data submission |
| **CROP_RECOMMENDATION** | Scenario 1 output — best crop with confidence |
| **RECOMMENDATION_ALTERNATIVE** | Top-N alternative crops with ranked confidence |
| **SUITABILITY_ASSESSMENT** | Scenario 2 output — compatibility report for a chosen crop |
| **PARAMETER_SCORE** | Per-factor suitability score (optimal / acceptable / suboptimal) |
| **ML_MODEL** | Trained Random Forest classifier + StandardScaler |
| **POLICY_INSIGHT** | Scenario 3 sustainability and resource optimization findings |

---

## Relationship Summary

| Relationship | Cardinality | Meaning |
|--------------|-------------|---------|
| CROP → TRAINING_RECORD | 1 : N | Each crop has many training samples |
| ENVIRONMENTAL_CONDITION → TRAINING_RECORD | 1 : N | Each condition set maps to one labeled record |
| CROP → CROP_PROFILE | 1 : N | Each crop has profiles for 7 parameters |
| USER_INPUT → CROP_RECOMMENDATION | 1 : 0..1 | One input may produce one recommendation |
| CROP_RECOMMENDATION → RECOMMENDATION_ALTERNATIVE | 1 : N | Top 5 ranked crop alternatives |
| USER_INPUT → SUITABILITY_ASSESSMENT | 1 : 0..1 | One input may produce one suitability report |
| SUITABILITY_ASSESSMENT → PARAMETER_SCORE | 1 : N | Seven parameter-level scores per assessment |
| ML_MODEL → CROP_RECOMMENDATION | 1 : N | Model powers all recommendations |

---

## Mapping to OptiCrop Files

| ERD Entity | Implementation |
|------------|----------------|
| TRAINING_RECORD | `data/Crop_recommendation.csv` |
| CROP_PROFILE | `models/crop_profiles.pkl` |
| ML_MODEL | `models/crop_model.pkl`, `scaler.pkl`, `label_encoder.pkl` |
| USER_INPUT | Flask API request body (`/api/recommend`, `/api/suitability`) |
| CROP_RECOMMENDATION | `utils/model_service.recommend_crops()` |
| SUITABILITY_ASSESSMENT | `utils/model_service.assess_crop_suitability()` |
| POLICY_INSIGHT | `utils/analytics.get_sustainability_recommendations()` |
