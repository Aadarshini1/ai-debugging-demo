import ast
import json
import logging
from llm.llm_client import query_llm
from models.prompt_log_model import log_prompt_chain

logger = logging.getLogger(__name__)


def run_prompt_chain(code: str, ml_result: dict, user_id=None) -> dict:
    context = {
        "code": code,
        "language": ml_result.get("language", "Unknown"),
        "error_type": ml_result.get("error_type", "Unknown"),
    }

    # Python syntax validation is deterministic. Never ask an LLM to diagnose
    # valid Python syntax, because it can hallucinate errors such as missing colons.
    if context["language"] == "Python":
        try:
            ast.parse(code)
            parsed_diagnosis = []
            fix = f"```python\n{code}\n```"
            explanation = (
                "No Python syntax errors were found. The original code is preserved. "
                "This check does not execute the code, so runtime behavior still depends on its inputs."
            )
            response_chain = {
                "diagnosis": "[]",
                "diagnosis_json": parsed_diagnosis,
                "fix": fix,
                "explanation": explanation,
            }
            if user_id:
                try:
                    log_prompt_chain(user_id=user_id, context=context, prompts=[], responses=response_chain)
                except Exception:
                    logger.warning("Prompt-chain logging failed", exc_info=True)
            return response_chain
        except SyntaxError as syntax_error:
            # Provide the parser's concrete error instead of a speculative LLM diagnosis.
            parsed_diagnosis = [{
                "line": syntax_error.lineno or 1,
                "type": "SyntaxError",
                "message": syntax_error.msg,
            }]
            fix = f"```python\n{code}\n```"
            explanation = (
                f"Python's syntax parser found an issue on line {syntax_error.lineno or 1}: "
                f"{syntax_error.msg}. The code is preserved because an automatic correction "
                "could change its intended behavior."
            )
            response_chain = {
                "diagnosis": json.dumps(parsed_diagnosis),
                "diagnosis_json": parsed_diagnosis,
                "fix": fix,
                "explanation": explanation,
            }
            if user_id:
                try:
                    log_prompt_chain(user_id=user_id, context=context, prompts=[], responses=response_chain)
                except Exception:
                    logger.warning("Prompt-chain logging failed", exc_info=True)
            return response_chain

    prompt_1 = (
        "You are a careful code reviewer. Analyze this code in " + context["language"] + ".\n"
        "Only report genuine, demonstrable bugs, syntax errors, or runtime errors. Do not invent issues.\n"
        "If the code appears correct, return an empty JSON array. Return ONLY a JSON array, each item having "
        "line (integer), type (string), and message (string).\n\nCode:\n" + code
    )
    try:
        diagnosis_raw = query_llm(prompt_1)
        start, end = diagnosis_raw.find("["), diagnosis_raw.rfind("]")
        parsed_diagnosis = json.loads(diagnosis_raw[start:end + 1]) if start >= 0 and end >= start else []
        if not isinstance(parsed_diagnosis, list):
            parsed_diagnosis = []
    except Exception:
        parsed_diagnosis = []
        diagnosis_raw = "[]"
        logger.warning("Diagnosis response could not be parsed", exc_info=True)

    if not parsed_diagnosis:
        lang_tag = context["language"].lower() if context["language"] != "Unknown" else ""
        fix = f"```{lang_tag}\n{code}\n```"
        explanation = "No clear errors were identified. The original code is preserved; please verify its behavior with your expected inputs."
    else:
        prompt_2 = (
            "Fix only the genuine issues listed below in the original code. Keep names, structure, and unrelated lines unchanged. "
            "Return the complete corrected code in one fenced code block and no commentary.\n\nOriginal code:\n"
            + code + "\n\nDiagnosis JSON:\n" + json.dumps(parsed_diagnosis, indent=2)
        )
        try:
            fix = query_llm(prompt_2)
        except Exception:
            lang_tag = context["language"].lower() if context["language"] != "Unknown" else ""
            fix = f"```{lang_tag}\n{code}\n```"
            logger.error("Fix request failed", exc_info=True)
        prompt_3 = (
            "Explain briefly, in beginner-friendly language, each correction made. Do not repeat the code. "
            "If no correction is visible, say so.\n\nOriginal code:\n" + code + "\n\nProposed corrected code:\n" + fix
        )
        try:
            explanation = query_llm(prompt_3)
        except Exception:
            explanation = "The explanation service did not respond. Review the corrected code and diagnosis above."
            logger.error("Explanation request failed", exc_info=True)

    response_chain = {"diagnosis": json.dumps(parsed_diagnosis), "diagnosis_json": parsed_diagnosis, "fix": fix, "explanation": explanation}
    if user_id:
        try:
            log_prompt_chain(user_id=user_id, context=context, prompts=[prompt_1], responses=response_chain)
        except Exception:
            logger.warning("Prompt-chain logging failed", exc_info=True)
    return response_chain
