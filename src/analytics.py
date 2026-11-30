"""
Job Market Analytics Module for AI Job Recommendation.
Computes market insights, in-demand skill rankings, salary distributions,
and hiring trends across categories and experience tiers.
"""

import pandas as pd
from typing import Dict, Any, List, Optional
from src.data_processing import load_clean_jobs

class JobMarketAnalytics:
    def __init__(self, dataset_path: str = "data/processed/clean_jobs.csv"):
        self.df = load_clean_jobs(dataset_path)

    def get_summary_metrics(self) -> Dict[str, Any]:
        """High-level summary indicators of the job dataset."""
        total_jobs = len(self.df)
        total_companies = self.df["company"].nunique()
        total_categories = self.df["category"].nunique()
        avg_min_salary = int(self.df["salary_min"].mean())
        avg_max_salary = int(self.df["salary_max"].mean())
        remote_pct = round((self.df["job_type"].str.lower() == "remote").mean() * 100, 1)

        return {
            "total_jobs": total_jobs,
            "total_companies": total_companies,
            "total_categories": total_categories,
            "avg_min_salary": avg_min_salary,
            "avg_max_salary": avg_max_salary,
            "remote_pct": remote_pct
        }

    def get_top_skills(self, category: Optional[str] = None, top_n: int = 15) -> pd.DataFrame:
        """Returns the most demanded skills across all jobs or within a specific category."""
        df_sub = self.df
        if category and category != "All":
            df_sub = self.df[self.df["category"].str.lower() == category.lower()]

        counts = {}
        for skills in df_sub["required_skills_list"]:
            for s in skills:
                counts[s] = counts.get(s, 0) + 1

        items = [{"Skill": k, "Job Postings": v, "Percentage": round((v / len(df_sub)) * 100, 1)}
                 for k, v in sorted(counts.items(), key=lambda x: x[1], reverse=True)]
        
        return pd.DataFrame(items[:top_n])

    def get_salary_by_category(self) -> pd.DataFrame:
        """Average salary breakdown by tech category."""
        grouped = self.df.groupby("category").agg(
            Average_Min_Salary=("salary_min", "mean"),
            Average_Max_Salary=("salary_max", "mean"),
            Total_Postings=("job_id", "count")
        ).reset_index()

        grouped["Average_Min_Salary"] = grouped["Average_Min_Salary"].round().astype(int)
        grouped["Average_Max_Salary"] = grouped["Average_Max_Salary"].round().astype(int)
        grouped = grouped.sort_values(by="Average_Max_Salary", ascending=False)
        return grouped

    def get_salary_by_experience(self) -> pd.DataFrame:
        """Salary spread across experience tiers."""
        order = ["Entry-level", "Mid-level", "Senior-level", "Lead / Principal"]
        grouped = self.df.groupby("experience_level").agg(
            Average_Min_Salary=("salary_min", "mean"),
            Average_Max_Salary=("salary_max", "mean"),
            Count=("job_id", "count")
        ).reindex(order).dropna().reset_index()

        grouped["Average_Min_Salary"] = grouped["Average_Min_Salary"].round().astype(int)
        grouped["Average_Max_Salary"] = grouped["Average_Max_Salary"].round().astype(int)
        return grouped

    def get_job_type_distribution(self) -> pd.DataFrame:
        """Distribution of work arrangements (Remote, Hybrid, Full-time)."""
        counts = self.df["job_type"].value_counts().reset_index()
        counts.columns = ["Job Type", "Count"]
        counts["Percentage"] = (counts["Count"] / len(self.df) * 100).round(1)
        return counts

    def get_location_distribution(self, top_n: int = 10) -> pd.DataFrame:
        """Top hiring locations."""
        counts = self.df["location"].value_counts().reset_index()
        counts.columns = ["Location", "Postings"]
        return counts.head(top_n)

    def get_competency_radar(self, candidate_skills: List[str]) -> Dict[str, Any]:
        """
        Groups candidate skills across 5 core tech axes and returns radar metrics (0-100).
        """
        cand_lower = {s.lower() for s in (candidate_skills or [])}

        domains = {
            "AI & Data Science": ["python", "pytorch", "tensorflow", "scikit-learn", "deep learning", "nlp", "pandas", "numpy", "mlflow", "langchain"],
            "Web & Full-Stack": ["javascript", "typescript", "react", "node.js", "django", "fastapi", "java", "spring boot", "go", "html5", "css3"],
            "Cloud & DevOps": ["docker", "kubernetes", "aws", "terraform", "ci/cd", "linux", "github actions", "prometheus", "grafana", "azure"],
            "Databases & Big Data": ["sql", "postgresql", "mongodb", "redis", "apache spark", "airflow", "snowflake", "dbt", "kafka", "bigquery"],
            "Security & Testing": ["network security", "penetration testing", "owasp", "selenium", "cypress", "pytest", "postman", "cryptography", "wireshark"]
        }

        radar_data = []
        for domain_name, domain_skills in domains.items():
            matched = [s for s in domain_skills if s in cand_lower]
            # 4 skills in a domain indicates ~100% domain proficiency
            score = min(100, int((len(matched) / 4) * 100)) if matched else 10
            radar_data.append({
                "Domain": domain_name,
                "Proficiency": score,
                "Matched_Count": len(matched)
            })

        return pd.DataFrame(radar_data)

    def get_curated_learning_path(self, missing_skills: List[str]) -> List[Dict[str, str]]:
        """
        Generates actionable, structured learning recommendations for missing skills.
        """
        knowledge_base = {
            "kubernetes": {"difficulty": "Intermediate-Advanced", "time": "3-4 Weeks", "resource": "Kubernetes Docs / CKA Certification", "badge": "Cloud"},
            "docker": {"difficulty": "Beginner-Intermediate", "time": "1-2 Weeks", "resource": "Docker Mastery / Interactive Labs", "badge": "DevOps"},
            "pytorch": {"difficulty": "Intermediate", "time": "3-4 Weeks", "resource": "DeepLearning.AI PyTorch Specialization", "badge": "AI/ML"},
            "tensorflow": {"difficulty": "Intermediate", "time": "3-4 Weeks", "resource": "TensorFlow Developer Certificate Course", "badge": "AI/ML"},
            "aws": {"difficulty": "Intermediate", "time": "3-5 Weeks", "resource": "AWS Solutions Architect Associate (SAA-C03)", "badge": "Cloud"},
            "terraform": {"difficulty": "Intermediate", "time": "2 Weeks", "resource": "HashiCorp Certified Terraform Associate", "badge": "DevOps"},
            "apache spark": {"difficulty": "Intermediate-Advanced", "time": "3 Weeks", "resource": "Databricks Spark & PySpark Guides", "badge": "Big Data"},
            "react": {"difficulty": "Beginner-Intermediate", "time": "2-3 Weeks", "resource": "React.dev Interactive Docs & EpicReact", "badge": "Frontend"},
            "sql": {"difficulty": "Beginner", "time": "1-2 Weeks", "resource": "Mode Analytics SQL Tutorial / LeetCode SQL 50", "badge": "Database"},
            "postgresql": {"difficulty": "Beginner-Intermediate", "time": "2 Weeks", "resource": "PostgreSQL Mastery & Query Optimization", "badge": "Database"},
            "fastapi": {"difficulty": "Beginner-Intermediate", "time": "1 Week", "resource": "FastAPI Official Tutorial by Tiangolo", "badge": "Backend"},
            "langchain": {"difficulty": "Intermediate", "time": "1-2 Weeks", "resource": "DeepLearning.AI LangChain for LLM Apps", "badge": "GenAI"},
            "ci/cd": {"difficulty": "Beginner-Intermediate", "time": "1 Week", "resource": "GitHub Actions Official Docs & Projects", "badge": "DevOps"},
            "owasp": {"difficulty": "Intermediate", "time": "2 Weeks", "resource": "OWASP Top 10 Web Security Standards", "badge": "Security"},
            "selenium": {"difficulty": "Beginner-Intermediate", "time": "1-2 Weeks", "resource": "Test Automation University Selenium Course", "badge": "QA"}
        }

        path = []
        for s in missing_skills:
            s_lower = s.lower()
            info = knowledge_base.get(s_lower, {
                "difficulty": "Intermediate",
                "time": "2-3 Weeks",
                "resource": f"Official {s} Documentation & Real-world Projects",
                "badge": "Core Skill"
            })
            path.append({
                "skill": s,
                "difficulty": info["difficulty"],
                "est_time": info["time"],
                "resource": info["resource"],
                "badge": info["badge"]
            })
        return path
