# RoleMatch — AI Resume Screening & Job Recommendation System

An end-to-end Machine Learning and Natural Language Processing (NLP) platform that screens candidate resumes, matches talent against tech job postings using a trained hybrid TF-IDF model, quantifies skill gaps, and visualizes market trends.

Built with a **React + Tailwind CSS** web interface and a lightweight **Python HTTP API** serving a pre-trained `scikit-learn` recommendation engine.

---

## Features

- **Multi-Modal Resume Screening**: Upload `.pdf` or `.txt` resumes, paste career summary text, load benchmark candidate profiles, or select from 100+ canonical technical skills.
- **Trained Hybrid Recommendation Model**: Combines **TF-IDF (1,2-gram) cosine similarity**, **explicit required/preferred skill overlap**, and **experience-band alignment** with live-tunable weights.
- **Explainable Match Cards**: Shows match percentage, match tier (`Top Match`, `Strong Match`, `Moderate Match`, `Skill Gap`), matched vs. missing skills, score diagnostics, and 1-click `.txt` report export.
- **Skill Gap & Competency Radar**: Visualizes 5-axis technical coverage (`AI & Data Science`, `Web & Full-Stack`, `Cloud & DevOps`, `Databases & Big Data`, `Security & Testing`) and generates a prioritized learning roadmap.
- **Shortlist & Side-by-Side Comparison**: Bookmark roles and compare up to 3 positions across salary, location, arrangement, seniority, and required skills.
- **Market Analytics & Job Explorer**: Interactive skill demand rankings, salary ranges by domain and seniority, workplace distribution, and a searchable job table.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | React 19, Vite, Tailwind CSS v4, Lucide Icons |
| **Backend / API** | Python `ThreadingHTTPServer` (`api/server.py`) |
| **ML & NLP** | `scikit-learn` (`TfidfVectorizer`, `cosine_similarity`), `pandas`, `numpy` |
| **Testing** | `pytest` (13 automated unit tests) |

---

## Project Structure

```text
Aimlproject/
├── api/
│   └── server.py                  # Python HTTP API & static server (port 8000)
├── data/
│   ├── raw/
│   │   ├── raw_jobs.csv           # 160 raw job postings (15 columns)
│   │   └── candidate_profiles.json# 4 benchmark candidate profiles
│   └── processed/
│       ├── clean_jobs.csv         # 159 cleaned job postings (24 columns)
│       └── skills_taxonomy.json   # 100 canonical skills, 7 categories, 167 aliases
├── models/
│   ├── job_recommender_model.pkl  # Trained TF-IDF vectorizer, matrix & default weights
│   └── model_metadata.json        # Model metadata (vocab size, matrix shape, timestamp)
├── src/
│   ├── dataset_generator.py       # Synthetic tech job dataset generator
│   ├── data_processing.py         # Cleaning, skill normalization & feature engineering
│   ├── parser.py                  # Resume & text skill/experience extractor
│   ├── recommender.py             # Hybrid recommender & skill-gap analyzer
│   ├── train_model.py             # Model training & serialization script
│   └── analytics.py               # Market insights, radar & learning roadmap
├── frontend/                      # React + Vite + Tailwind CSS application
│   ├── src/
│   │   ├── App.jsx                # Main workspace & tab views
│   │   ├── components/
│   │   │   ├── LandingPage.jsx    # Animated landing page & navigation hub
│   │   │   └── RadarChart.jsx     # Custom SVG 5-axis competency radar
│   │   └── index.css              # Tailwind setup & keyframe animations
│   └── dist/                      # Production frontend build
├── tests/
│   └── test_recommender.py        # Automated unit test suite
├── app.py                         # Optional Streamlit dashboard UI
├── requirements.txt               # Python dependencies
└── WhatIsThisProject.md           # Detailed system & user-flow walkthrough
```

---

## Dataset Summary

- **Job Postings**: **159** cleaned listings (from 160 raw) across **31 companies**, **12 locations**, and **7 domains** (Product & Design, Cybersecurity, Software Engineering, Quality Assurance, AI & Machine Learning, Cloud & DevOps, Data Engineering).
- **Skills Taxonomy**: **100** canonical skills with **167** synonym/alias mappings (e.g., `K8s` -> `Kubernetes`, `Py` -> `Python`, `ReactJS` -> `React`).
- **Sample Profiles**: **4** pre-configured candidate profiles in `data/raw/candidate_profiles.json` plus live parsing for any uploaded `.pdf` or `.txt` resume.

---

## Hybrid Scoring Formula

$$\text{Total Score} = w_{\text{skill}} \cdot S_{\text{skill}} + w_{\text{nlp}} \cdot S_{\text{nlp}} + w_{\text{exp}} \cdot S_{\text{exp}}$$

- **Skill Overlap ($S_{\text{skill}}$)**: $0.85 \times \frac{|\text{Matched Required}|}{|\text{Required}|} + 0.15 \times \frac{|\text{Matched Preferred}|}{|\text{Preferred}|}$
- **Semantic NLP ($S_{\text{nlp}}$)**: Cosine similarity between the candidate TF-IDF query vector and the pre-trained `159 x 2,599` job TF-IDF matrix.
- **Experience Fit ($S_{\text{exp}}$)**: Graded compatibility curve comparing candidate years of experience against each role's minimum requirement.
- **Default Weights**: `45%` Skills · `40%` Semantic NLP · `15%` Experience (adjustable in the UI).

---

## Quickstart

### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 2. Build the React Frontend (if not already built)
```bash
cd frontend
npm install
npm run build
cd ..
```

### 3. Run the Application
```bash
python3 api/server.py
```
Open **`http://127.0.0.1:8000`** in your browser.

---

## Useful Commands

| Task | Command |
| :--- | :--- |
| **Retrain & Save Model** | `python3 -m src.train_model` |
| **Regenerate & Clean Dataset** | `python3 src/dataset_generator.py && python3 src/data_processing.py` |
| **Run Unit Tests** | `pytest` |
| **Frontend Dev Server (Hot Reload)** | `cd frontend && npm run dev` |
| **Optional Streamlit UI** | `streamlit run app.py` |

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Server status and loaded model metadata |
| `GET` | `/api/bootstrap` | Dataset summary, canonical skills, sample profiles, and filter options |
| `POST` | `/api/parse-resume` | Extracts skills and experience from uploaded PDF/TXT or raw text |
| `POST` | `/api/recommend` | Returns ranked job matches with explainable score breakdowns |
| `POST` | `/api/skill-gap` | Returns 5-axis radar metrics, covered skills, and learning roadmap |
| `GET` | `/api/analytics` | Returns top skills, salary distributions, and arrangement breakdowns |
| `GET` | `/api/jobs` | Returns all cleaned job postings for the Job Explorer |
