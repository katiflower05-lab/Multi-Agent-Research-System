# main.py
"""Main entry point - runs the multi-agent research system"""

import os
import sys
from datetime import datetime
from agent_core import SearcherAgent, AnalyzerAgent, WriterAgent


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def show_banner():
    banner = """
    ============================================================
      MULTI-AGENT RESEARCH SYSTEM

      3 Agents Working Together:
      Searcher  ->  Analyzer  ->  Writer
    ============================================================
    """
    print(banner)


def research_system(topic: str) -> str:
    clear_screen()
    show_banner()

    print(f"\nRESEARCH TOPIC: {topic.upper()}")
    print("=" * 70)
    print("Starting research pipeline...\n")

    print("PHASE 1: SEARCHING")
    print("-" * 70)
    searcher = SearcherAgent()
    research_data = searcher.research(topic)

    print("\nPHASE 2: ANALYZING")
    print("-" * 70)
    analyzer = AnalyzerAgent()
    analysis_data = analyzer.analyze(research_data)

    print("\nPHASE 3: WRITING REPORT")
    print("-" * 70)
    writer = WriterAgent()
    report = writer.write_report(topic, research_data, analysis_data)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"research_{topic.replace(' ', '_')}_{timestamp}.txt"

    with open(filename, 'w', encoding='utf-8') as f:
        f.write(report)

    print("\n" + "=" * 70)
    print("RESEARCH COMPLETE!")
    print("=" * 70)
    print(f"Report saved to: {filename}")

    word_count = len(report.split())
    print(f"Report length: {word_count} words")

    print("\nAGENT STATISTICS:")
    print(f"  Searcher made {len(searcher.thoughts)} decisions")
    print(f"  Analyzer processed {len(analyzer.thoughts)} insights")
    print(f"  Writer completed the report")
    print(f"  Total memory entries: {len(searcher.memory) + len(analyzer.memory) + len(writer.memory)}")

    print("\nREPORT PREVIEW:")
    print("-" * 70)
    lines = report.split('\n')
    preview_lines = lines[:10]
    print('\n'.join(preview_lines))
    if len(lines) > 10:
        print(f"... (and {len(lines)-10} more lines)")
    print("-" * 70)

    return report


if __name__ == "__main__":
    try:
        print("\n" + "=" * 70)
        topic = input("Enter a research topic (e.g., 'artificial intelligence'): ").strip()

        if not topic:
            topic = "artificial intelligence"
            print(f"Using default topic: {topic}")

        report = research_system(topic)

        print("\nAll done! Check the text file for the full report.")
        print("=" * 70 + "\n")

    except KeyboardInterrupt:
        print("\n\nResearch interrupted by user. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nERROR: {e}")
        print("\nTroubleshooting:")
        print("  1. Run diagnose_nvidia_api.py to check your API key/model")
        print("  2. Make sure you have internet connection")
        print("  3. Check if NVIDIA API is accessible")
        sys.exit(1)
