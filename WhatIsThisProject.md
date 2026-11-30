# What Is This Project? — RoleMatch

**RoleMatch** is an end-to-end **AI Resume Screening & Job Recommendation System**. It takes a candidate's resume (PDF/TXT), pasted bio, or selected technical skills, compares them against a cleaned dataset of tech job postings using a trained **TF-IDF + Hybrid Scoring Model**, and provides ranked job matches, explainable skill-gap analysis, a learning roadmap, side-by-side role comparison, and market analytics.

---

## 1. Project Architecture & Folder Structure

```text
Aimlproject/
├── api/
│   └── server.py                  # Python HTTP API + static server for the React app (port 8000)
├── data/
│   ├── raw/
│   │   ├── raw_jobs.csv           # 160 generated job postings (15 columns)
│   │   └── candidate_profiles.json# 4 benchmark sample candidate profiles
│   └── processed/
│       ├── clean_jobs.csv         # 159 cleaned, validated job postings (24 columns)
│       └── skills_taxonomy.json   # 100 canonical skills, 7 categories, 167 alias mappings
├── models/
│   ├── job_recommender_model.pkl  # Trained TF-IDF vectorizer, job matrix, and default weights
│   └── model_metadata.json        # Training metadata (vocab size 2,599, shape [159, 2599], timestamp)
├── src/
│   ├── dataset_generator.py       # Generates synthetic tech job postings
│   ├── data_processing.py         # Cleans data, normalizes skills, builds NLP features
│   ├── parser.py                  # Extracts skills & years of experience from PDF/TXT/text
│   ├── recommender.py             # Hybrid ML recommender & skill-gap analyzer
│   ├── train_model.py             # Trains and saves the model artifact into models/
│   └── analytics.py               # Market insights, competency radar, learning roadmap
├── frontend/                      # React + Vite + Tailwind CSS web application
│   ├── src/
│   │   ├── App.jsx                # Main application shell & all 4 workspace views
│   │   ├── components/
│   │   │   ├── LandingPage.jsx    # Animated entry landing page & navigation hub
│   │   │   └── RadarChart.jsx     # Custom SVG 5-axis competency radar chart
│   │   └── index.css              # Tailwind CSS + keyframe animations
│   └── dist/                      # Production build served by api/server.py
├── tests/
│   └── test_recommender.py        # 13 automated pytest unit tests
├── app.py                         # Alternative Streamlit dashboard UI
├── requirements.txt               # Python dependencies
└── WhatIsThisProject.md           # This documentation file
```

---

## 2. Dataset & Skills Taxonomy

- **Job Descriptions**:
  - `data/raw/raw_jobs.csv`: **160** raw job postings across 15 columns.
  - `data/processed/clean_jobs.csv`: **159** cleaned and validated postings across 24 columns, spanning **31 companies** and **12 locations**.
  - **7 Domains**: Product & Design (27), Cybersecurity (27), Software Engineering (26), Quality Assurance (25), AI & Machine Learning (20), Cloud & DevOps (18), Data Engineering (16).
  - **Work Arrangements**: Hybrid (60), Remote (53), Full-time (46).
  - **Seniority Levels**: Mid-level (72), Senior-level (43), Entry-level (32), Lead / Principal (12).
- **Resumes / Candidate Profiles**:
  - `data/raw/candidate_profiles.json` includes **4** pre-built sample candidates (`Aarav Sharma`, `Priya Patel`, `Rohan Verma`, `Ananya Iyer`).
  - Users can also screen **any** uploaded `.pdf` or `.txt` resume, pasted summary text, or manually selected skills.
- **Skills Taxonomy** (`data/processed/skills_taxonomy.json`):
  - **100** canonical skills, **7** categories, and **167** synonym/alias mappings (e.g., `K8s` → `Kubernetes`, `Py` → `Python`, `ReactJS` → `React`).

---

## 3. How the Machine Learning Model Works

### A. Training & Persistence (`src/train_model.py` → `models/`)
1. `src/train_model.py` initializes `JobRecommender`, which loads `data/processed/clean_jobs.csv`.
2. It fits a `TfidfVectorizer(ngram_range=(1, 2), stop_words="english", max_features=5000)` on each job's enriched `nlp_features` text, producing a **159 × 2,599** TF-IDF matrix.
3. `save_model()` serializes the fitted vectorizer, matrix, and default weights to `models/job_recommender_model.pkl` and writes human-readable stats to `models/model_metadata.json`.
4. Whenever the app starts, `JobRecommender` automatically loads `models/job_recommender_model.pkl` instead of retraining from scratch.

### B. Hybrid Scoring Formula (`src/recommender.py`)
For each job posting (after applying optional filters for work arrangement, location, domain, and minimum salary), the engine computes three scores:

1. **Skill Overlap Score ($S_{\text{skill}}$)**:
   $$S_{\text{skill}} = 0.85 \times \frac{|\text{Matched Required}|}{|\text{Required}|} + 0.15 \times \frac{|\text{Matched Preferred}|}{|\text{Preferred}|}$$
2. **Semantic NLP Score ($S_{\text{nlp}}$)**:
   - Builds a query string from the candidate's target role, normalized skills, and resume text, transforms it with the trained TF-IDF vectorizer, and computes **cosine similarity** against all 159 job vectors.
3. **Experience Alignment Score ($S_{\text{exp}}$)**:
   - Scores `1.0` when candidate experience is within `[min_exp, min_exp + 3]`, gently dampens for overqualification (floor `0.75`), and scales down when experience is below `min_exp`.

The final match percentage combines all three using tunable weights (default: **45% Skills**, **40% NLP**, **15% Experience**):
$$\text{Total Score} = w_{\text{skill}} \cdot S_{\text{skill}} + w_{\text{nlp}} \cdot S_{\text{nlp}} + w_{\text{exp}} \cdot S_{\text{exp}}$$

Each result is assigned a match tier (`Top Match` ≥ 85%, `Strong Match` ≥ 70%, `Moderate Match` ≥ 50%, or `Skill Gap` < 50%) and a human-readable explanation listing matched skills and missing skills.

---

## 4. End-to-End User Journey (Start to Finish)

### Step 1: Landing Page (`Home`)
- The user opens `http://127.0.0.1:8000` and lands on the **RoleMatch Landing Page** (`LandingPage.jsx`).
- From here, they can:
  - Click **Start Matching** to open the role matcher.
  - Click **Explore Skill Gap** to open the competency radar and learning roadmap.
  - Use the **4 workspace cards** (`Smart Role Matcher`, `Skill Gap & Radar`, `Shortlist & Compare`, `Market & Explorer`) to jump to any module.
  - Click **Trained Model** in the header (or **View Model Specs**) to inspect `models/job_recommender_model.pkl` metadata.

### Step 2: Candidate Input & Screening (`Match`)
- On the **Match** tab, the user can provide their profile in three ways:
  1. **Select a Sample Profile** from the dropdown (`Aarav Sharma`, `Priya Patel`, `Rohan Verma`, `Ananya Iyer`).
  2. **Upload a Resume (`.pdf` or `.txt`)**: Sent to `POST /api/parse-resume`, where `ResumeParser` extracts text, normalizes skills against the 167 aliases, and detects years of experience.
  3. **Pick Skills Manually or Paste Bio Text**: Search and add from the 100 canonical skills (or quick-add chips), adjust the experience slider (`0–20 yrs`), and enter a target role.
- The user can optionally narrow results by **Work Arrangement**, **Location**, **Domain**, **Minimum Salary**, and **Scoring Weights**, then click **Find Matching Roles** (`POST /api/recommend`).

### Step 3: Reviewing Matches & Exporting (`Match` Results)
- Ranked job cards appear with:
  - Match percentage badge (`Top Match`, `Strong Match`, etc.)
  - Alignment summary & score breakdown (`Skills % · NLP % · Exp %`)
  - **Matched Skills** (green pills) and **Missing Required Skills** (rose pills)
  - Expandable **Details** showing the full job description
- The user can **Save** roles to their shortlist, add up to **3** roles to **Compare**, or click **Export Report** to download a `.txt` summary (`rolematch_report.txt`).

### Step 4: Skill Gap & Learning Roadmap (`Skill Gap`)
- Switching to **Skill Gap** sends the user's current skills and chosen target role to `POST /api/skill-gap`.
- Displays:
  - A **5-axis SVG Competency Radar** (`AI & Data Science`, `Web & Full-Stack`, `Cloud & DevOps`, `Databases & Big Data`, `Security & Testing`).
  - **Market Coverage %** and **Covered Skills** bars showing how often each possessed skill appears in postings for that role.
  - A **Prioritized Learning Roadmap** with estimated study time, difficulty level, and recommended courses/certifications for missing skills.

### Step 5: Shortlist & Side-by-Side Comparison (`Shortlist`)
- Displays up to **3** selected roles side-by-side across salary, location, arrangement, seniority, domain, and required skills, alongside all **Saved Roles**.

### Step 6: Market Analytics & Job Explorer (`Market`)
- Fetches `GET /api/analytics` and `GET /api/jobs` to display:
  - Dataset KPIs (active postings, companies, average salary band, remote share).
  - Top in-demand skills (filterable by domain), average salary ranges by domain, workplace split, and salary progression by seniority.
  - A searchable, filterable **Job Database Explorer** table of all 159 clean postings.

---

## 5. How to Run the Project

### Start the Web App (React UI + Python API)
```bash
python3 api/server.py
```
Open `http://127.0.0.1:8000` in your browser.

### Retrain the Model Artifact (Optional)
```bash
python3 -m src.train_model
```

### Run Automated Tests
```bash
pytest
```

### Run Frontend in Dev Mode (Optional, for UI hot-reload)
```bash
cd frontend && npm run dev
```
