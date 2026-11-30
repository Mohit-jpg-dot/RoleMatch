"""
Unit Test Suite for AI Job Recommendation System.
Tests data processing, parser, recommender engine, and analytics.
"""

import pytest
import os
import pandas as pd
from src.data_processing import normalize_skill, parse_skills_list, load_clean_jobs
from src.parser import ResumeParser
from src.recommender import JobRecommender
from src.analytics import JobMarketAnalytics

@pytest.fixture(scope="module")
def sample_dataset_path():
    clean_path = "data/processed/clean_jobs.csv"
    assert os.path.exists(clean_path), f"Clean jobs dataset must exist at {clean_path}"
    return clean_path

@pytest.fixture(scope="module")
def recommender(sample_dataset_path):
    return JobRecommender(dataset_path=sample_dataset_path)

@pytest.fixture(scope="module")
def parser():
    return ResumeParser()

@pytest.fixture(scope="module")
def analytics(sample_dataset_path):
    return JobMarketAnalytics(dataset_path=sample_dataset_path)

# --- Test Data Processing ---
def test_normalize_skill():
    assert normalize_skill("k8s") == "Kubernetes"
    assert normalize_skill("py") == "Python"
    assert normalize_skill("reactjs") == "React"
    assert normalize_skill("docker") == "Docker"
    assert normalize_skill("ml") == "Machine Learning"

def test_parse_skills_list():
    raw_str = "python, K8S, reactjs, python"
    parsed = parse_skills_list(raw_str)
    assert "Python" in parsed
    assert "Kubernetes" in parsed
    assert "React" in parsed
    assert len(parsed) == 3  # deduplicated

def test_load_clean_jobs(sample_dataset_path):
    df = load_clean_jobs(sample_dataset_path)
    assert len(df) > 50
    assert "job_title" in df.columns
    assert "required_skills_list" in df.columns
    assert isinstance(df.iloc[0]["required_skills_list"], list)
    assert df["salary_min"].min() > 0
    assert (df["salary_max"] >= df["salary_min"]).all()

# --- Test Parser ---
def test_parser_skill_extraction(parser):
    text = "Proficient software engineer with background in Python, PyTorch, Docker, and PostgreSQL."
    skills = parser.extract_skills_from_text(text)
    assert "Python" in skills
    assert "PyTorch" in skills
    assert "Docker" in skills
    assert "PostgreSQL" in skills

def test_parser_experience_extraction(parser):
    text = "I have 4 years of experience as a machine learning developer."
    exp = parser.extract_experience_years(text)
    assert exp == 4

def test_parser_profile_building(parser):
    profile = parser.parse_profile(
        resume_text="Senior engineer with 5+ years experience in React and Node.js.",
        manual_skills=["Docker"],
        target_role="Full Stack Developer"
    )
    assert profile["experience_years"] == 5
    assert "React" in profile["skills"]
    assert "Node.js" in profile["skills"]
    assert "Docker" in profile["skills"]
    assert profile["target_role"] == "Full Stack Developer"

# --- Test Recommender ---
def test_recommender_results_structure(recommender):
    recs = recommender.recommend(
        skills=["Python", "PyTorch", "SQL"],
        experience_years=2,
        top_k=5
    )
    assert len(recs) <= 5
    assert len(recs) > 0
    first = recs[0]
    assert "job_id" in first
    assert "match_percentage" in first
    assert 0.0 <= first["match_percentage"] <= 100.0
    assert "matched_skills" in first
    assert "missing_skills" in first
    assert "recommendation_reason" in first

def test_recommender_ranking_order(recommender):
    recs = recommender.recommend(
        skills=["Python", "Docker", "AWS", "Kubernetes"],
        experience_years=3,
        top_k=5
    )
    scores = [r["match_percentage"] for r in recs]
    assert scores == sorted(scores, reverse=True)

def test_recommender_filters(recommender):
    recs = recommender.recommend(
        skills=["Python"],
        filter_job_type="Remote",
        top_k=5
    )
    for r in recs:
        assert r["job_type"].lower() == "remote"

def test_skill_gap_analysis(recommender):
    gap = recommender.analyze_skill_gap(
        candidate_skills=["Python", "SQL"],
        target_role_or_category="Machine Learning"
    )
    assert "target" in gap
    assert "jobs_analyzed" in gap
    assert gap["jobs_analyzed"] > 0
    assert "top_missing_skills" in gap
    assert isinstance(gap["top_missing_skills"], list)

# --- Test Analytics ---
def test_analytics_summary(analytics):
    summary = analytics.get_summary_metrics()
    assert summary["total_jobs"] > 50
    assert summary["avg_min_salary"] > 0
    assert summary["avg_max_salary"] > summary["avg_min_salary"]

def test_analytics_top_skills(analytics):
    top_skills = analytics.get_top_skills(top_n=5)
    assert len(top_skills) == 5
    assert "Skill" in top_skills.columns
    assert "Job Postings" in top_skills.columns


# --- Test Trained Model Artifact ---
def test_trained_model_artifact_exists_and_loads(sample_dataset_path):
    model_path = "models/job_recommender_model.pkl"
    metadata_path = "models/model_metadata.json"
    assert os.path.exists(model_path), f"Trained model not found at {model_path}"
    assert os.path.exists(metadata_path), f"Model metadata not found at {metadata_path}"

    loaded = JobRecommender(dataset_path=sample_dataset_path, model_path=model_path)
    recs = loaded.recommend(skills=["Python", "Docker"], experience_years=2, top_k=3)
    assert len(recs) == 3
    assert loaded.job_tfidf_matrix.shape[0] == len(loaded.df)
