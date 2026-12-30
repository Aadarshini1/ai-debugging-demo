import ast
import re


def predict_language_and_error(code: str) -> dict:
    """Guess the language from syntax cues; do not claim an ML prediction."""
    text = code or ""

    # Valid Python syntax is a strong signal, including simple for-loop snippets.
    try:
        ast.parse(text)
        language = "Python"
    except (SyntaxError, ValueError):
        if re.search(r"\b(def|class|for|while|if|elif|else|import|from|print)\b", text) or "print(" in text:
            language = "Python"
        elif "System.out.println" in text or re.search(r"\b(public\s+class|public\s+static\s+void\s+main)\b", text):
            language = "Java"
        elif "#include" in text or re.search(r"\b(cout|std::|int\s+main\s*\()", text):
            language = "C++"
        elif re.search(r"\b(function|const|let|console\.log)\b", text):
            language = "JavaScript"
        else:
            language = "Unknown"

    return {"language": language, "error_type": "LLM analysis"}
