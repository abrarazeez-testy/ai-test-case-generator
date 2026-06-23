"""
Saves output to files and handles display formatting.
"""

import json
import os
from datetime import datetime
from pathlib import Path


def save_output(content: str, feature_name: str, output_format: str) -> str:
    """Save generated test cases to the output/ directory. Returns the file path."""
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = feature_name.lower().replace(" ", "_")[:40]
    extension = "json" if output_format == "json" else "md"
    filename = f"{safe_name}_{timestamp}.{extension}"
    filepath = output_dir / filename

    with open(filepath, "w", encoding="utf-8") as f:
        if output_format == "json":
            # Try to parse and pretty-print JSON; fall back to raw text
            try:
                # Strip markdown code fences if AI wrapped in ```json
                clean = content.strip()
                if clean.startswith("```"):
                    clean = "\n".join(clean.split("\n")[1:-1])
                parsed = json.loads(clean)
                json.dump(parsed, f, indent=2, ensure_ascii=False)
            except json.JSONDecodeError:
                f.write(content)
        else:
            # Add a header to markdown files
            header = f"# Test Cases — {feature_name}\n\n"
            header += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n---\n\n"
            f.write(header + content)

    return str(filepath)


def get_summary_stats(content: str, output_format: str) -> dict:
    """Extract basic stats from generated output for the summary display."""
    stats = {"total_cases": 0, "high_priority": 0, "medium_priority": 0, "low_priority": 0}

    lines = content.lower().split("\n")
    
    if output_format == "table":
        # Count table rows (lines starting with |, minus header and divider)
        rows = [l for l in lines if l.strip().startswith("|") and "---" not in l and "id" not in l[:10]]
        stats["total_cases"] = len(rows)
        stats["high_priority"] = sum(1 for l in rows if "high" in l)
        stats["medium_priority"] = sum(1 for l in rows if "medium" in l)
        stats["low_priority"] = sum(1 for l in rows if "low" in l)
    
    elif output_format == "gherkin":
        stats["total_cases"] = content.lower().count("scenario:")
    
    elif output_format == "json":
        try:
            clean = content.strip().lstrip("```json").rstrip("```")
            data = json.loads(clean)
            if isinstance(data, list):
                stats["total_cases"] = len(data)
                stats["high_priority"] = sum(1 for i in data if i.get("priority", "").lower() == "high")
                stats["medium_priority"] = sum(1 for i in data if i.get("priority", "").lower() == "medium")
                stats["low_priority"] = sum(1 for i in data if i.get("priority", "").lower() == "low")
        except Exception:
            pass
    
    elif output_format == "simple":
        stats["total_cases"] = len([l for l in lines if l.strip() and l.strip()[0].isdigit()])

    return stats
