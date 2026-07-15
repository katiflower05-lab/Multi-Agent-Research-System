# agent_core.py
"""The heart of the agent system - 3 agents working together"""

import requests
from config import NVIDIA_API_KEY, API_URL, MODEL
from tools import SearchTools, AnalysisTools, ReportTools

search_tools = SearchTools()
analysis_tools = AnalysisTools()
report_tools = ReportTools()


# =============================================
# BASE AGENT CLASS
# =============================================
class BaseAgent:
    """Every agent inherits from this base class"""

    def __init__(self, name: str, role: str):
        self.name = name
        self.role = role
        self.memory = []
        self.thoughts = []
        self.task_count = 0

    def think(self, prompt: str) -> str:
        """The agent 'thinks' using the NVIDIA API"""
        self.task_count += 1

        messages = [
            {"role": "system", "content": f"You are {self.name}. Your role: {self.role}. Think step by step."},
            {"role": "user", "content": prompt}
        ]

        headers = {
            "Authorization": f"Bearer {NVIDIA_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": MODEL,
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 500
        }

        try:
            response = requests.post(API_URL, headers=headers, json=payload, timeout=30)

            if response.status_code == 404:
                return (
                    "Error: 404 from NVIDIA API. This usually means either (a) the model "
                    f"'{MODEL}' is no longer valid, or (b) your NVIDIA org is missing the "
                    "'Public API Endpoints' permission (a known account-level issue where "
                    "/v1/models works but /v1/chat/completions 404s regardless of model). "
                    "Run diagnose_nvidia_api.py to tell which one it is."
                )

            response.raise_for_status()
            result = response.json()['choices'][0]['message']['content']

            self.thoughts.append({
                "task": self.task_count,
                "prompt": prompt[:100] + "...",
                "response": result[:200] + "..."
            })

            return result

        except requests.exceptions.Timeout:
            return "Error: API request timed out. Check your internet."
        except requests.exceptions.RequestException as e:
            return f"Error: {str(e)}"
        except KeyError:
            return "Error: Unexpected response shape from API. Check response.json() manually."

    def remember(self, info: str):
        """Store information in agent's memory"""
        self.memory.append(info)
        print(f"{self.name} remembered: {info[:50]}...")


# =============================================
# AGENT 1: The Researcher (Searcher)
# =============================================
class SearcherAgent(BaseAgent):
    """Specialized in finding and gathering information"""

    def __init__(self):
        super().__init__(
            name="Dr. Researcher",
            role="Expert at searching and gathering information from multiple sources"
        )

    def research(self, topic: str) -> dict:
        print(f"\n{self.name} is investigating: {topic}")
        print("-" * 40)

        print("Planning search strategy...")
        thought = self.think(f"""
        Topic: '{topic}'

        Break this topic into 3 sub-topics to search for.
        IMPORTANT: Each sub-topic must include the full original topic context
        (not just a bare acronym or fragment), so the search stays unambiguous.
        For example, if the topic is 'what is LLM', write 'LLM large language model
        definition' rather than just 'LLM definition' or 'full form of LLM'.

        Format your response as:
        1. [First sub-topic]
        2. [Second sub-topic]
        3. [Third sub-topic]
        """)
        print(f"Strategy: {thought[:100]}...")

        results = {}
        lines = thought.split('\n')
        sub_topics = []

        for line in lines:
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                clean = line
                for prefix in ['1.', '2.', '3.', '-', '•']:
                    clean = clean.replace(prefix, '').strip()
                sub_topics.append(clean)

        if not sub_topics:
            sub_topics = [topic, f"{topic} applications", f"{topic} future"]

        print(f"\nSearching {len(sub_topics)} sub-topics...")
        for i, sub in enumerate(sub_topics[:3], 1):
            search_query = sub if topic.lower() in sub.lower() else f"{topic} {sub}"
            print(f"  - Searching: '{search_query}'")
            result = search_tools.search(search_query)
            results[f"search_{i}"] = {
                "query": search_query,
                "result": result
            }
            self.remember(f"Searched '{search_query}': {result[:50]}...")

        print("\nCreating summary...")
        all_results = " ".join([r['result'] for r in results.values()])
        summary = self.think(f"""
        Based on these search results:
        {all_results}

        Provide a concise summary (3-4 sentences) of what you found.
        """)

        results['summary'] = summary
        print(f"Summary created: {summary[:100]}...")

        return results


# =============================================
# AGENT 2: The Analyzer
# =============================================
class AnalyzerAgent(BaseAgent):
    """Specialized in analyzing information and finding patterns"""

    def __init__(self):
        super().__init__(
            name="Dr. Analyst",
            role="Expert at analyzing data, finding patterns and contradictions"
        )

    def analyze(self, research_data: dict) -> dict:
        print(f"\n{self.name} is analyzing the data...")
        print("-" * 40)

        analysis_result = {}

        print("Extracting facts...")
        all_text = " ".join([v['result'] if isinstance(v, dict) else v for v in research_data.values() if isinstance(v, (str, dict))])
        facts = analysis_tools.extract_facts(all_text)
        analysis_result['facts'] = facts
        print(f"  - Found {len(facts)} facts")

        print("Checking for contradictions...")
        if len(facts) >= 2:
            contradictions = []
            for i in range(len(facts) - 1):
                for j in range(i + 1, len(facts)):
                    contradiction = analysis_tools.find_contradictions(facts[i], facts[j])
                    if "CONTRADICTION" in contradiction:
                        contradictions.append(contradiction)

            if contradictions:
                analysis_result['contradictions'] = contradictions
                print(f"  - Found {len(contradictions)} contradictions")
            else:
                analysis_result['contradictions'] = "No contradictions found"
                print("  - No contradictions found")
        else:
            analysis_result['contradictions'] = "Not enough data to check contradictions"

        print("Generating insights...")
        deep_thought = self.think(f"""
        Given these facts from research:
        {facts}

        Provide 3 key insights or patterns you observe.
        Format as:
        1. [Insight 1]
        2. [Insight 2]
        3. [Insight 3]
        """)
        analysis_result['insights'] = deep_thought
        print("Insights generated")

        self.remember(f"Analysis complete: {len(facts)} facts, {len(analysis_result.get('contradictions', []))} contradictions")

        return analysis_result


# =============================================
# AGENT 3: The Writer
# =============================================
class WriterAgent(BaseAgent):
    """Specialized in creating professional reports"""

    def __init__(self):
        super().__init__(
            name="Dr. Writer",
            role="Expert at creating comprehensive, well-structured reports"
        )

    def write_report(self, topic: str, research: dict, analysis: dict) -> str:
        print(f"\n{self.name} is writing the report...")
        print("-" * 40)

        print("Creating report structure...")
        report_tools.create_template(topic)

        print("Writing Executive Summary...")
        summary = self.think(f"""
        Research findings:
        {research.get('summary', 'N/A')}

        Write a professional Executive Summary (2 paragraphs) for a research report.
        """)

        print("Writing Key Findings...")
        findings = self.think(f"""
        Research data:
        {research}

        List the top 5 key findings in bullet points.
        Format:
        • Finding 1
        • Finding 2
        etc.
        """)

        print("Writing Analysis section...")
        analysis_text = self.think(f"""
        Analysis results:
        {analysis}

        Write a detailed Analysis section (3 paragraphs) explaining the patterns and insights.
        """)

        print("Writing Conclusions...")
        conclusions = self.think(f"""
        Topic: {topic}
        Research: {research.get('summary', 'N/A')}
        Analysis: {analysis.get('insights', 'N/A')}

        Write Conclusions and Recommendations (2 paragraphs).
        """)

        print("Compiling final report...")
        report = f"""
{'='*70}
RESEARCH REPORT: {topic.upper()}
{'='*70}
Date: {__import__('datetime').datetime.now().strftime("%Y-%m-%d %H:%M")}
Generated by: Multi-Agent Research System

{'='*70}
1. EXECUTIVE SUMMARY
{'='*70}
{summary}

{'='*70}
2. KEY FINDINGS
{'='*70}
{findings}

{'='*70}
3. DEEP ANALYSIS
{'='*70}
{analysis_text}

{'='*70}
4. CONCLUSIONS & RECOMMENDATIONS
{'='*70}
{conclusions}

{'='*70}
5. SOURCES
{'='*70}
Search queries used:
{chr(10).join(['  - ' + v['query'] for v in research.values() if isinstance(v, dict) and 'query' in v])}

{'='*70}
REPORT END
{'='*70}
"""

        print("Polishing final report...")
        polished = self.think(f"""
        Polish this report for clarity and professionalism.
        Fix any formatting issues.

        REPORT:
        {report}
        """)

        self.remember(f"Wrote report on '{topic}'")
        print("Report complete!")

        return polished


# =============================================
# AGENT 4: The Coder
# =============================================
class CoderAgent(BaseAgent):
    """Specialized in writing short, self-contained demo code related to the topic"""

    def __init__(self):
        super().__init__(
            name="Dr. Coder",
            role="Expert software engineer who writes clean, safe, self-contained Python code"
        )

    def write_code(self, topic: str, research: dict, analysis: dict) -> dict:
        print(f"\n{self.name} is writing demo code...")
        print("-" * 40)

        print("Designing a code demo for this topic...")
        code_response = self.think(f"""
        Topic: '{topic}'
        Research summary: {research.get('summary', 'N/A')}
        Key insights: {analysis.get('insights', 'N/A')}

        Write a short, self-contained Python script (under 40 lines) that
        demonstrates or explores this topic in a practical way - for example
        a small simulation, calculation, or proof-of-concept.

        STRICT RULES:
        - Use ONLY the Python standard library (no pip installs, no imports
          beyond what's built into Python).
        - Do NOT access the network or the internet.
        - Do NOT read or write any files.
        - Do NOT use subprocess, os.system, eval, exec, or similar.
        - The script must run to completion on its own with no user input
          and print some readable output to the console.

        Respond with ONLY the Python code in a single fenced code block,
        no explanation before or after.
        """)

        code = self._extract_code(code_response)
        print("Code draft ready (awaiting user confirmation to run)")

        self.remember(f"Generated demo code for topic '{topic}'")
        print("Coder complete!")

        return {"code": code, "raw_response": code_response}

    @staticmethod
    def _extract_code(text: str) -> str:
        """Pull the code out of a ```python ... ``` fenced block, if present."""
        import re
        match = re.search(r"```(?:python)?\s*(.*?)```", text, re.DOTALL)
        if match:
            return match.group(1).strip()
        return text.strip()