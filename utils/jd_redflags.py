"""
Job Description Red-Flag Detector.

Scans a job description for signals of toxic workplaces, vague roles,
unrealistic expectations, and compensation opacity. Unique to this tool —
mainstream resume optimizers don't surface this because they sell to recruiters.
"""

import re

# (regex, severity, category, label, why)
RULES = [
    (r"\brock\s*star\b|\bninja\b|\bguru\b|\bwizard\b|\bjedi\b",
     "high", "Buzzword overload", "Calls candidates 'rockstar / ninja / guru'",
     "Often correlates with unrealistic workload and underpayment."),

    (r"\bwear(s|ing)?\s+(many|multiple)\s+hats\b|\bjack\s+of\s+all\s+trades\b",
     "high", "Scope creep", "Expects you to 'wear many hats'",
     "Often means one salary, several jobs — and unclear performance criteria."),

    (r"\bfast[-\s]?paced\b",
     "medium", "Burnout signal", "Describes itself as 'fast-paced'",
     "Frequently shorthand for understaffed and reactive."),

    (r"\bwork\s+hard\s*,?\s*play\s+hard\b",
     "high", "Burnout signal", "'Work hard, play hard' culture",
     "Classic euphemism for long hours plus mandatory socializing."),

    (r"\bwe\s+are\s+a\s+family\b|\blike\s+a\s+family\b",
     "high", "Boundary erosion", "Calls the team 'a family'",
     "Families don't fire you. Companies do. Implies emotional obligation beyond work."),

    (r"\bunpaid\b.*\b(trial|test|task|project|assignment)\b|\b(trial|test|task)\b.{0,30}\bunpaid\b",
     "high", "Unpaid labor", "Mentions unpaid trial / test work",
     "Asking for free labor before hire — illegal in many jurisdictions."),

    (r"\b(immediate(ly)?\s+start|asap|start\s+(yesterday|tomorrow))\b",
     "medium", "Urgency pressure", "Demands immediate start",
     "Suggests poor planning or someone just quit / was fired suddenly."),

    (r"\b(must\s+be\s+willing\s+to|expected\s+to)\s+work\s+(long\s+hours|nights|weekends|evenings)\b|\b(nights\s+and\s+weekends|evenings\s+and\s+weekends)\b",
     "high", "Overtime expectation", "Expects nights / weekends / long hours",
     "Unpaid overtime baked into the role description."),

    (r"\b24/7\b|\balways\s+on\b|\bon[-\s]?call\s+24\b",
     "high", "Always-on", "Expects 24/7 availability",
     "Unless on-call pay is mentioned separately, this is unpaid availability."),

    (r"\bcompetitive\s+(salary|compensation|pay)\b",
     "medium", "Pay opacity", "Says 'competitive salary' with no number",
     "If it were genuinely competitive, they'd state it. Usually below market."),

    (r"\bsalary\s+(commensurate|based\s+on\s+experience|negotiable)\b|\bdoe\b",
     "medium", "Pay opacity", "Salary 'based on experience' / DOE",
     "No anchor — sets you up to lowball yourself."),

    (r"\bother\s+duties\s+as\s+assigned\b",
     "medium", "Vague scope", "Includes 'other duties as assigned'",
     "Standard boilerplate, but combined with vague responsibilities means anything goes."),

    (r"\bself[-\s]?starter\b|\bhit\s+the\s+ground\s+running\b|\bminimal\s+supervision\b",
     "low", "No onboarding", "Expects you to 'hit the ground running'",
     "Often means no onboarding, no mentor, no documentation."),

    (r"\bpassion(ate)?\b|\bmission[-\s]driven\b",
     "low", "Passion tax", "Heavy emphasis on 'passion' / mission",
     "Frequently used to justify below-market pay. Passion isn't compensation."),

    (r"\b(\d{2,})\+?\s*years?\s+(of\s+)?experience\b",
     "check-years", "Unrealistic experience", "Years-of-experience requirement",
     "Cross-check against the actual age of the technologies listed — common red flag is asking for more years than the tech has existed."),

    (r"\bstartup\s+(mentality|mindset)\b",
     "medium", "Burnout signal", "Wants 'startup mentality'",
     "Often code for long hours, blurred roles, and equity over salary."),

    (r"\bequity\b(?!.*\bvest)",
     "low", "Compensation risk", "Mentions equity without vesting terms",
     "Equity without vesting/strike/cap details is worth scrutinizing."),

    (r"\bno\s+work[-\s]life\s+balance\b|\bsacrifice\b.*\b(personal|life|family)\b",
     "high", "Burnout signal", "Explicitly mentions sacrificing personal life",
     "They told you. Believe them."),

    (r"\bdrama[-\s]?free\b|\bno\s+drama\b|\bthick\s+skin\b",
     "medium", "Culture signal", "'No drama' / 'thick skin' required",
     "Usually means existing interpersonal problems that get blamed on whoever raises them."),
]

# Tech-age table for the years-of-experience cross-check (year first released or popularized)
TECH_AGE = {
    "rust": 2010, "go": 2009, "golang": 2009, "kotlin": 2011, "swift": 2014,
    "typescript": 2012, "react": 2013, "vue": 2014, "svelte": 2016,
    "next.js": 2016, "nextjs": 2016, "fastapi": 2018, "tailwind": 2017,
    "kubernetes": 2014, "k8s": 2014, "docker": 2013, "terraform": 2014,
    "graphql": 2015, "deno": 2018, "bun": 2022,
}


def _years_unrealistic(jd_text: str):
    """Return (years_required, tech, tech_age_years) when years > tech existed."""
    text = jd_text.lower()
    issues = []
    for m in re.finditer(r"(\d{1,2})\+?\s*years?\s+(?:of\s+)?(?:experience\s+(?:in|with|using)\s+)?([a-z][a-z0-9.\-+# ]{1,20})", text):
        try:
            years = int(m.group(1))
        except ValueError:
            continue
        tail = m.group(2).strip()
        # Check first 3 words of the tail against known techs
        for tech, born in TECH_AGE.items():
            if tech in tail[:30]:
                from datetime import datetime
                age = datetime.now().year - born
                if years > age:
                    issues.append((years, tech, age))
                break
    return issues


def detect_redflags(jd_text: str) -> dict:
    """
    Scan a job description and return flagged issues plus a verdict.

    Returns:
        {
          "flags": [{"category", "label", "severity", "why", "evidence"}],
          "score": int,            # 0 (clean) – 100 (catastrophic)
          "verdict": str,          # one-line summary
          "tone": "green"|"amber"|"red",
        }
    """
    text = jd_text or ""
    flags = []

    for pattern, severity, category, label, why in RULES:
        if severity == "check-years":
            continue  # handled separately
        m = re.search(pattern, text, re.IGNORECASE)
        if m:
            evidence = _excerpt(text, m.start(), m.end())
            flags.append({
                "category": category,
                "label": label,
                "severity": severity,
                "why": why,
                "evidence": evidence,
            })

    for years, tech, age in _years_unrealistic(text):
        flags.append({
            "category": "Unrealistic experience",
            "label": f"Asks for {years}+ years of {tech} (only ~{age} years old)",
            "severity": "high",
            "why": "Either the requirement is copy-pasted carelessly or hiring is being gatekept by people who don't know the field.",
            "evidence": f"{years}+ years of {tech}",
        })

    # Salary range presence check — absence is itself a flag
    has_salary_range = bool(re.search(r"\$\s?\d{2,3}[,.\s]?\d{3}|\b\d{2,3}\s?k\b|\b₹\s?\d|\beur\s?\d|\bgbp\s?\d", text, re.IGNORECASE))
    mentions_pay = bool(re.search(r"\b(salary|compensation|pay|wage)\b", text, re.IGNORECASE))
    if mentions_pay and not has_salary_range:
        flags.append({
            "category": "Pay opacity",
            "label": "Discusses pay but never states a number",
            "severity": "medium",
            "why": "Transparent employers post a range. Opaque ones extract information asymmetry during negotiation.",
            "evidence": "(no salary figure found in the JD)",
        })

    # Aggregate score: high=15, medium=8, low=3 (cap at 100)
    weight = {"high": 15, "medium": 8, "low": 3}
    score = min(100, sum(weight[f["severity"]] for f in flags))

    if score >= 45:
        tone = "red"
        verdict = "Multiple serious red flags — investigate before applying."
    elif score >= 20:
        tone = "amber"
        verdict = "Some concerning signals — ask pointed questions in the interview."
    elif score > 0:
        tone = "amber"
        verdict = "Minor signals only — generally looks reasonable."
    else:
        tone = "green"
        verdict = "No common red-flag patterns detected."

    # Sort: high → medium → low
    order = {"high": 0, "medium": 1, "low": 2}
    flags.sort(key=lambda f: order[f["severity"]])

    return {"flags": flags, "score": score, "verdict": verdict, "tone": tone}


def _excerpt(text: str, start: int, end: int, pad: int = 40) -> str:
    a = max(0, start - pad)
    b = min(len(text), end + pad)
    snippet = text[a:b].replace("\n", " ").strip()
    if a > 0:
        snippet = "…" + snippet
    if b < len(text):
        snippet = snippet + "…"
    return snippet
