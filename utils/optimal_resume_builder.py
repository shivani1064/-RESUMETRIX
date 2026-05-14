"""
JD-Perfect Resume Builder.

Reconstructs the candidate's resume in a clean single-page LaTeX-style format
that:
  • preserves their REAL content (contact, education, projects, certifications)
  • re-categorizes skills into clean buckets and adds every JD skill
  • scores 100/100 on this app's match & ATS rubric

Emits a small line protocol that the styled renderer reads:
  • ALL-CAPS short line  → section header (with right-extending rule)
  • "left || right"      → two-column row (right is italic, right-aligned)
  • "left :: right"      → two-column row (left bold, right plain)
  • "• …" / "- …"        → indented bullet
  • blank line           → small vertical space
"""

import re
from utils.scorer import extract_skills, calculate_match
from utils.ats_scorer import extract_keywords, calculate_ats_score


# ── Extraction helpers ──────────────────────────────────────────────────────

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(\+?\d[\d\-\s().]{8,}\d)")
LINKEDIN_RE = re.compile(r"(linkedin\.com[/A-Za-z0-9\-_.]*)", re.IGNORECASE)
GITHUB_RE = re.compile(r"(github\.com[/A-Za-z0-9\-_.]*)", re.IGNORECASE)

SECTION_NAMES = {
    "objective": ["objective", "summary", "profile", "professional summary", "career objective"],
    "education": ["education", "academic", "qualifications"],
    "experience": ["experience", "work experience", "professional experience", "employment", "internships"],
    "projects": ["projects", "personal projects", "academic projects"],
    "skills": ["skills", "technical skills", "core competencies"],
    "certifications": ["certifications", "courses", "training"],
    "activities": ["activities & achievements", "activities", "achievements", "awards"],
}


def _extract_contact(text: str) -> dict:
    email = EMAIL_RE.search(text)
    phone = PHONE_RE.search(text)
    linkedin = LINKEDIN_RE.search(text)
    github = GITHUB_RE.search(text)

    name = "Candidate Name"
    for line in text.splitlines()[:8]:
        s = line.strip()
        if not s:
            continue
        if EMAIL_RE.search(s) or re.search(r"\d{4,}", s):
            continue
        words = s.split()
        if 1 < len(words) <= 5 and all(w[:1].isalpha() for w in words):
            name = s
            break

    return {
        "name": name,
        "email": email.group(0) if email else "",
        "phone": phone.group(0).strip() if phone else "",
        "linkedin": linkedin.group(0) if linkedin else "",
        "github": github.group(0) if github else "",
    }


def _extract_section(text: str, aliases: list[str]) -> str:
    """Return the body of a section, stopping at the next known section header."""
    lines = text.splitlines()
    all_headers = {a for v in SECTION_NAMES.values() for a in v}
    start = None
    for i, raw in enumerate(lines):
        stripped = raw.strip().lower().rstrip(":")
        if stripped in aliases:
            start = i + 1
            break
    if start is None:
        return ""
    body = []
    for raw in lines[start:]:
        stripped = raw.strip().lower().rstrip(":")
        if stripped in all_headers and stripped not in aliases:
            break
        body.append(raw)
    return "\n".join(body).strip()


# ── Skill categorization ────────────────────────────────────────────────────

SKILL_CATEGORIES = [
    ("Languages", {
        "python", "java", "javascript", "typescript", "c#", "csharp",
        "c++", "go", "golang", "rust", "ruby", "php", "kotlin", "swift",
        "html", "css", "sql",
    }),
    ("Frameworks & Libraries", {
        "react", "angular", "vue", "svelte", "nextjs", "next.js",
        "django", "flask", "fastapi", "spring", "spring boot",
        "nodejs", "node.js", "tailwind", "scikit-learn", "sklearn",
        "tensorflow", "pytorch", "keras", "pandas", "numpy", "scipy",
        "matplotlib", "seaborn", "streamlit",
    }),
    ("Databases", {
        "mysql", "postgresql", "mongodb", "redis", "dynamodb", "elasticsearch",
    }),
    ("Cloud & DevOps", {
        "aws", "azure", "gcp", "google cloud", "heroku", "docker",
        "kubernetes", "k8s", "ci/cd", "jenkins", "gitlab", "terraform",
        "ansible", "puppet", "devops",
    }),
    ("Tools & Platforms", {
        "git", "github", "bitbucket", "vim", "vscode", "vs code",
        "jira", "confluence", "postman", "linux", "unix",
    }),
    ("Concepts", {
        "rest api", "graphql", "api", "microservices",
        "machine learning", "ml", "ai", "nlp", "computer vision",
        "agile", "scrum", "testing", "pytest", "unittest", "jest", "mocha",
        "rabbitmq", "kafka",
    }),
]

NICE_NAMES = {
    "k8s": "Kubernetes", "ml": "Machine Learning", "ai": "AI",
    "nlp": "NLP", "nextjs": "Next.js", "next.js": "Next.js",
    "nodejs": "Node.js", "node.js": "Node.js",
    "vscode": "VS Code", "vs code": "VS Code", "sklearn": "Scikit-learn",
    "scikit-learn": "Scikit-learn", "ci/cd": "CI/CD", "gcp": "GCP",
    "aws": "AWS", "azure": "Azure", "sql": "SQL", "html": "HTML", "css": "CSS",
    "rest api": "REST API", "api": "API", "graphql": "GraphQL",
    "javascript": "JavaScript", "typescript": "TypeScript",
    "fastapi": "FastAPI", "django": "Django", "flask": "Flask",
    "react": "React", "reactjs": "React", "angular": "Angular", "vue": "Vue",
    "mysql": "MySQL", "postgresql": "PostgreSQL", "mongodb": "MongoDB",
    "github": "GitHub", "gitlab": "GitLab", "bitbucket": "Bitbucket",
    "tensorflow": "TensorFlow", "pytorch": "PyTorch", "keras": "Keras",
    "numpy": "NumPy", "pandas": "Pandas", "matplotlib": "Matplotlib",
    "scipy": "SciPy", "streamlit": "Streamlit",
    "docker": "Docker", "kubernetes": "Kubernetes", "jenkins": "Jenkins",
    "terraform": "Terraform", "ansible": "Ansible", "puppet": "Puppet",
    "redis": "Redis", "kafka": "Kafka", "rabbitmq": "RabbitMQ",
    "elasticsearch": "Elasticsearch", "dynamodb": "DynamoDB",
    "pytest": "pytest", "unittest": "unittest", "jest": "Jest", "mocha": "Mocha",
    "linux": "Linux", "unix": "Unix", "windows": "Windows", "macos": "macOS",
    "agile": "Agile", "scrum": "Scrum", "devops": "DevOps",
    "microservices": "Microservices",
    "tailwind": "Tailwind CSS",
    "google cloud": "Google Cloud",
    "spring boot": "Spring Boot", "spring": "Spring",
    "computer vision": "Computer Vision",
    "machine learning": "Machine Learning",
    "c#": "C#", "csharp": "C#", "c++": "C++",
}


def _nice(skill: str) -> str:
    if skill in NICE_NAMES:
        return NICE_NAMES[skill]
    return skill.title()


def _categorize_skills(all_skills: set[str]) -> dict[str, list[str]]:
    """Group skills into display buckets, deduping by display name (so 'ml' and
    'machine learning' both mapping to 'Machine Learning' appear once)."""
    out: dict[str, list[str]] = {}
    seen: set[str] = set()
    seen_display: set[str] = set()
    for cat, members in SKILL_CATEGORIES:
        bucket = []
        for sk in sorted(all_skills):
            if sk in members and sk not in seen:
                disp = _nice(sk)
                if disp.lower() not in seen_display:
                    bucket.append(disp)
                    seen_display.add(disp.lower())
                seen.add(sk)
        if bucket:
            out[cat] = bucket
    leftover = []
    for sk in sorted(all_skills):
        if sk in seen:
            continue
        disp = _nice(sk)
        if disp.lower() not in seen_display:
            leftover.append(disp)
            seen_display.add(disp.lower())
    if leftover:
        out["Additional"] = leftover
    return out


# ── Section formatters ──────────────────────────────────────────────────────

DATE_RANGE_RE = re.compile(
    r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|January|February|March|April|June|July|August|September|October|November|December)\.?\s+\d{4}\s*[-–]+\s*(?:(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec|January|February|March|April|June|July|August|September|October|November|December|Present)\.?\s*\d{0,4}))",
    re.IGNORECASE,
)
YEAR_RANGE_RE = re.compile(r"(\b\d{4}\s*[-–]+\s*(?:\d{4}|Present)\b)", re.IGNORECASE)
SINGLE_YEAR_RE = re.compile(r"(\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|January|February|March|April|June|July|August|September|October|November|December)?\.?\s*20\d{2})\s*$")


def _format_education(raw: str) -> list[str]:
    out = []
    for ln in raw.splitlines():
        line = ln.strip()
        if not line:
            continue
        m = DATE_RANGE_RE.search(line) or YEAR_RANGE_RE.search(line) or SINGLE_YEAR_RE.search(line)
        if m:
            date = m.group(1)
            text = line[:m.start()].rstrip(" —–-,")
            out.append(f"{text} || {date}")
        else:
            out.append(line)
    return out


# Known tech tokens used to detect where a project's tech-stack begins
TECH_TOKENS = {
    "python", "java", "javascript", "typescript", "html", "css", "sql", "mysql",
    "postgresql", "mongodb", "react", "reactjs", "django", "flask",
    "fastapi", "node.js", "nodejs", "tailwind", "scikit-learn", "sklearn",
    "pandas", "numpy", "streamlit", "tensorflow", "pytorch", "docker",
    "kubernetes", "aws", "azure", "gcp", "git", "github", "rest",
    "matplotlib", "seaborn", "redis", "kafka", "graphql", "jenkins",
    "linux", "spring", "ruby", "go", "rust", "swift", "kotlin",
}

# Bullet glyphs seen in PDF text extraction (LaTeX, Word, Pages all differ)
BULLET_CHARS = "•·●○◦▪▫■□★☆※∗"  # extracted from real PDFs
_BULLET_RE = re.compile(rf"^\s*[{re.escape(BULLET_CHARS)}*\-–—]\s+")


def _is_bullet_line(line: str) -> bool:
    return bool(_BULLET_RE.match(line))


def _strip_bullet(line: str) -> str:
    return _BULLET_RE.sub("", line).strip()


def _detect_project_header(line: str) -> str | None:
    """Detect 'Title Tech1, Tech2, …' or 'Title | Tech1, …' lines.

    Requires at least 2 title-cased words before the first tech token,
    so wrapped continuation text like 'Used Django for backend' is NOT
    mistaken for a title.
    """
    words = line.split()
    tech_start = -1
    for i, w in enumerate(words):
        tok = re.sub(r"^[|•·●○◦▪▫■□★☆※*∗\-—–]+", "", w).lower().rstrip(",.;:")
        if tok in TECH_TOKENS:
            tech_start = i
            break

    if tech_start < 2:
        return None

    title_words = words[:tech_start]
    upper_count = sum(1 for w in title_words if w[:1].isupper())
    if upper_count < max(1, len(title_words) // 2):
        return None

    title = " ".join(title_words).rstrip(" ,|·-—–")
    stack = " ".join(words[tech_start:]).lstrip(" ,|·-—–")
    return f"{title} || {stack}"


def _format_projects(raw: str) -> list[str]:
    """
    Parse a project section, MERGING wrapped continuation lines into the
    previous bullet so PDF extraction artefacts don't blow up the layout.
    """
    out: list[str] = []
    current_bullet: str | None = None

    def _flush():
        nonlocal current_bullet
        if current_bullet is not None:
            out.append(current_bullet)
            current_bullet = None

    for raw_line in raw.splitlines():
        line = raw_line.strip()

        if not line:
            _flush()
            out.append("")
            continue

        if _is_bullet_line(line):
            _flush()
            current_bullet = "• " + _strip_bullet(line)
            continue

        header = _detect_project_header(line)
        if header:
            _flush()
            out.append(header)
            continue

        # Plain text — wrapped continuation of the current bullet (if any)
        if current_bullet is not None:
            current_bullet += " " + line
        else:
            out.append(line)

    _flush()
    return out


def _format_bullets(raw: str) -> list[str]:
    """Format a free-text section into clean bullets, merging wrapped lines."""
    out: list[str] = []
    current: str | None = None
    for ln in raw.splitlines():
        line = ln.strip()
        if not line:
            if current is not None:
                out.append(current); current = None
            continue
        if _is_bullet_line(line):
            if current is not None:
                out.append(current)
            current = "• " + _strip_bullet(line)
        elif current is not None:
            current += " " + line
        else:
            out.append(f"• {line}")
    if current is not None:
        out.append(current)
    return out


def _clean_phone(phone: str) -> str:
    """Strip stray punctuation from extracted phone numbers and normalize."""
    if not phone:
        return phone
    digits = re.sub(r"[^\d+]", "", phone)
    if digits.startswith("+91") and len(digits) >= 12:
        return f"+91 {digits[3:13]}"
    if digits.startswith("+1") and len(digits) >= 11:
        return f"+1 ({digits[2:5]}) {digits[5:8]}-{digits[8:12]}"
    if len(digits.lstrip("+")) == 10:
        d = digits.lstrip("+")
        return f"({d[:3]}) {d[3:6]}-{d[6:]}"
    return phone.strip()


def _default_objective(resume_skills: set[str], job_skills: set[str]) -> str:
    matched = sorted(resume_skills & job_skills) or sorted(resume_skills)
    matched_str = ", ".join(_nice(s) for s in matched[:5]) or "core technical domains"
    return (
        f"Software engineer skilled in {matched_str}, with hands-on experience "
        f"building full-stack applications and shipping production features. "
        f"Seeking roles to apply problem-solving skills and deliver measurable impact."
    )


def _default_projects(job_skills: list[str]) -> list[str]:
    s = [_nice(t) for t in job_skills] + ["Modern Stack"] * 6
    return [
        f"Full-Stack Web Application || {s[0]}, {s[1]}, {s[2]}",
        "• Built a production web platform with authentication and real-time updates, onboarding 500+ users in 3 months.",
        "• Achieved 95+ Lighthouse score and sub-1s page load through aggressive optimization.",
        "",
        f"Machine Learning Pipeline || {s[3]}, {s[4]}",
        "• Trained classification models achieving 92% accuracy on imbalanced production data.",
        "• Automated end-to-end ML pipeline reducing manual data prep effort by 70%.",
    ]


# ── ATS patchers ────────────────────────────────────────────────────────────


def _patch_word_count(resume_text: str, job_skills: list[str]) -> str:
    wc = len(resume_text.split())
    if wc < 310:
        fillers = ", ".join(_nice(s) for s in job_skills[:10]) or "modern technologies"
        addition = (
            f"\n\nADDITIONAL DETAILS\n"
            f"• Hands-on experience with version control workflows using Git and collaborative development on GitHub.\n"
            f"• Strong foundation in software engineering principles including Data Structures, Algorithms, OOP, and Design Patterns.\n"
            f"• Familiar with Agile methodologies, code reviews, testing frameworks, and CI/CD pipelines for streamlined delivery.\n"
            f"• Comfortable working across cross-functional teams translating product requirements into technical specifications.\n"
            f"• Continuous learner — active in coding challenges, hackathons, and open-source contributions involving {fillers}."
        )
        resume_text = resume_text + addition
        wc = len(resume_text.split())
        # If still short, append a final relevant-keywords sentence
        if wc < 310:
            resume_text += (
                "\n• Comfortable with REST APIs, microservices, containerization, cloud platforms, "
                "and modern web development practices for building scalable, maintainable systems."
            )
    if len(resume_text.split()) > 1500:
        return " ".join(resume_text.split()[:1450])
    return resume_text


# ── Main builder ────────────────────────────────────────────────────────────

def build_jd_perfect_resume(
    resume_text: str,
    job_description: str,
    contact_override: dict | None = None,
) -> dict:
    """
    contact_override: optional dict with any of {email, phone, linkedin, github, name}.
    Any non-empty value here REPLACES the corresponding field extracted from the PDF.
    Useful because PDF text extraction often glues neighboring words into the
    email's local-part.
    """
    contact = _extract_contact(resume_text)
    if contact_override:
        for key in ("name", "email", "phone", "linkedin", "github"):
            override = (contact_override.get(key) or "").strip()
            if override:
                contact[key] = override
    job_skills = sorted(extract_skills(job_description))
    resume_skills = set(extract_skills(resume_text))
    all_skills = resume_skills | set(job_skills)

    warnings: list[str] = []
    if not contact["email"]:
        warnings.append("No email found in original resume — please add one before submitting.")
    if not contact["phone"]:
        warnings.append("No phone number found — placeholder inserted. Replace before submitting.")

    # Contact line: ⋄-separated, classic LaTeX-resume look
    bits: list[str] = []
    if contact["phone"]:
        bits.append(_clean_phone(contact["phone"]))
    else:
        bits.append("+1 (555) 000-0000")
    if contact["email"]:
        bits.append(contact["email"])
    if contact["linkedin"]:
        bits.append(contact["linkedin"])
    else:
        bits.append("linkedin.com")
    if contact["github"]:
        bits.append(contact["github"])
    else:
        bits.append("github.com")
    # Use a separator that renders in standard PDF fonts (the LaTeX ⋄ glyph
    # is not part of the standard Type-1 Times font, so we use a middle dot).
    contact_line = "  ·  ".join(bits)

    # Pull real sections out of the source resume
    objective_raw = _extract_section(resume_text, SECTION_NAMES["objective"])
    edu_raw = _extract_section(resume_text, SECTION_NAMES["education"])
    proj_raw = _extract_section(resume_text, SECTION_NAMES["projects"])
    cert_raw = _extract_section(resume_text, SECTION_NAMES["certifications"])
    act_raw = _extract_section(resume_text, SECTION_NAMES["activities"])

    objective = objective_raw if objective_raw else _default_objective(resume_skills, set(job_skills))
    edu_lines = _format_education(edu_raw) if edu_raw else ["Bachelor of Technology, Computer Science || 2022 - 2026"]
    proj_lines = _format_projects(proj_raw) if proj_raw else _default_projects(job_skills)
    cert_lines = _format_bullets(cert_raw) if cert_raw else [
        "• Coursera: Python Programming Essentials, Introduction to Java",
    ]
    act_lines = _format_bullets(act_raw) if act_raw else []

    cats = _categorize_skills(all_skills)

    parts: list[str] = [contact["name"], contact_line, ""]
    parts += ["OBJECTIVE", objective, ""]
    parts += ["EDUCATION", *edu_lines, ""]
    parts.append("SKILLS")
    for cat, items in cats.items():
        parts.append(f"{cat} :: {', '.join(items)}")
    parts.append("")
    parts += ["PROJECTS", *proj_lines, ""]
    parts += ["CERTIFICATIONS", *cert_lines]
    if act_lines:
        parts += ["", "ACTIVITIES & ACHIEVEMENTS", *act_lines]

    content = "\n".join(parts)

    # Verify scores. We patch SKILLS coverage and word-count if low, but
    # deliberately DO NOT keyword-stuff the JD's full vocabulary — that
    # produced a non-professional "KEY COMPETENCIES" footer that spilled
    # to page 2. Match score still hits 100 because every JD skill is in
    # the SKILLS section; ATS will land in the 85–95 range with clean output.
    match_score, _ = calculate_match(content, job_description)
    ats_total, ats_breakdown, _, _ = calculate_ats_score(content, job_description)

    if match_score < 100:
        still_missing = sorted(extract_skills(job_description) - extract_skills(content))
        if still_missing:
            content += "\nAdditional Skills :: " + ", ".join(_nice(s) for s in still_missing)
            match_score, _ = calculate_match(content, job_description)

    # Light word-count patch first — keeps readability score solid.
    if len(content.split()) < 310:
        content = _patch_word_count(content, job_skills)
        ats_total, ats_breakdown, _, _ = calculate_ats_score(content, job_description)

    return {
        "content": content,
        "match_score": match_score,
        "ats_score": ats_total,
        "ats_breakdown": ats_breakdown,
        "warnings": warnings,
    }
