"""
Candidate Profile and Resume Parser for AI Job Recommendation.
Extracts canonical skills, experience years, target roles, and work preferences
from candidate text, resumes, or structured profile inputs.
"""

import re
import json
import os
from typing import List, Dict, Any, Tuple, Optional
from src.data_processing import SKILL_ALIASES, CANONICAL_SKILLS, normalize_skill

class ResumeParser:
    def __init__(self, taxonomy_path: str = "data/processed/skills_taxonomy.json"):
        self.taxonomy_path = taxonomy_path
        self.canonical_skills = CANONICAL_SKILLS
        self.aliases = SKILL_ALIASES
        self._load_taxonomy()

    def _load_taxonomy(self):
        if os.path.exists(self.taxonomy_path):
            try:
                with open(self.taxonomy_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.canonical_skills = data.get("canonical_skills", CANONICAL_SKILLS)
                    self.aliases.update(data.get("alias_mappings", {}))
            except Exception as e:
                print(f"[Warning] Could not load taxonomy from {self.taxonomy_path}: {e}")

    def extract_skills_from_text(self, text: str) -> List[str]:
        """
        Extract technical and professional skills from free-form text
        using keyword boundary matching and synonym normalization.
        """
        if not text:
            return []

        cleaned_text = " " + text.lower() + " "
        # Handle special tech terms with characters
        token_map = {
            "c++": "cpp_token",
            "c#": "csharp_token",
            ".net": "dotnet_token",
            "ci/cd": "cicd_token"
        }
        for orig, placeholder in token_map.items():
            pattern = r"(?<!\w)" + re.escape(orig) + r"(?!\w)"
            cleaned_text = re.sub(pattern, f" {placeholder} ", cleaned_text)

        # Standardize punctuation to spaces
        cleaned_text = re.sub(r"[^a-zA-Z0-9_\s]", " ", cleaned_text)
        for orig, placeholder in token_map.items():
            cleaned_text = cleaned_text.replace(placeholder, orig)

        matched_skills = set()

        # Check aliases first (longer phrases first to avoid partial substring clashes)
        sorted_aliases = sorted(self.aliases.keys(), key=lambda x: len(x), reverse=True)
        for alias in sorted_aliases:
            alias_escaped = re.escape(alias)
            # Use word boundary search
            pattern = rf"(?<!\w){alias_escaped}(?!\w)"
            if re.search(pattern, cleaned_text):
                canonical = self.aliases[alias]
                matched_skills.add(canonical)

        # Also check canonical skills directly
        for skill in self.canonical_skills:
            skill_lower = skill.lower()
            pattern = rf"(?<!\w){re.escape(skill_lower)}(?!\w)"
            if re.search(pattern, cleaned_text):
                matched_skills.add(skill)

        return sorted(list(matched_skills))

    def extract_experience_years(self, text: str) -> int:
        """
        Extract the number of years of experience from resume text.
        Looks for patterns like '5+ years', '3 yrs of experience', 'over 4 years', etc.
        """
        if not text:
            return 0

        patterns = [
            r"(?:over|more than|approximately)?\s*(\d{1,2})\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)",
            r"experience\s*:\s*(\d{1,2})\+?\s*(?:years?|yrs?)",
            r"(\d{1,2})\+?\s*(?:years?|yrs?)\s+(?:working|industry|professional)?\s*experience"
        ]

        found_years = []
        for pat in patterns:
            matches = re.finditer(pat, text, re.IGNORECASE)
            for m in matches:
                try:
                    yrs = int(m.group(1))
                    if 0 <= yrs <= 40:
                        found_years.append(yrs)
                except (ValueError, IndexError):
                    pass

        if found_years:
            # Return max detected reasonable experience years
            return max(found_years)
        return 0

    def extract_text_from_file(self, file_bytes_or_stream, filename: str = "") -> str:
        """
        Extract plain text from uploaded PDF or TXT files.
        """
        if not file_bytes_or_stream:
            return ""

        filename_lower = filename.lower()
        if filename_lower.endswith(".pdf") or hasattr(file_bytes_or_stream, "read"):
            try:
                import pypdf
                reader = pypdf.PdfReader(file_bytes_or_stream)
                text_parts = []
                for page in reader.pages:
                    t = page.extract_text()
                    if t:
                        text_parts.append(t)
                return "\n".join(text_parts)
            except Exception as e:
                # If PDF reading fails, attempt fallback string decoding
                try:
                    if isinstance(file_bytes_or_stream, bytes):
                        return file_bytes_or_stream.decode("utf-8", errors="ignore")
                except Exception:
                    pass
                print(f"[Warning] Could not extract PDF text: {e}")
                return ""

        if isinstance(file_bytes_or_stream, bytes):
            return file_bytes_or_stream.decode("utf-8", errors="ignore")
        elif hasattr(file_bytes_or_stream, "getvalue"):
            return file_bytes_or_stream.getvalue().decode("utf-8", errors="ignore")
        return str(file_bytes_or_stream)

    def parse_profile(
        self,
        resume_text: str = "",
        manual_skills: Optional[List[str]] = None,
        experience_years: Optional[int] = None,
        target_role: str = "",
        preferred_job_type: str = "Any",
        preferred_location: str = "Any"
    ) -> Dict[str, Any]:
        """
        Combine free-form resume text with manual candidate inputs to form a complete profile.
        """
        extracted_skills = self.extract_skills_from_text(resume_text) if resume_text else []
        normalized_manual_skills = [normalize_skill(s) for s in (manual_skills or [])]

        combined_skills = sorted(list(set(extracted_skills + normalized_manual_skills)))

        if experience_years is None:
            detected_exp = self.extract_experience_years(resume_text) if resume_text else 0
            final_exp = detected_exp
        else:
            final_exp = max(0, int(experience_years))

        return {
            "skills": combined_skills,
            "experience_years": final_exp,
            "target_role": target_role.strip(),
            "preferred_job_type": preferred_job_type,
            "preferred_location": preferred_location,
            "raw_text": resume_text
        }

