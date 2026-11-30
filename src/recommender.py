"""
AI Recommendation Engine for Job Matching and Skill Gap Analysis.
Combines TF-IDF semantic vector matching, explicit skill overlap ratio,
and experience compatibility into an explainable hybrid ranking model.
"""

import os
import re
import json
import pickle
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.data_processing import load_clean_jobs, normalize_skill, parse_skills_list

DEFAULT_MODEL_PATH = "models/job_recommender_model.pkl"
DEFAULT_METADATA_PATH = "models/model_metadata.json"

class JobRecommender:
    def __init__(
        self,
        dataset_path: str = "data/processed/clean_jobs.csv",
        model_path: Optional[str] = DEFAULT_MODEL_PATH,
        skill_weight: float = 0.45,
        nlp_weight: float = 0.40,
        exp_weight: float = 0.15
    ):
        self.dataset_path = dataset_path
        self.model_path = model_path
        self.skill_weight = skill_weight
        self.nlp_weight = nlp_weight
        self.exp_weight = exp_weight

        self.df = load_clean_jobs(dataset_path)

        if model_path and os.path.exists(model_path):
            self.load_model(model_path)
        else:
            self.vectorizer = TfidfVectorizer(
                ngram_range=(1, 2),
                stop_words="english",
                max_features=5000
            )
            self._fit_vectorizer()

    def _fit_vectorizer(self):
        """Fit TF-IDF matrix on enriched job features."""
        corpus = self.df["nlp_features"].fillna("").tolist()
        self.job_tfidf_matrix = self.vectorizer.fit_transform(corpus)

    def save_model(
        self,
        model_path: str = DEFAULT_MODEL_PATH,
        metadata_path: str = DEFAULT_METADATA_PATH
    ) -> Dict[str, Any]:
        """Serialize the trained TF-IDF vectorizer, matrix, and model metadata."""
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        artifact = {
            "vectorizer": self.vectorizer,
            "job_tfidf_matrix": self.job_tfidf_matrix,
            "dataset_path": self.dataset_path,
            "default_weights": {
                "skill_weight": self.skill_weight,
                "nlp_weight": self.nlp_weight,
                "exp_weight": self.exp_weight,
            },
        }
        with open(model_path, "wb") as f:
            pickle.dump(artifact, f)

        metadata = {
            "model_name": "RoleMatch Hybrid Job Recommender",
            "model_type": "TF-IDF (1,2-gram) Cosine Similarity + Skill & Experience Hybrid",
            "model_file": model_path,
            "dataset_path": self.dataset_path,
            "num_jobs": int(len(self.df)),
            "vocab_size": int(len(self.vectorizer.vocabulary_)),
            "tfidf_matrix_shape": list(self.job_tfidf_matrix.shape),
            "default_weights": artifact["default_weights"],
            "trained_at": datetime.now(timezone.utc).isoformat(),
        }
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

        return metadata

    def load_model(self, model_path: str = DEFAULT_MODEL_PATH):
        """Load a pre-trained TF-IDF vectorizer and matrix from disk."""
        with open(model_path, "rb") as f:
            artifact = pickle.load(f)
        self.vectorizer = artifact["vectorizer"]
        self.job_tfidf_matrix = artifact["job_tfidf_matrix"]
        if self.job_tfidf_matrix.shape[0] != len(self.df):
            self._fit_vectorizer()

    def calculate_experience_score(self, candidate_exp: int, job_min_exp: int) -> float:
        """
        Calculates compatibility score based on candidate experience vs required minimum.
        """
        if candidate_exp >= job_min_exp:
            if candidate_exp <= job_min_exp + 3:
                return 1.0
            # Slight overqualification damping but remains high
            return max(0.75, 1.0 - 0.04 * (candidate_exp - (job_min_exp + 3)))
        else:
            gap = job_min_exp - candidate_exp
            if gap == 1:
                return 0.80
            elif gap == 2:
                return 0.60
            elif gap == 3:
                return 0.40
            else:
                return max(0.15, 1.0 - 0.20 * gap)

    def calculate_skill_scores(
        self,
        candidate_skills: List[str],
        required_skills: List[str],
        preferred_skills: List[str]
    ) -> Tuple[float, List[str], List[str], List[str]]:
        """
        Calculate explicit skill overlap and gap.
        Returns: (skill_score, matched_req, missing_req, matched_pref)
        """
        cand_set = {s.lower() for s in candidate_skills}
        req_set = {s.lower(): s for s in required_skills}
        pref_set = {s.lower(): s for s in preferred_skills}

        matched_req = [orig for lower, orig in req_set.items() if lower in cand_set]
        missing_req = [orig for lower, orig in req_set.items() if lower not in cand_set]
        matched_pref = [orig for lower, orig in pref_set.items() if lower in cand_set]

        req_ratio = len(matched_req) / len(req_set) if len(req_set) > 0 else 1.0
        pref_ratio = len(matched_pref) / len(pref_set) if len(pref_set) > 0 else 0.0

        skill_score = 0.85 * req_ratio + 0.15 * pref_ratio
        return skill_score, matched_req, missing_req, matched_pref

    def recommend(
        self,
        skills: Optional[List[str]] = None,
        experience_years: int = 0,
        target_role: str = "",
        resume_text: str = "",
        filter_job_type: str = "All",
        filter_location: str = "All",
        filter_category: str = "All",
        min_salary: Optional[int] = None,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Generate ranked job recommendations with explainable metrics.
        """
        candidate_skills = [normalize_skill(s) for s in (skills or [])]

        # 1. Build candidate search text for NLP embedding
        skills_text = " ".join(candidate_skills)
        query_text = f"{target_role} {target_role} {skills_text} {skills_text} {resume_text}"
        query_vector = self.vectorizer.transform([query_text])

        # 2. Compute Cosine Similarities across all jobs
        nlp_similarities = cosine_similarity(query_vector, self.job_tfidf_matrix).flatten()

        results = []
        for idx, row in self.df.iterrows():
            # Apply hard filters
            if filter_job_type != "All" and row["job_type"].lower() != filter_job_type.lower():
                continue
            if filter_category != "All" and row["category"].lower() != filter_category.lower():
                continue
            if filter_location != "All" and filter_location.lower() not in row["location"].lower():
                continue
            if min_salary is not None and row["salary_max"] < min_salary:
                continue

            # Skill matching
            skill_score, matched_req, missing_req, matched_pref = self.calculate_skill_scores(
                candidate_skills,
                row["required_skills_list"],
                row["preferred_skills_list"]
            )

            # NLP Similarity
            nlp_score = float(nlp_similarities[idx])

            # Experience alignment
            exp_score = self.calculate_experience_score(experience_years, row["min_experience_years"])

            # Hybrid score
            total_score = (
                self.skill_weight * skill_score +
                self.nlp_weight * nlp_score +
                self.exp_weight * exp_score
            )
            match_pct = round(min(1.0, max(0.0, total_score)) * 100, 1)

            # Match Tier
            if match_pct >= 85:
                match_tier = "Top Match"
                badge_color = "green"
            elif match_pct >= 70:
                match_tier = "Strong Match"
                badge_color = "blue"
            elif match_pct >= 50:
                match_tier = "Moderate Match"
                badge_color = "orange"
            else:
                match_tier = "Skill Gap"
                badge_color = "red"

            # Explainable AI reason
            req_total = len(row["required_skills_list"])
            req_matched = len(matched_req)
            if missing_req:
                missing_str = ", ".join(missing_req[:3])
                reason = (
                    f"Matches {req_matched}/{req_total} required skills. "
                    f"Boost fit by acquiring: {missing_str}."
                )
            else:
                reason = "Complete match on all required technical skills for this position!"

            results.append({
                "job_id": row["job_id"],
                "job_title": row["job_title"],
                "company": row["company"],
                "category": row["category"],
                "location": row["location"],
                "job_type": row["job_type"],
                "experience_level": row["experience_level"],
                "min_experience_years": row["min_experience_years"],
                "salary_min": row["salary_min"],
                "salary_max": row["salary_max"],
                "currency": row["currency"],
                "job_description": row["job_description"],
                "posted_date": row["posted_date"],
                "required_skills": row["required_skills_list"],
                "preferred_skills": row["preferred_skills_list"],
                "match_percentage": match_pct,
                "match_tier": match_tier,
                "badge_color": badge_color,
                "skill_score": round(skill_score * 100, 1),
                "nlp_score": round(nlp_score * 100, 1),
                "exp_score": round(exp_score * 100, 1),
                "matched_skills": matched_req,
                "missing_skills": missing_req,
                "matched_preferred": matched_pref,
                "recommendation_reason": reason
            })

        # Sort by match percentage descending
        results.sort(key=lambda x: x["match_percentage"], reverse=True)
        return results[:top_k]

    def analyze_skill_gap(
        self,
        candidate_skills: List[str],
        target_role_or_category: str
    ) -> Dict[str, Any]:
        """
        Analyzes the candidate's skill gap relative to a target role or domain,
        identifying the highest ROI skills to learn.
        """
        cand_set = {s.lower() for s in candidate_skills}
        
        # Filter jobs matching target
        query = target_role_or_category.lower()
        matched_jobs = self.df[
            self.df["job_title"].str.lower().str.contains(query, regex=False) |
            self.df["category"].str.lower().str.contains(query, regex=False)
        ]

        if len(matched_jobs) == 0:
            matched_jobs = self.df

        total_matching_jobs = len(matched_jobs)
        skill_frequency = {}

        for _, row in matched_jobs.iterrows():
            for skill in row["required_skills_list"]:
                skill_frequency[skill] = skill_frequency.get(skill, 0) + 1

        # Separate into possessed vs missing
        possessed = []
        missing_ranked = []

        for skill, freq in sorted(skill_frequency.items(), key=lambda x: x[1], reverse=True):
            demand_pct = round((freq / total_matching_jobs) * 100, 1)
            item = {"skill": skill, "job_count": freq, "demand_percentage": demand_pct}
            if skill.lower() in cand_set:
                possessed.append(item)
            else:
                missing_ranked.append(item)

        coverage_ratio = len(possessed) / (len(possessed) + len(missing_ranked)) if (possessed or missing_ranked) else 0.0

        return {
            "target": target_role_or_category,
            "jobs_analyzed": total_matching_jobs,
            "market_coverage_percentage": round(coverage_ratio * 100, 1),
            "possessed_skills": possessed,
            "top_missing_skills": missing_ranked[:8]
        }
