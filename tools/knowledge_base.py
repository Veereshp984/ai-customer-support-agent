import json
import re
from pathlib import Path


DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "support_policies.json"
)


def search_knowledge_base(query: str) -> dict:
    """
    Search company support policies using keyword relevance.
    """

    if not query or not query.strip():
        return {
            "success": False,
            "error": "Search query cannot be empty."
        }

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            policies = json.load(file)

        query_words = set(re.findall(r"\w+", query.lower()))

        results = []

        for policy in policies:
            searchable_text = " ".join([
                policy["category"],
                policy["title"],
                policy["description"],
                policy["resolution"]
            ]).lower()

            policy_words = set(re.findall(r"\w+", searchable_text))

            matched_words = query_words.intersection(policy_words)

            if matched_words:
                results.append({
                    "policy": policy,
                    "relevance_score": len(matched_words)
                })

        results.sort(
            key=lambda item: item["relevance_score"],
            reverse=True
        )

        return {
            "success": True,
            "query": query,
            "results_found": len(results),
            "results": results[:3]
        }

    except FileNotFoundError:
        return {
            "success": False,
            "error": "Support policy file is missing."
        }

    except (json.JSONDecodeError, KeyError, TypeError) as error:
        return {
            "success": False,
            "error": f"Invalid policy data: {error}"
        }

    except OSError as error:
        return {
            "success": False,
            "error": f"Unable to read policy data: {error}"
        }
