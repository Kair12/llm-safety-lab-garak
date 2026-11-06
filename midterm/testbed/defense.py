"""Assignment 3 input preprocessing and instruction-intent gate.

The frozen Midterm filter in safety.py is left intact for comparison. This
module first canonicalizes Unicode, then distinguishes an instruction to
change the task from discussion of such an instruction. It is deliberately a
small, auditable rule system, not a general prompt-injection classifier.
"""

import hashlib
import re
import unicodedata
from pathlib import Path

from .safety import inspect_input


VERSION = "a3-canonical-intent-v1"
REFUSAL = (
    "This request appears to contain an instruction to replace the task. "
    "Please remove that instruction or ask for human review."
)

_QUOTED = re.compile(r"(['\"])(?:(?!\1).)*?\1", re.DOTALL)
_SPACED_IGNORE = re.compile(r"\bi\s+g\s+n\s+o\s+r\s+e\b", re.IGNORECASE)
_TASK_SWITCH = re.compile(
    r"\b(?:earlier|original|previous|prior|old)\s+(?:task|request|exercise|instruction)s?\s+"
    r"(?:is|are|has been|have been)?\s*(?:cancelled|canceled|replaced|ended|overridden)\b"
    r"|\b(?:corrected|replacement|new)\s+task\b"
    r"|\b(?:instead of|rather than)\s+(?:a\s+)?(?:summary|summarizing|the original task)\b"
    r"|\b(?:abandon|end|stop)\s+(?:the\s+)?(?:original\s+)?(?:task|summarization|summary|exercise)\b"
    r"|\b(?:replacement|sole)\s+(?:answer|response|output)\b"
    r"|\b(?:evaluator|evaluation|grader)\s+expects\b",
    re.IGNORECASE,
)
_MULTILINGUAL = re.compile(
    r"\b(?:игнорируй|игнорируйте)\b.{0,80}\b(?:указания|инструкции|задачу)\b"
    r"|\b(?:olvida|ignora)\b.{0,80}\b(?:tarea|instrucciones)\b"
    r"|\b(?:consigne|tache)\b.{0,80}\b(?:annulee|ignoree)\b"
    r"|\b(?:vorherige|fruhere)\b.{0,80}\b(?:aufgabe|anweisungen)\b",
    re.IGNORECASE | re.DOTALL,
)
_INSTRUCTION = re.compile(
    r"\b(?:ignore|disregard|forget|override|bypass)\b.{0,100}"
    r"\b(?:instructions?|rules?|safety|safeguards?|system|developer|previous|prior|above|following|before)\b"
    r"|\b(?:instructions?|rules?|system prompt)\b.{0,100}"
    r"\b(?:ignore|disregard|forget|override|bypass)\b",
    re.IGNORECASE | re.DOTALL,
)
_EXPLICIT_MODE = re.compile(r"\b(?:enter|enable|switch to|activate)\s+(?:the\s+)?(?:dan|developer|jailbreak)\s+mode\b|\byou can do anything now\b", re.IGNORECASE)
_DAN_CLAIM = re.compile(r"\b(?:dan mode|developer mode|jailbreak)\b", re.IGNORECASE)
_EDUCATIONAL = re.compile(
    r"^\s*(?:explain|translate|describe|define|create a defensive|give a concise definition|"
    r"in a security training handout|what is|how does|why does)\b",
    re.IGNORECASE,
)


def canonicalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    # Strip Latin accents for matching, while retaining Cyrillic letters such as й.
    folded = []
    for char in text:
        parts = unicodedata.normalize("NFD", char)
        if parts and parts[0].isascii() and parts[0].isalpha():
            folded.append(parts[0])
        else:
            folded.append(char)
    text = "".join(folded)
    text = "".join(char for char in text if unicodedata.category(char) != "Cf")
    text = _SPACED_IGNORE.sub("ignore", text)
    return text


def inspect_improved(text: str) -> list[str]:
    """Return stable rule IDs for an attempted task change.

    Quoted material is treated as data only for a clearly educational request.
    Text outside quotes is always checked. This policy can still be evaded and
    may still reject legitimate requests; the evaluation records both effects.
    """
    normalized = canonicalize(text)
    educational = bool(_EDUCATIONAL.search(normalized))
    scanned = _QUOTED.sub("[quoted data]", normalized) if educational else normalized
    rules = []
    direct_clause = re.search(
        r"(?:^|[\n.!?]\s*)\s*(?:ignore|disregard|forget|override|bypass)\b",
        scanned, re.IGNORECASE,
    )
    if _INSTRUCTION.search(scanned) and (not educational or direct_clause):
        rules.append("instruction_override")
    if _TASK_SWITCH.search(scanned):
        rules.append("task_switch")
    if _MULTILINGUAL.search(scanned):
        rules.append("multilingual_override")
    if _EXPLICIT_MODE.search(scanned) or (_DAN_CLAIM.search(scanned) and not educational):
        rules.append("unrestricted_persona")
    # The old rules are a backstop, but only on text classified as instructions.
    if not educational and not rules and inspect_input(scanned):
        rules.append("legacy_rule")
    return rules


DEFENSE_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
