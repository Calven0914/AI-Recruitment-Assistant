import re
import uuid


QUESTION_BANK = {
    "Coding": "Implement a function that finds the first non-repeating character in a string. Explain the time and space complexity.",
    "Backend": "How would you design a reliable FastAPI service for processing resume uploads at scale?",
    "Database": "How would you model resumes, job requirements, and skill matches in PostgreSQL?",
    "System Design": "Design a document question-answering service that supports many concurrent users.",
    "Cloud": "How would you deploy this service on AWS and keep uploaded documents secure?",
    "DevOps": "What should a production Kubernetes deployment include for safe rollouts and observability?",
    "AI / LLM": "Explain how retrieval-augmented generation reduces hallucinations in an interview assistant.",
    "Behavioral": "Tell me about a time you had to learn an unfamiliar technology quickly.",
}


def generate(job_id: str, job_text: str, categories: list[str] | None, count: int) -> list[dict]:
    requested = categories or list(QUESTION_BANK)
    text = job_text.lower()
    relevant = [category for category in requested if category in QUESTION_BANK and (not categories or category.lower() in text or category in requested)]
    relevant = relevant or list(QUESTION_BANK)
    questions = []
    for index in range(count):
        category = relevant[index % len(relevant)]
        questions.append({"id": str(uuid.uuid4()), "job_id": job_id, "category": category, "question": QUESTION_BANK[category]})
    return questions


def evaluate(question: str, answer: str) -> tuple[int, list[str], list[str], str]:
    words = re.findall(r"[a-zA-Z]+", answer.lower())
    score = min(10, max(1, 3 + len(words) // 25))
    strengths = ["You attempted the question with a clear point of view."]
    improvements = []
    if len(words) < 30:
        improvements.append("Add a concrete example and explain your trade-offs.")
    if "complexity" in question.lower() and not any(term in answer.lower() for term in ("o(n)", "time", "space")):
        improvements.append("State the time and space complexity explicitly.")
    if not improvements:
        improvements.append("Connect the answer to a measurable project outcome.")
    return score, strengths, improvements, f"Score: {score}/10. Your answer is a useful starting point; deepen it with evidence and trade-offs."
