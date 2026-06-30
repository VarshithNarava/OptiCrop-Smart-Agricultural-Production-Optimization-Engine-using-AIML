# Building HTML Pages

---

## Overview

The OptiCrop web application uses Flask with Jinja2 templates and static assets for a responsive farmer-facing UI.

## HTML Pages Built

| # | Template | Route | Description |
|---|----------|-------|-------------|
| 1 | `templates/base.html` | — | Master layout (navbar, footer, CSS/JS) |
| 2 | `templates/index.html` | `/` | Landing page with project overview |
| 3 | `templates/dashboard.html` | `/dashboard` | Stats hub with dataset summary |
| 4 | `templates/recommend.html` | `/recommend` | Scenario 1 — Crop recommendation form |
| 5 | `templates/suitability.html` | `/suitability` | Scenario 2 — Suitability assessment |
| 6 | `templates/crops.html` | `/crops` | Browse all 22 crops with ideal ranges |
| 7 | `templates/seasonal.html` | `/seasonal` | Seasonal crop extraction (Kharif/Rabi/Zaid) |
| 8 | `templates/research.html` | `/research` | Scenario 3 — Research & policy hub |
| 9 | `templates/about.html` | `/about` | Project vision and tech stack |
| 10 | `templates/how_it_works.html` | `/how-it-works` | ML pipeline explanation |

## Partial Templates

| File | Purpose |
|------|---------|
| `templates/partials/page_header.html` | Reusable page title banner |
| `templates/partials/soil_form.html` | Shared NPK/climate input form |

## Static Assets

```
static/
├── css/
│   └── style.css          # Custom styles, responsive layout
└── js/
    ├── main.js            # Common UI logic
    ├── recommend.js       # Crop recommendation AJAX
    ├── suitability.js     # Suitability check AJAX
    ├── crops.js           # Crop catalog interactions
    └── seasonal.js        # Seasonal crop filtering
```

## Key UI Features

- Responsive Bootstrap-style layout
- Interactive forms for all 7 input parameters
- AJAX calls to Flask API endpoints
- Dynamic result cards with confidence scores
- Research charts rendered from backend analytics

## File Locations

All HTML templates: `templates/`  
All CSS/JS: `static/`
