import re

# Common technical skills and keywords
TECH_SKILLS = {
    'python', 'java', 'javascript', 'typescript', 'csharp', 'c#', 
    'ruby', 'go', 'golang', 'rust', 'php', 'swift', 'kotlin',
    'react', 'angular', 'vue', 'svelte', 'nextjs', 'next.js',
    'django', 'flask', 'fastapi', 'spring', 'spring boot',
    'sql', 'mysql', 'postgresql', 'mongodb', 'dynamodb',
    'aws', 'azure', 'gcp', 'google cloud', 'heroku',
    'docker', 'kubernetes', 'k8s', 'ci/cd', 'jenkins',
    'git', 'github', 'gitlab', 'bitbucket',
    'html', 'css', 'json', 'xml', 'yaml',
    'rest api', 'graphql', 'api', 'microservices',
    'machine learning', 'ml', 'ai', 'nlp', 'computer vision',
    'tensorflow', 'pytorch', 'keras', 'scikit-learn', 'sklearn',
    'pandas', 'numpy', 'scipy', 'matplotlib', 'seaborn',
    'agile', 'scrum', 'jira', 'confluence',
    'linux', 'unix', 'windows', 'macos',
    'vim', 'vscode', 'vs code', 'ide',
    'testing', 'pytest', 'unittest', 'jest', 'mocha',
    'redis', 'elasticsearch', 'rabbitmq', 'kafka',
    'devops', 'terraform', 'ansible', 'puppet'
}

SOFT_SKILLS = {
    'communication', 'leadership', 'teamwork', 'collaboration',
    'problem solving', 'critical thinking', 'analytical',
    'project management', 'time management', 'organization',
    'presentation', 'negotiation', 'adaptability',
    'attention to detail', 'responsibility'
}

ALL_SKILLS = TECH_SKILLS.union(SOFT_SKILLS)


def extract_skills(text):
    """Extract skills from text by matching against known skills."""
    text_lower = text.lower()
    found_skills = set()

    for skill in ALL_SKILLS:
        # Use word boundaries to avoid partial matches
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.add(skill)

    return found_skills


def calculate_match(resume_text, job_description):
    """
    Calculate the skill match percentage between resume and job description.

    Returns:
        tuple: (match_score_percentage, list_of_matched_skills)
    """
    # Extract skills from both texts
    job_skills = extract_skills(job_description)
    resume_skills = extract_skills(resume_text)

    # Find matched skills (intersection)
    matched_skills = list(job_skills.intersection(resume_skills))

    # Calculate match score as percentage
    if len(job_skills) == 0:
        match_score = 0
    else:
        match_score = round((len(matched_skills) / len(job_skills)) * 100)

    return match_score, matched_skills
