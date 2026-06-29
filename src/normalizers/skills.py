"""
Skill normalization and canonical taxonomy mapping module.
"""

from typing import Optional

SKILL_TAXONOMY = {
    "js": "JavaScript", "javascript": "JavaScript", "ecmascript": "JavaScript",
    "ts": "TypeScript", "typescript": "TypeScript",
    "py": "Python", "python": "Python", "python3": "Python",
    "react": "React", "reactjs": "React", "react.js": "React",
    "react native": "React Native", "react-native": "React Native",
    "node": "Node.js", "nodejs": "Node.js", "node.js": "Node.js",
    "vue": "Vue.js", "vuejs": "Vue.js", "vue.js": "Vue.js",
    "angular": "Angular", "angularjs": "Angular",
    "cpp": "C++", "c++": "C++",
    "c#": "C#", "csharp": "C#",
    "aws": "Amazon Web Services", "amazon web services": "Amazon Web Services",
    "gcp": "Google Cloud Platform", "google cloud": "Google Cloud Platform",
    "k8s": "Kubernetes", "kubernetes": "Kubernetes",
    "docker": "Docker",
    "sql": "SQL", "postgres": "PostgreSQL", "postgresql": "PostgreSQL", "mysql": "MySQL",
    "graphql": "GraphQL", "rest": "REST APIs", "rest api": "REST APIs"
}

def normalize_skill(skill_name: Optional[str]) -> str:
    """
    Normalizes raw skill strings to canonical skill taxonomy.
    Example: 'ReactJS' -> 'React', 'py' -> 'Python'
    """
    if not skill_name or not isinstance(skill_name, str):
        return "Unknown"
        
    cleaned = skill_name.strip().lower()
    if not cleaned:
        return "Unknown"
        
    return SKILL_TAXONOMY.get(cleaned, skill_name.strip().title())
