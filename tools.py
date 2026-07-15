# tools.py
"""All tools your agents can use"""

# =============================================
# TOOL 1: Web Search
# =============================================
class SearchTools:
    """Handles all search-related tools"""

    # Small fallback database, used only if live search fails
    _mock_database = {
        "python": "Python is a programming language. Latest version: 3.12. Used for AI, web, data science.",
        "ai": "Artificial Intelligence includes ML, deep learning, NLP. Growing rapidly.",
        "machine learning": "ML uses algorithms to learn from data. Types: supervised, unsupervised, reinforcement.",
        "climate change": "Global temperatures rose 1.2°C. Causes: CO2 emissions, deforestation.",
        "nvidia": "NVIDIA makes GPUs and AI chips. Stock: $450. Market leader in AI hardware.",
        "quantum": "Quantum computing uses qubits. Can solve complex problems faster.",
        "blockchain": "Blockchain = distributed ledger. Used in crypto, supply chain, voting.",
        "robotics": "Robotics combines AI, mechanics, electronics. Used in manufacturing, healthcare.",
    }

    @staticmethod
    def search(query: str) -> str:
        """
        Real web search via DDGS (no API key required).
        Retries with backoff to survive DDGS rate limiting (it throttles
        rapid back-to-back queries). Falls back to a small mock database
        if live search still fails, and returns an explicit 'no data'
        message rather than guessing from unrelated fragments.
        """
        import time

        max_attempts = 3
        for attempt in range(max_attempts):
            try:
                from ddgs import DDGS
                with DDGS() as ddgs:
                    results = list(ddgs.text(query, max_results=3))
                if results:
                    parts = []
                    for r in results:
                        title = r.get("title", "").strip()
                        body = r.get("body", "").strip()
                        if title or body:
                            parts.append(f"[{title}] {body}")
                    if parts:
                        return " | ".join(parts)
                # Empty results (often = rate limited) - back off and retry
                if attempt < max_attempts - 1:
                    time.sleep(2 * (attempt + 1))  # 2s, then 4s
                    continue
            except Exception:
                if attempt < max_attempts - 1:
                    time.sleep(2 * (attempt + 1))
                    continue
                # Live search unavailable after all retries - fall through
                # to the mock database below.

        # 2. Fallback: check the small mock database for a real keyword match only
        query_lower = query.lower().strip()
        for key, value in SearchTools._mock_database.items():
            if key in query_lower or query_lower in key:
                return f"[{key.upper()} - fallback data] {value}"

        # 3. Nothing found anywhere - say so explicitly instead of guessing
        return f"No specific data found for '{query}'. Analysis will rely on general reasoning only."


# =============================================
# TOOL 2: Text Analysis
# =============================================
class AnalysisTools:
    """Analyzes text for facts and contradictions"""

    @staticmethod
    def extract_facts(text: str) -> list:
        """Extract factual statements from text"""
        sentences = text.split(". ")
        facts = []
        for s in sentences:
            if any(word in s for word in ["is", "are", "was", "were", "has", "have", "causes", "leads to"]):
                facts.append(s.strip())
        return facts[:5]

    @staticmethod
    def find_contradictions(text1: str, text2: str) -> str:
        """Check for contradictions between two texts"""
        if "temperature" in text1 and "cold" in text2:
            return "CONTRADICTION: One mentions temperature, other mentions cold"
        elif "increase" in text1 and "decrease" in text2:
            return "CONTRADICTION: One says increase, other says decrease"
        else:
            return "No contradictions found - information is consistent"


# =============================================
# TOOL 3: Report Formatting
# =============================================
class ReportTools:
    """Creates and formats reports"""

    @staticmethod
    def create_template(topic: str) -> str:
        """Create a report structure"""
        from datetime import datetime

        template = f"""
{'='*60}
RESEARCH REPORT: {topic.upper()}
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}
{'='*60}

1. EXECUTIVE SUMMARY
[Summary goes here]

2. KEY FINDINGS
[Findings go here]

3. DEEP ANALYSIS
[Analysis goes here]

4. CONCLUSIONS
[Conclusions go here]

5. SOURCES
[Sources go here]
"""
        return template