import random
import joblib
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report

from skill_utils import normalize

random.seed(42)

ROLE_SKILLS = {
    "Python Developer": [
        "python", "flask", "django", "fastapi", "sql", "git", "api", "oop",
        "postgresql", "pytest", "docker", "rest", "sqlalchemy", "sqlite", "mysql",
        "backend", "json", "linux"],
    "Web Developer": [
        "html", "css", "javascript", "react", "nodejs", "bootstrap", "git", "api",
        "mongodb", "php", "typescript", "responsive", "angular", "vue", "jquery",
        "express", "tailwind", "wordpress", "frontend"],
    "Data Analyst": [
        "excel", "sql", "python", "pandas", "numpy", "tableau", "power bi",
        "statistics", "visualization", "matplotlib", "mysql", "dashboard", "seaborn",
        "reporting", "etl", "google sheets", "data cleaning"],
    "AI/ML Engineer": [
        "python", "machine learning", "deep learning", "tensorflow", "pytorch",
        "scikit learn", "pandas", "numpy", "nlp", "statistics", "opencv", "neural",
        "keras", "llm", "computer vision", "transformers", "jupyter", "data science"],
    "Software Tester (QA)": [
        "testing", "selenium", "manual testing", "automation", "jira", "test cases",
        "postman", "sql", "bug", "junit", "api testing", "agile", "testng", "cypress",
        "regression", "test plan"],
    "Cloud / DevOps Engineer": [
        "aws", "azure", "docker", "kubernetes", "linux", "git", "jenkins", "ci cd",
        "terraform", "ansible", "bash", "cloud", "gcp", "github actions",
        "monitoring", "networking", "shell"],
    "Java / .NET Developer": [
        "java", "csharp", "dotnet", "vbnet", "spring", "hibernate", "sql", "oop",
        "git", "maven", "asp", "android", "kotlin", "microservices", "jdbc",
        "visual studio", "mysql", "windows forms"],
}

ALL_SKILLS = sorted({s for skills in ROLE_SKILLS.values() for s in skills})


def make_sample(role):
    own = random.sample(ROLE_SKILLS[role], random.randint(4, 8))
    others = [s for r, sk in ROLE_SKILLS.items() if r != role for s in sk]
    noise = random.sample(others, random.randint(1, 4))
    skills = own + noise
    random.shuffle(skills)
    return " ".join(skills)


X, y = [], []
for role in ROLE_SKILLS:
    for _ in range(400):
        X.append(make_sample(role))
        y.append(role)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

model = make_pipeline(
    CountVectorizer(vocabulary=ALL_SKILLS, ngram_range=(1, 2), binary=True),
    LogisticRegression(max_iter=1000),
)
model.fit(X_train, y_train)

print(classification_report(y_test, model.predict(X_test)))
joblib.dump(model, "role_model.joblib")
print("Model saved as role_model.joblib")
