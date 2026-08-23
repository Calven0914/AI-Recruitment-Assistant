import re
from collections import defaultdict

SKILL_CATALOG: dict[str, tuple[str, ...]] = {
    "Programming": ("python", "golang", "go", "java", "javascript", "typescript", "c++"),
    "AI / LLM": ("llm", "langchain", "langgraph", "rag", "embeddings", "transformers"),
    "Cloud": ("aws", "azure", "gcp", "s3", "eks", "rds"),
    "DevOps": ("docker", "kubernetes", "k8s", "ci/cd", "github actions", "terraform"),
    "Database": ("postgresql", "postgres", "mysql", "oracle", "redis", "sql"),
    "System Design": ("distributed systems", "system design", "microservices", "concurrency", "scalability"),
    "Soft Skills": ("communication", "leadership", "collaboration", "problem solving"),
}


def _contains(text: str, term: str) -> bool:
    return bool(re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", text.lower()))


def extract_skills(text: str) -> tuple[list[str], dict[str, list[str]]]:
    found: list[str] = []
    categories: dict[str, list[str]] = defaultdict(list)
    for category, terms in SKILL_CATALOG.items():
        for term in terms:
            if _contains(text, term):
                display = "Go" if term == "go" else term.title() if term != "ci/cd" else "CI/CD"
                if display not in found:
                    found.append(display)
                    categories[category].append(display)
    return found, dict(categories)


def compare(resume_text: str, job_text: str) -> tuple[int, list[dict], list[str], list[str]]:
    resume_skills, _ = extract_skills(resume_text)
    job_skills, job_categories = extract_skills(job_text)
    resume_lower = resume_text.lower()
    matches = []
    strengths, gaps = [], []
    for skill in job_skills:
        status = "strong" if _contains(resume_lower, skill.lower()) else "missing"
        if status == "missing" and skill.lower() in {"aws", "distributed systems", "system design"}:
            status = "basic" if any(word in resume_lower for word in skill.lower().split()) else "missing"
        category = next((c for c, values in job_categories.items() if skill in values), "Other")
        matches.append({"skill": skill, "status": status, "category": category})
        (strengths if status == "strong" else gaps).append(skill)
    score = round(sum(100 if m["status"] == "strong" else 50 if m["status"] == "basic" else 0 for m in matches) / len(matches)) if matches else 0
    return score, matches, strengths, gaps
