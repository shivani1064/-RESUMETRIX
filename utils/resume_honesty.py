"""
Resume Honesty Check.

Flags vague, unverifiable, or buzzword-stuffed bullets and proposes
tailored STAR-format rewrites for each one. Also produces a "modified
resume" block with every flagged bullet replaced by its rewrite, so
the user can copy an improved version straight out.
"""

import re

# Weak verbs that signal nearby-involvement rather than ownership
WEAK_VERBS = {
    "helped", "assisted", "worked", "involved", "participated",
    "contributed", "supported", "responsible", "handled", "dealt",
    "engaged", "exposed",
}

# Map each weak verb to a stronger replacement
STRONG_VERB_MAP = {
    "helped":        "Drove",
    "assisted":      "Delivered",
    "worked":        "Built",
    "involved":      "Led",
    "participated":  "Delivered",
    "contributed":   "Delivered",
    "supported":     "Enabled",
    "responsible":   "Owned",
    "handled":       "Managed",
    "dealt":         "Resolved",
    "engaged":       "Led",
    "exposed":       "Applied",
}

# Buzzwords that mean nothing on their own
BUZZWORDS = {
    "synergy", "synergies", "leverage", "leveraging", "ecosystem",
    "value-add", "best practices", "results-driven", "results-oriented",
    "detail-oriented", "team player", "go-getter", "self-motivated",
    "hard-working", "passionate", "dynamic", "innovative", "disruptive",
    "thought leader", "rockstar", "ninja", "guru",
    "hit the ground running", "out of the box", "outside the box",
}

# Bullet markers commonly seen in PDF-extracted resumes
BULLET_MARKERS = "•·●◦▪▫■□◆◇★*-—–→"
BULLET_RE = re.compile(rf"^\s*[{re.escape(BULLET_MARKERS)}]\s+")

# Lines that look like section headers — never treat as bullets
SECTION_HEADER_RE = re.compile(
    r"^(summary|objective|profile|education|experience|projects?|skills?|"
    r"certifications?|achievements?|awards?|interests?|languages?|contact|"
    r"professional\s+summary|technical\s+skills|work\s+experience)\s*:?\s*$",
    re.IGNORECASE,
)


def _split_bullets(resume_text: str) -> list[str]:
    """
    Extract genuine bullet items only.

    A line is treated as a NEW bullet only if it starts with a bullet marker
    (•, -, *, →, etc.). Subsequent non-marker lines are merged as continuation
    (wrapped text from PDF extraction). Summary paragraphs, headers, and
    contact info lines are not evaluated.
    """
    bullets: list[str] = []
    current: str | None = None

    for raw in (resume_text or "").splitlines():
        line = raw.strip()
        if not line:
            if current:
                bullets.append(current.strip())
                current = None
            continue

        if BULLET_RE.match(line):
            if current:
                bullets.append(current.strip())
            current = BULLET_RE.sub("", line, count=1).strip()
        elif current is not None:
            # Continuation of the previous bullet (wrapped PDF line)
            current += " " + line
        # else: standalone non-bullet line — skip (summary / header / contact)

    if current:
        bullets.append(current.strip())

    cleaned = []
    for b in bullets:
        if SECTION_HEADER_RE.match(b):
            continue
        if len(b.split()) < 4:
            continue
        if b.isupper() and len(b) < 60:
            continue
        cleaned.append(b)
    return cleaned


def _has_metric(text: str) -> bool:
    return bool(re.search(
        r"\b\d+(\.\d+)?\s?(%|percent|x|k|m|million|billion|users?|customers?|"
        r"requests?|hours?|days?|weeks?|months?|seconds?|ms|gb|tb|mb)\b"
        r"|\$\s?\d|\b\d{2,}\b",
        text, re.IGNORECASE,
    ))


def _starts_with_weak_verb(text: str) -> str | None:
    first_word = text.split()[0].lower().rstrip(",.:;") if text.split() else ""
    return first_word if first_word in WEAK_VERBS else None


def _has_buzzwords(text: str) -> list[str]:
    lower = text.lower()
    return [b for b in BUZZWORDS if re.search(rf"\b{re.escape(b)}\b", lower)]


def _tailored_rewrite(bullet: str) -> str:
    """
    Produce a concrete rewritten version of this specific bullet:
      • swap a leading weak verb for a strong one
      • strip buzzwords
      • if no metric, append a quantification placeholder
    """
    rewritten = bullet.strip()

    # 1) Swap leading weak verb
    weak = _starts_with_weak_verb(rewritten)
    if weak:
        replacement = STRONG_VERB_MAP.get(weak, "Delivered")
        rewritten = re.sub(
            rf"^\s*{re.escape(weak)}\b",
            replacement,
            rewritten,
            count=1,
            flags=re.IGNORECASE,
        )

    # 2) Strip buzzwords
    for buzz in BUZZWORDS:
        rewritten = re.sub(rf"\b{re.escape(buzz)}\b\s*", "", rewritten, flags=re.IGNORECASE)
    rewritten = re.sub(r"\s{2,}", " ", rewritten).strip(" ,;")

    # 3) Append metric placeholder if missing
    if not _has_metric(rewritten):
        rewritten = rewritten.rstrip(".") + ", reducing [metric, e.g. cycle time / cost] by [X%] and impacting [N users/teams]."

    # 4) Capitalize first letter
    if rewritten:
        rewritten = rewritten[0].upper() + rewritten[1:]

    return rewritten


def _build_modified_resume(resume_text: str, rewrite_map: dict[str, str]) -> str:
    """
    Reconstruct the resume with each flagged bullet replaced by its rewrite.

    Walks the original text and substitutes the FIRST line of each bullet with
    its rewritten version. Continuation lines of rewritten bullets are dropped
    so the rewrite reads cleanly.
    """
    lines = (resume_text or "").splitlines()
    out: list[str] = []
    skip_continuation = False
    current_bullet: str | None = None

    for raw in lines:
        stripped = raw.strip()

        if not stripped:
            out.append(raw)
            skip_continuation = False
            current_bullet = None
            continue

        if BULLET_RE.match(stripped):
            # Determine which original-bullet this belongs to
            marker = stripped[: len(stripped) - len(BULLET_RE.sub("", stripped, count=1))]
            content = BULLET_RE.sub("", stripped, count=1).strip()
            current_bullet = content

            # If we have a rewrite, swap whole bullet to a single line
            full_text = content
            # Find the matching key by prefix (rewrite_map keys are the FULL joined bullet)
            match_key = None
            for key in rewrite_map:
                if key.startswith(content[:40]):
                    match_key = key
                    break
            if match_key:
                out.append(f"{marker}{rewrite_map[match_key]}")
                skip_continuation = True
            else:
                out.append(raw)
                skip_continuation = False
        else:
            if skip_continuation:
                # Drop wrapped continuation of a bullet we already rewrote
                continue
            out.append(raw)

    return "\n".join(out)


def analyze_honesty(resume_text: str) -> dict:
    """
    Inspect bullets in a resume and return per-bullet honesty issues plus
    a fully reconstructed "modified resume" with the rewrites applied.

    Returns:
        {
          "bullets_total": int,
          "bullets_flagged": int,
          "honesty_score": int,        # 0–100, higher is better
          "verdict": str,
          "tone": "green"|"amber"|"red",
          "issues": [
            {"bullet", "problems": [...], "rewrite": "..."}
          ],
          "modified_resume": str,      # full resume text with rewrites applied
        }
    """
    bullets = _split_bullets(resume_text or "")
    if not bullets:
        return {
            "bullets_total": 0, "bullets_flagged": 0,
            "honesty_score": 0,
            "verdict": "No bullet points detected to evaluate. "
                       "Make sure your resume uses bullet points (•, -, *) under each role.",
            "tone": "amber", "issues": [],
            "modified_resume": resume_text or "",
        }

    issues = []
    rewrite_map: dict[str, str] = {}

    for b in bullets:
        problems = []

        if not _has_metric(b):
            problems.append("No metric — recruiters can't verify or compare your impact.")

        weak = _starts_with_weak_verb(b)
        if weak:
            problems.append(
                f"Starts with weak verb '{weak}' — sounds like you were nearby, not responsible."
            )

        buzz = _has_buzzwords(b)
        if buzz:
            problems.append(
                f"Empty buzzword(s): {', '.join(buzz[:3])} — replace with what you actually did."
            )

        if len(b.split()) > 28 and not _has_metric(b):
            problems.append("Long sentence without specifics — likely padding.")

        if problems:
            rewrite = _tailored_rewrite(b)
            issues.append({
                "bullet": b,
                "problems": problems,
                "rewrite": rewrite,
            })
            rewrite_map[b] = rewrite

    flagged = len(issues)
    total = len(bullets)
    honest_ratio = 1 - (flagged / total) if total else 0
    honesty_score = round(honest_ratio * 100)

    if honesty_score >= 75:
        tone, verdict = "green", "Most bullets are specific and verifiable."
    elif honesty_score >= 50:
        tone, verdict = "amber", "Mixed — several bullets need metrics or stronger verbs."
    else:
        tone, verdict = "red", "Most bullets are vague — a recruiter will see fluff, not impact."

    modified_resume = _build_modified_resume(resume_text or "", rewrite_map)

    return {
        "bullets_total": total,
        "bullets_flagged": flagged,
        "honesty_score": honesty_score,
        "verdict": verdict,
        "tone": tone,
        "issues": issues,
        "modified_resume": modified_resume,
    }
