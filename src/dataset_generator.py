"""
Dataset Generator for AI Job Recommendation System.
Generates realistic, diverse, and well-structured job postings across 7 tech domains,
along with sample applicant profiles for evaluation and benchmarking.
"""

import os
import json
import random
import pandas as pd
from datetime import datetime, timedelta

def generate_job_dataset(output_path="data/raw/raw_jobs.csv", total_jobs=160, seed=42):
    random.seed(seed)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    job_templates = [
        # --- AI & Machine Learning ---
        {
            "category": "AI & Machine Learning",
            "titles": [
                "Machine Learning Engineer", "Senior ML Engineer", "Lead AI Researcher",
                "Data Scientist", "NLP Engineer", "Computer Vision Specialist",
                "MLOps Engineer", "Generative AI / LLM Engineer", "Deep Learning Engineer"
            ],
            "skills_pool": [
                "Python", "PyTorch", "TensorFlow", "Scikit-Learn", "Pandas", "NumPy",
                "Docker", "Kubernetes", "MLflow", "Hugging Face", "LangChain", "SQL",
                "FastAPI", "OpenCV", "AWS SageMaker", "Spark", "Git", "C++", "BERT",
                "Vector Databases", "REST APIs", "Deep Learning", "NLP", "Mathematics"
            ],
            "descriptions": [
                "Design, build, and deploy production-grade machine learning models. Collaborate with data engineering and product teams to integrate AI models into high-scale services. Optimize model latency and maintain ML pipelines using MLOps best practices.",
                "Lead the exploration, development, and fine-tuning of deep learning models and large language models (LLMs). Benchmark model accuracy, build data preparation pipelines, and deploy inference microservices.",
                "Develop predictive models and natural language processing solutions to power intelligent enterprise products. Extract insights from complex multimodal datasets and conduct statistical hypothesis testing."
            ]
        },
        # --- Software Engineering ---
        {
            "category": "Software Engineering",
            "titles": [
                "Full Stack Developer", "Backend Software Engineer", "Senior Frontend Engineer",
                "Python Developer", "Java Software Engineer", "Golang Backend Engineer",
                "Mobile App Developer (Flutter/React Native)", "iOS Developer (Swift)", "Software Engineer II"
            ],
            "skills_pool": [
                "Python", "JavaScript", "TypeScript", "React", "Node.js", "Django",
                "FastAPI", "Java", "Spring Boot", "Go", "PostgreSQL", "MongoDB",
                "Redis", "Docker", "GraphQL", "REST APIs", "Microservices", "Git",
                "HTML5", "CSS3", "Tailwind CSS", "Next.js", "AWS", "CI/CD", "Kafka"
            ],
            "descriptions": [
                "Architect, develop, and maintain scalable web applications and microservices. Write clean, test-driven code and collaborate across agile sprints to deliver responsive, user-centric features.",
                "Build robust backend systems and RESTful/GraphQL APIs handling high concurrency. Ensure low latency, database query optimization, and secure user authentication workflows.",
                "Create elegant, intuitive, and accessible frontend interfaces using modern UI frameworks. Integrate with backend APIs and optimize web vital performance metrics."
            ]
        },
        # --- Cloud & DevOps ---
        {
            "category": "Cloud & DevOps",
            "titles": [
                "DevOps Engineer", "Senior Site Reliability Engineer (SRE)", "Cloud Infrastructure Architect",
                "Platform Engineer", "Kubernetes Specialist", "Cloud Security & Systems Engineer"
            ],
            "skills_pool": [
                "Docker", "Kubernetes", "Terraform", "AWS", "Azure", "GCP", "Linux",
                "CI/CD", "GitHub Actions", "Jenkins", "Ansible", "Prometheus", "Grafana",
                "Python", "Bash", "Shell Scripting", "Networking", "ArgoCD", "Helm", "Git"
            ],
            "descriptions": [
                "Automate cloud infrastructure provisioning using Infrastructure as Code (Terraform) and manage production Kubernetes clusters. Implement robust CI/CD pipelines to streamline deployments.",
                "Ensure high availability, uptime, and incident response for globally distributed cloud platforms. Monitor system telemetry with Prometheus/Grafana and optimize cloud cost governance.",
                "Partner with engineering teams to improve release velocity, enforce container security, and implement modern GitOps deployment workflows."
            ]
        },
        # --- Data Engineering ---
        {
            "category": "Data Engineering",
            "titles": [
                "Data Engineer", "Senior Data Platform Engineer", "Big Data Engineer",
                "Analytics Engineer", "ETL Developer", "Data Warehouse Architect"
            ],
            "skills_pool": [
                "Python", "SQL", "Apache Spark", "Airflow", "Snowflake", "dbt",
                "Kafka", "PostgreSQL", "BigQuery", "Databricks", "Hadoop", "AWS",
                "ETL Pipelines", "Data Modeling", "Docker", "Git", "Scala"
            ],
            "descriptions": [
                "Design, construct, and monitor automated ETL/ELT pipelines processing terabytes of data daily. Maintain data warehouse schemas and guarantee high data quality for analytics.",
                "Build event-driven streaming pipelines using Kafka and Spark. Scale data platform infrastructure to empower data scientists and business intelligence teams.",
                "Transform raw business data into clean, curated dimensional data models using dbt, Airflow, and cloud data warehouses like Snowflake and BigQuery."
            ]
        },
        # --- Cybersecurity ---
        {
            "category": "Cybersecurity",
            "titles": [
                "Cybersecurity Analyst", "Information Security Specialist", "Penetration Tester",
                "Cloud Security Engineer", "SOC Analyst Tier 2", "Application Security Engineer"
            ],
            "skills_pool": [
                "Network Security", "Penetration Testing", "Wireshark", "SIEM", "Splunk",
                "Linux", "Python", "Cryptography", "OWASP", "Vulnerability Assessment",
                "Firewalls", "Cloud Security", "Incident Response", "Identity & Access Management (IAM)", "Docker"
            ],
            "descriptions": [
                "Monitor security event logs, detect intrusions, and conduct swift incident response protocols. Perform vulnerability scans and security posture assessments across enterprise infrastructure.",
                "Conduct application security reviews, threat modeling, and ethical hacking/penetration testing to identify security flaws before releases go to production.",
                "Design and enforce Zero Trust cloud security policies, Identity and Access Management (IAM), and compliance frameworks (SOC2, ISO 27001)."
            ]
        },
        # --- Product & Design ---
        {
            "category": "Product & Design",
            "titles": [
                "Product Manager - Technical", "Associate Product Manager", "UI/UX Designer",
                "Senior Product Designer", "User Researcher", "Product Lead"
            ],
            "skills_pool": [
                "Product Strategy", "Figma", "User Research", "Agile", "Scrum",
                "Wireframing", "Prototyping", "Data Analytics", "SQL", "A/B Testing",
                "Roadmapping", "Jira", "UI Design", "Design Systems", "Usability Testing"
            ],
            "descriptions": [
                "Define product roadmaps, prioritize feature backlogs, and work closely with engineering, design, and business stakeholders to bring innovative digital products to market.",
                "Create intuitive wireframes, interactive prototypes, and design systems in Figma. Lead user testing sessions and translate user feedback into delightful UI/UX experiences.",
                "Analyze user engagement metrics, conduct A/B tests, and drive data-informed product enhancements to maximize customer satisfaction and business growth."
            ]
        },
        # --- Quality Assurance & Testing ---
        {
            "category": "Quality Assurance",
            "titles": [
                "QA Automation Engineer", "Software Development Engineer in Test (SDET)",
                "Senior QA Specialist", "Performance Test Engineer"
            ],
            "skills_pool": [
                "Selenium", "Cypress", "Playwright", "Python", "Java", "JavaScript",
                "Postman", "REST APIs", "Test Automation", "JMeter", "Git",
                "CI/CD", "Agile", "SQL", "Docker", "PyTest"
            ],
            "descriptions": [
                "Design, implement, and maintain automated end-to-end and API testing suites. Integrate test automation into CI/CD pipelines to guarantee bug-free releases.",
                "Conduct performance, load, and stress testing using JMeter to identify bottlenecks in microservices. Partner with developers to resolve defects early in the SDLC.",
                "Develop comprehensive test strategies, test plans, and automation frameworks to ensure maximum test coverage across web and mobile platforms."
            ]
        }
    ]

    companies = [
        "Google", "Microsoft", "Amazon", "Meta", "Apple", "Netflix", "Uber",
        "Airbnb", "Stripe", "Databricks", "Snowflake", "Atlassian", "Salesforce",
        "Spotify", "Shopify", "Coinbase", "Adobe", "Oracle", "Cisco", "Intel",
        "Nvidia", "Flipkart", "Zomato", "Razorpay", "Swiggy", "InMobi", "Freshworks",
        "NextGen AI Labs", "CloudScale Technologies", "CyberShield Solutions", "FinTech Innovations"
    ]

    locations = [
        ("Bangalore, India", "Hybrid"),
        ("Hyderabad, India", "Full-time"),
        ("Pune, India", "Hybrid"),
        ("Remote - Global", "Remote"),
        ("Remote - US", "Remote"),
        ("San Francisco, CA", "Hybrid"),
        ("New York, NY", "Full-time"),
        ("Seattle, WA", "Hybrid"),
        ("Austin, TX", "Full-time"),
        ("London, UK", "Hybrid"),
        ("Berlin, Germany", "Remote"),
        ("Toronto, Canada", "Hybrid")
    ]

    experience_tiers = [
        {"level": "Entry-level", "min_years": 0, "max_years": 2, "salary_mult": 1.0},
        {"level": "Mid-level", "min_years": 2, "max_years": 5, "salary_mult": 1.6},
        {"level": "Senior-level", "min_years": 5, "max_years": 8, "salary_mult": 2.3},
        {"level": "Lead / Principal", "min_years": 8, "max_years": 14, "salary_mult": 3.2}
    ]

    jobs = []
    base_salaries = {
        "AI & Machine Learning": 85000,
        "Software Engineering": 75000,
        "Cloud & DevOps": 80000,
        "Data Engineering": 78000,
        "Cybersecurity": 76000,
        "Product & Design": 72000,
        "Quality Assurance": 65000
    }

    start_date = datetime.now() - timedelta(days=60)

    for i in range(1, total_jobs + 1):
        job_id = f"JOB_{i:04d}"
        tmpl = random.choice(job_templates)
        category = tmpl["category"]
        title = random.choice(tmpl["titles"])
        company = random.choice(companies)
        loc, default_type = random.choice(locations)
        job_type = random.choice([default_type, "Remote", "Hybrid", "Full-time"])

        tier = random.choices(
            experience_tiers,
            weights=[0.25, 0.40, 0.25, 0.10],
            k=1
        )[0]

        exp_years = random.randint(tier["min_years"], tier["max_years"])

        # Pick skills
        num_req = random.randint(4, 6)
        num_pref = random.randint(2, 4)
        shuffled_skills = random.sample(tmpl["skills_pool"], min(len(tmpl["skills_pool"]), num_req + num_pref))
        req_skills = shuffled_skills[:num_req]
        pref_skills = shuffled_skills[num_req:num_req + num_pref]

        # Salary calculation
        base = base_salaries[category] * tier["salary_mult"]
        salary_min = int(round(base * random.uniform(0.9, 1.05), -3))
        salary_max = int(round(salary_min * random.uniform(1.2, 1.45), -3))

        desc_intro = random.choice(tmpl["descriptions"])
        desc_full = (
            f"Role Overview:\n{desc_intro}\n\n"
            f"Key Responsibilities:\n"
            f"- Build robust solutions using {', '.join(req_skills[:3])}.\n"
            f"- Collaborate with multidisciplinary engineers, researchers, and stakeholders.\n"
            f"- Ensure system resilience, automated testing, and comprehensive documentation.\n\n"
            f"Required Qualifications:\n"
            f"- {exp_years}+ years of hands-on experience in {category}.\n"
            f"- Proficiency in {', '.join(req_skills)}.\n"
            f"- Bonus experience in {', '.join(pref_skills)}."
        )

        posted_date = (start_date + timedelta(days=random.randint(0, 58))).strftime("%Y-%m-%d")

        jobs.append({
            "job_id": job_id,
            "job_title": title,
            "company": company,
            "category": category,
            "location": loc,
            "job_type": job_type,
            "experience_level": tier["level"],
            "min_experience_years": exp_years,
            "required_skills": ", ".join(req_skills),
            "preferred_skills": ", ".join(pref_skills),
            "salary_min": salary_min,
            "salary_max": salary_max,
            "currency": "USD",
            "job_description": desc_full,
            "posted_date": posted_date
        })

    df = pd.DataFrame(jobs)
    df.to_csv(output_path, index=False)
    print(f"[OK] Generated {len(df)} jobs at: {output_path}")

    # Generate benchmark candidate profiles for testing and recommendations
    candidate_profiles = [
        {
            "candidate_id": "CAND_001",
            "name": "Aarav Sharma",
            "target_role": "Machine Learning Engineer",
            "experience_years": 2,
            "skills": ["Python", "PyTorch", "Scikit-Learn", "SQL", "Pandas", "Docker", "Git"],
            "preferred_job_type": "Remote",
            "preferred_location": "Bangalore, India",
            "resume_summary": "Junior Machine Learning Engineer with 2 years of experience building predictive models, NLP pipelines, and data transformations. Experienced in Python, PyTorch, Scikit-Learn, and SQL."
        },
        {
            "candidate_id": "CAND_002",
            "name": "Priya Patel",
            "target_role": "Full Stack Developer",
            "experience_years": 4,
            "skills": ["JavaScript", "TypeScript", "React", "Node.js", "PostgreSQL", "Docker", "REST APIs", "Git"],
            "preferred_job_type": "Hybrid",
            "preferred_location": "San Francisco, CA",
            "resume_summary": "Full Stack Engineer with 4 years building scalable web applications. Proficient in React, TypeScript, Node.js, and PostgreSQL with a strong passion for clean architecture."
        },
        {
            "candidate_id": "CAND_003",
            "name": "Rohan Verma",
            "target_role": "DevOps Engineer",
            "experience_years": 5,
            "skills": ["Docker", "Kubernetes", "Terraform", "AWS", "CI/CD", "Linux", "GitHub Actions", "Prometheus"],
            "preferred_job_type": "Full-time",
            "preferred_location": "Seattle, WA",
            "resume_summary": "Senior DevOps Engineer with 5 years managing cloud deployments, Terraform infrastructure, and high-availability Kubernetes clusters on AWS."
        },
        {
            "candidate_id": "CAND_004",
            "name": "Ananya Iyer",
            "target_role": "Data Engineer",
            "experience_years": 1,
            "skills": ["Python", "SQL", "PostgreSQL", "Apache Spark", "Git"],
            "preferred_job_type": "Remote",
            "preferred_location": "Remote - Global",
            "resume_summary": "Aspiring Data Engineer with 1 year hands-on experience developing ETL pipelines, writing optimized SQL queries, and processing datasets using Python and Apache Spark."
        }
    ]

    candidate_path = "data/raw/candidate_profiles.json"
    with open(candidate_path, "w", encoding="utf-8") as f:
        json.dump(candidate_profiles, f, indent=2)
    print(f"[OK] Generated {len(candidate_profiles)} candidate profiles at: {candidate_path}")

    return df

if __name__ == "__main__":
    generate_job_dataset()
