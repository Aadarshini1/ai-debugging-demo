import re


def predict_language_and_error(code: str) -> dict:
    """Provide a lightweight language hint without loading a serialized model.

    Error diagnosis is delegated to the LLM; this heuristic intentionally does
    not claim to predict a specific error type.
    """
    text = code or ""
    if re.search(r"\b(def|print\s*\(|elif|import\s+\w+)\b", text):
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
