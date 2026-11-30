"""
Data Preprocessing and Validation Pipeline for AI Job Recommendation.
Cleans raw job postings, standardizes skills with a canonical taxonomy,
handles synonyms/aliases, validates numerical constraints, and prepares
features for the NLP recommendation engine.
"""

import os
import re
import json
import pandas as pd
from typing import List, Set, Dict, Optional

# Canonical Skill Taxonomy & Aliases
SKILL_ALIASES = {
    # Programming Languages
    "py": "Python",
    "python3": "Python",
    "js": "JavaScript",
    "javascript": "JavaScript",
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "golang": "Go",
    "go lang": "Go",
    "c++": "C++",
    "cpp": "C++",
    "c#": "C#",
    "csharp": "C#",
    "rb": "Ruby",
    "ruby": "Ruby",
    "php": "PHP",
    "scala": "Scala",
    "swift": "Swift",
    "kotlin": "Kotlin",
    "rust": "Rust",
    "bash": "Bash",
    "shell": "Shell Scripting",
    "shell scripting": "Shell Scripting",

    # AI / ML / Data Science
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning",
    "dl": "Deep Learning",
    "nlp": "NLP",
    "natural language processing": "NLP",
    "cv": "Computer Vision",
    "computer vision": "Computer Vision",
    "genai": "Generative AI",
    "generative ai": "Generative AI",
    "llm": "LLM",
    "llms": "LLM",
    "large language models": "LLM",
    "pytorch": "PyTorch",
    "torch": "PyTorch",
    "tensorflow": "TensorFlow",
    "tf": "TensorFlow",
    "scikit-learn": "Scikit-Learn",
    "sklearn": "Scikit-Learn",
    "scikitlearn": "Scikit-Learn",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "scipy": "SciPy",
    "keras": "Keras",
    "opencv": "OpenCV",
    "huggingface": "Hugging Face",
    "hugging face": "Hugging Face",
    "transformers": "Hugging Face",
    "langchain": "LangChain",
    "llamaindex": "LlamaIndex",
    "mlflow": "MLflow",
    "sagemaker": "AWS SageMaker",
    "aws sagemaker": "AWS SageMaker",
    "vector databases": "Vector Databases",
    "chromadb": "Vector Databases",
    "pinecone": "Vector Databases",
    "weaviate": "Vector Databases",
    "qdrant": "Vector Databases",
    "bert": "BERT",

    # Web & Backend
    "react": "React",
    "reactjs": "React",
    "react.js": "React",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "vue": "Vue.js",
    "vuejs": "Vue.js",
    "angular": "Angular",
    "angularjs": "Angular",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "node": "Node.js",
    "express": "Express.js",
    "expressjs": "Express.js",
    "django": "Django",
    "fastapi": "FastAPI",
    "flask": "Flask",
    "spring": "Spring Boot",
    "springboot": "Spring Boot",
    "spring boot": "Spring Boot",
    "graphql": "GraphQL",
    "rest": "REST APIs",
    "restful": "REST APIs",
    "rest api": "REST APIs",
    "rest apis": "REST APIs",
    "microservices": "Microservices",
    "html": "HTML5",
    "html5": "HTML5",
    "css": "CSS3",
    "css3": "CSS3",
    "tailwind": "Tailwind CSS",
    "tailwindcss": "Tailwind CSS",
    "bootstrap": "Bootstrap",

    # Cloud & DevOps
    "docker": "Docker",
    "k8s": "Kubernetes",
    "kubernetes": "Kubernetes",
    "terraform": "Terraform",
    "aws": "AWS",
    "amazon web services": "AWS",
    "azure": "Azure",
    "gcp": "GCP",
    "google cloud": "GCP",
    "ci/cd": "CI/CD",
    "cicd": "CI/CD",
    "github actions": "GitHub Actions",
    "jenkins": "Jenkins",
    "ansible": "Ansible",
    "argocd": "ArgoCD",
    "helm": "Helm",
    "prometheus": "Prometheus",
    "grafana": "Grafana",
    "linux": "Linux",
    "git": "Git",
    "github": "Git",
    "gitlab": "Git",

    # Databases & Big Data
    "sql": "SQL",
    "mysql": "MySQL",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "mongodb": "MongoDB",
    "mongo": "MongoDB",
    "redis": "Redis",
    "elasticsearch": "Elasticsearch",
    "cassandra": "Cassandra",
    "spark": "Apache Spark",
    "apache spark": "Apache Spark",
    "pyspark": "Apache Spark",
    "airflow": "Airflow",
    "apache airflow": "Airflow",
    "kafka": "Kafka",
    "apache kafka": "Kafka",
    "snowflake": "Snowflake",
    "bigquery": "BigQuery",
    "databricks": "Databricks",
    "dbt": "dbt",
    "hadoop": "Hadoop",

    # Cybersecurity
    "network security": "Network Security",
    "pentesting": "Penetration Testing",
    "penetration testing": "Penetration Testing",
    "wireshark": "Wireshark",
    "siem": "SIEM",
    "splunk": "Splunk",
    "cryptography": "Cryptography",
    "owasp": "OWASP",
    "vulnerability assessment": "Vulnerability Assessment",
    "iam": "Identity & Access Management (IAM)",
    "cloud security": "Cloud Security",
    "incident response": "Incident Response",

    # Product & Design
    "figma": "Figma",
    "wireframing": "Wireframing",
    "prototyping": "Prototyping",
    "user research": "User Research",
    "ui design": "UI Design",
    "ux design": "UI/UX Design",
    "agile": "Agile",
    "scrum": "Scrum",
    "jira": "Jira",
    "a/b testing": "A/B Testing",
    "product strategy": "Product Strategy",

    # QA & Testing
    "selenium": "Selenium",
    "cypress": "Cypress",
    "playwright": "Playwright",
    "postman": "Postman",
    "pytest": "PyTest",
    "jmeter": "JMeter",
    "test automation": "Test Automation"
}

# Reverse lookup dictionary: canonical skill name -> canonical skill name
CANONICAL_SKILLS = sorted(list(set(SKILL_ALIASES.values())))

def normalize_skill(skill: str) -> str:
    """Normalize a raw skill string to its canonical representation."""
    cleaned = skill.strip().lower()
    cleaned = re.sub(r"[\t\r\n]+", " ", cleaned)
    if cleaned in SKILL_ALIASES:
        return SKILL_ALIASES[cleaned]
    # Check if exact title-cased matches canonical
    for canonical in CANONICAL_SKILLS:
        if canonical.lower() == cleaned:
            return canonical
    return skill.strip().title()

def parse_skills_list(skills_val) -> List[str]:
    """Parse skill string or list into a deduplicated list of canonical skills."""
    if not skills_val or pd.isna(skills_val):
        return []
    if isinstance(skills_val, list):
        raw_items = skills_val
    else:
        raw_items = str(skills_val).split(",")
    
    seen = set()
    cleaned = []
    for item in raw_items:
        norm = normalize_skill(item)
        if norm and norm.lower() not in seen:
            seen.add(norm.lower())
            cleaned.append(norm)
    return cleaned

def clean_text_for_nlp(text: str) -> str:
    """Clean text by removing excessive symbols, lowercasing, while retaining tech terms."""
    if not text or pd.isna(text):
        return ""
    text = str(text).lower()
    # Normalize special tech terms with punctuation like c++, c#, .net, ci/cd
    text = re.sub(r"\bc\+\+\b", "cpp_special", text)
    text = re.sub(r"\bc#\b", "csharp_special", text)
    text = re.sub(r"\bci/cd\b", "cicd_special", text)
    text = re.sub(r"\.net\b", "dotnet_special", text)
    
    # Remove unwanted punctuation
    text = re.sub(r"[^a-zA-Z0-9_\s]", " ", text)
    
    # Restore special tech terms
    text = text.replace("cpp_special", "c++")
    text = text.replace("csharp_special", "c#")
    text = text.replace("cicd_special", "ci/cd")
    text = text.replace("dotnet_special", ".net")
    
    # Collapse multiple whitespaces
    text = re.sub(r"\s+", " ", text).strip()
    return text

def build_searchable_content(row: pd.Series) -> str:
    """Combine job features into a rich text corpus for TF-IDF embedding."""
    title = str(row.get("job_title", ""))
    category = str(row.get("category", ""))
    company = str(row.get("company", ""))
    req_skills = " ".join(row.get("required_skills_list", []))
    pref_skills = " ".join(row.get("preferred_skills_list", []))
    exp_level = str(row.get("experience_level", ""))
    job_type = str(row.get("job_type", ""))
    desc = clean_text_for_nlp(str(row.get("job_description", "")))
    
    # Give higher weight to title, category, and required skills by repeating
    combined = (
        f"{title} {title} "
        f"{category} {category} "
        f"{req_skills} {req_skills} {req_skills} "
        f"{pref_skills} "
        f"{exp_level} {job_type} {company} "
        f"{desc}"
    )
    return combined

def clean_and_validate_dataset(
    raw_path: str = "data/raw/raw_jobs.csv",
    clean_csv_path: str = "data/processed/clean_jobs.csv",
    taxonomy_path: str = "data/processed/skills_taxonomy.json"
) -> pd.DataFrame:
    """
    Validate, sanitize, standardize, and enrich the jobs dataset.
    """
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"Raw jobs file not found at: {raw_path}")

    os.makedirs(os.path.dirname(clean_csv_path), exist_ok=True)
    os.makedirs(os.path.dirname(taxonomy_path), exist_ok=True)

    df = pd.read_csv(raw_path)
    initial_count = len(df)
    print(f"[*] Starting cleaning pipeline with {initial_count} records.")

    # 1. Deduplicate by job_id or (job_title, company, location)
    df = df.drop_duplicates(subset=["job_id"]).copy()
    df = df.drop_duplicates(subset=["job_title", "company", "location"]).copy()

    # 2. Check and fill missing required fields
    required_cols = ["job_id", "job_title", "company", "category", "required_skills"]
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")
        df = df[df[col].notna() & (df[col].astype(str).str.strip() != "")].copy()

    # Optional fields default values
    df["preferred_skills"] = df["preferred_skills"].fillna("")
    df["job_type"] = df["job_type"].fillna("Full-time")
    df["experience_level"] = df["experience_level"].fillna("Mid-level")
    df["currency"] = df["currency"].fillna("USD")

    # 3. Numeric validation
    df["min_experience_years"] = pd.to_numeric(df["min_experience_years"], errors="coerce").fillna(0).astype(int)
    df["min_experience_years"] = df["min_experience_years"].clip(lower=0, upper=30)

    df["salary_min"] = pd.to_numeric(df["salary_min"], errors="coerce").fillna(50000).astype(int)
    df["salary_max"] = pd.to_numeric(df["salary_max"], errors="coerce").fillna(80000).astype(int)
    
    # Ensure salary_max >= salary_min
    invalid_salary = df["salary_max"] < df["salary_min"]
    df.loc[invalid_salary, "salary_max"] = df.loc[invalid_salary, "salary_min"] * 1.3

    # 4. Standardize skills
    df["required_skills_list"] = df["required_skills"].apply(parse_skills_list)
    df["preferred_skills_list"] = df["preferred_skills"].apply(parse_skills_list)
    
    # Store clean canonical strings
    df["required_skills_clean"] = df["required_skills_list"].apply(lambda lst: ", ".join(lst))
    df["preferred_skills_clean"] = df["preferred_skills_list"].apply(lambda lst: ", ".join(lst))
    df["all_skills_list"] = df.apply(
        lambda r: list(dict.fromkeys(r["required_skills_list"] + r["preferred_skills_list"])),
        axis=1
    )

    # 5. Build rich text content for TF-IDF
    df["nlp_features"] = df.apply(build_searchable_content, axis=1)

    # 6. Save clean dataset
    # We can store the list columns as comma-separated or json string in CSV
    export_df = df.copy()
    export_df["required_skills_json"] = export_df["required_skills_list"].apply(json.dumps)
    export_df["preferred_skills_json"] = export_df["preferred_skills_list"].apply(json.dumps)
    export_df["all_skills_json"] = export_df["all_skills_list"].apply(json.dumps)
    
    export_df.to_csv(clean_csv_path, index=False)
    print(f"[OK] Cleaned dataset saved to {clean_csv_path} ({len(export_df)} valid records)")

    # 7. Build and export skill taxonomy
    all_dataset_skills = set()
    category_skills_map = {}
    for _, row in df.iterrows():
        cat = row["category"]
        if cat not in category_skills_map:
            category_skills_map[cat] = set()
        for s in row["all_skills_list"]:
            all_dataset_skills.add(s)
            category_skills_map[cat].add(s)

    taxonomy = {
        "canonical_skills": sorted(list(all_dataset_skills)),
        "categories": {cat: sorted(list(s_set)) for cat, s_set in category_skills_map.items()},
        "alias_mappings": SKILL_ALIASES
    }

    with open(taxonomy_path, "w", encoding="utf-8") as f:
        json.dump(taxonomy, f, indent=2)
    print(f"[OK] Skills taxonomy saved to {taxonomy_path} ({len(all_dataset_skills)} unique skills)")

    return df

def load_clean_jobs(clean_csv_path: str = "data/processed/clean_jobs.csv") -> pd.DataFrame:
    """Load the preprocessed and clean jobs dataset with reconstructed list columns."""
    if not os.path.exists(clean_csv_path):
        raise FileNotFoundError(f"Clean jobs file not found at: {clean_csv_path}. Please run data_processing.py first.")
    
    df = pd.read_csv(clean_csv_path)
    if "required_skills_json" in df.columns:
        df["required_skills_list"] = df["required_skills_json"].apply(lambda x: json.loads(x) if pd.notna(x) else [])
    elif "required_skills_clean" in df.columns:
        df["required_skills_list"] = df["required_skills_clean"].apply(parse_skills_list)
        
    if "preferred_skills_json" in df.columns:
        df["preferred_skills_list"] = df["preferred_skills_json"].apply(lambda x: json.loads(x) if pd.notna(x) else [])
    elif "preferred_skills_clean" in df.columns:
        df["preferred_skills_list"] = df["preferred_skills_clean"].apply(parse_skills_list)
        
    if "all_skills_json" in df.columns:
        df["all_skills_list"] = df["all_skills_json"].apply(lambda x: json.loads(x) if pd.notna(x) else [])
    else:
        df["all_skills_list"] = df.apply(
            lambda r: list(dict.fromkeys(r.get("required_skills_list", []) + r.get("preferred_skills_list", []))),
            axis=1
        )
    return df

if __name__ == "__main__":
    clean_and_validate_dataset()
