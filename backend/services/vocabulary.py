SKILLS = {
    "python": r"\bpython\b",
    "javascript": r"\bjavascript\b",
    "typescript": r"\btypescript\b",
    "react": r"\breact(?:\.?js)?\b",
    "nextjs": r"\bnext\.?js\b",
    "node": r"\bnode(?:\.?js)?\b|\bexpress(?:\.?js)?\b",
    "fastapi": r"\bfastapi\b",
    "flask": r"\bflask\b",
    "postgresql": r"\bpostgres(?:ql)?\b|\bpgvector\b",
    "mongodb": r"\bmongodb\b",
    "mysql": r"\bmysql\b",
    "redis": r"\bredis\b",
    "docker": r"\bdocker\b",
    "aws": r"\baws\b",
    "langchain": r"\blangchain\b",
    "langgraph": r"\blanggraph\b",
    "llm": r"\bllms?\b|large language model",
    "rag": r"\brag\b|retrieval[- ]augmented|hybrid search",
    "nlp": r"\bnlp\b|natural language",
    "agents": r"\bagents?\b|\bagentic\b|multi-agent",
    "websockets": r"\bwebsockets?\b",
    "api": r"\bapis?\b|\brest(?:ful)?\b",
    "graphql": r"\bgraphql\b",
    "golang": r"\bgolang\b",
    "haskell": r"\bhaskell\b",
    "java": r"\bjava\b",
    "tailwind": r"\btailwind\b",
    "voice": r"\bvoice\b|\bspeech\b",
    "backend": r"\bbackends?\b",
}

# what the person is drawn to (also used as tags on startups)
INTERESTS = {
    "ai": r"\bai\b|artificial intelligence|machine learning|\bllms?\b",
    "fintech": r"fintech|payments?|trading|banking",
    "legal": r"\blegal\b|\blaw\b",
    "hiring": r"hiring|interview|recruit",
    "developer-tools": r"developer tools?|devtools?|developer experience",
    "open-source": r"open[- ]source",
    "saas": r"\bsaas\b",
    "ecommerce": r"e-?commerce|marketplace",
    "logistics": r"logistics|supply chain",
    "consumer": r"\bconsumer\b",
    "data": r"\bdata engineering\b|\banalytics\b",
    "infra": r"\binfrastructure\b|\bdevops\b|kubernetes",
}


DISPLAY = {
    "nextjs": "Next.js", "node": "Node.js", "fastapi": "FastAPI", "postgresql": "PostgreSQL",
    "mongodb": "MongoDB", "mysql": "MySQL", "aws": "AWS", "llm": "LLMs", "rag": "RAG",
    "nlp": "NLP", "api": "APIs", "graphql": "GraphQL", "golang": "Go", "ai": "AI",
    "langchain": "LangChain", "langgraph": "LangGraph", "websockets": "WebSockets",
    "typescript": "TypeScript", "javascript": "JavaScript", "python": "Python", "react": "React",
    "redis": "Redis", "docker": "Docker", "flask": "Flask", "haskell": "Haskell", "java": "Java",
    "tailwind": "Tailwind", "agents": "agents", "voice": "voice AI", "backend": "backend",
    "fintech": "fintech", "legal": "legal tech", "hiring": "hiring", "open-source": "open source",
    "developer-tools": "developer tools", "saas": "SaaS", "ecommerce": "e-commerce",
    "logistics": "logistics", "consumer": "consumer apps", "data": "data", "infra": "infrastructure",
}


def show(term):
    return DISPLAY.get(term, term)


def show_list(terms):
    names = [show(t) for t in terms]
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]
