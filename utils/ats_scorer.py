import re

def calculate_ats_score(resume_text, job_description):
    """
    Calculate ATS (Applicant Tracking System) compatibility score.
    Returns a score (0-100) and detailed breakdown.
    """
    
    score_breakdown = {
        'keyword_match': 0,
        'formatting': 0,
        'structure': 0,
        'readability': 0
    }
    
    # 1. KEYWORD MATCH (40 points)
    job_keywords = extract_keywords(job_description)
    resume_keywords = extract_keywords(resume_text)
    
    if job_keywords:
        keyword_match_count = len(job_keywords.intersection(resume_keywords))
        total_keywords = len(job_keywords)
        score_breakdown['keyword_match'] = int((keyword_match_count / total_keywords) * 40) if total_keywords > 0 else 0
    
    # 2. FORMATTING CHECK (20 points)
    formatting_score = check_formatting(resume_text)
    score_breakdown['formatting'] = formatting_score
    
    # 3. STRUCTURE CHECK (20 points)
    structure_score = check_structure(resume_text)
    score_breakdown['structure'] = structure_score
    
    # 4. READABILITY (20 points)
    readability_score = check_readability(resume_text)
    score_breakdown['readability'] = readability_score
    
    total_score = sum(score_breakdown.values())
    
    return total_score, score_breakdown, job_keywords, resume_keywords


def extract_keywords(text):
    """Extract potential keywords from text — common English words filtered out
    so the metric reflects technical/role vocabulary rather than prose vocabulary."""
    text_lower = text.lower()

    stop_words = {
        # Articles, pronouns, auxiliary verbs
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'can', 'must', 'shall',
        'this', 'that', 'these', 'those',
        'i', 'me', 'my', 'mine', 'we', 'us', 'our', 'ours',
        'you', 'your', 'yours', 'he', 'him', 'his', 'she', 'her', 'hers',
        'it', 'its', 'they', 'them', 'their', 'theirs',
        # Common adverbs / prepositions / conjunctions
        'about', 'above', 'across', 'after', 'against', 'along', 'also',
        'although', 'among', 'any', 'around', 'as', 'because', 'before',
        'behind', 'below', 'between', 'beyond', 'both', 'by', 'down', 'during',
        'each', 'either', 'else', 'even', 'ever', 'every', 'few', 'from',
        'further', 'how', 'if', 'into', 'just', 'like', 'more', 'most',
        'much', 'never', 'no', 'nor', 'not', 'now', 'off', 'often', 'once',
        'only', 'other', 'others', 'out', 'over', 'own', 'per', 'rather',
        'same', 'since', 'so', 'some', 'such', 'than', 'then', 'there',
        'therefore', 'though', 'through', 'thus', 'too', 'under', 'until',
        'up', 'upon', 'very', 'what', 'when', 'where', 'whether', 'which',
        'while', 'who', 'whom', 'whose', 'why', 'within', 'without', 'yet',
        # Generic verbs that aren't differentiators
        'come', 'comes', 'came', 'go', 'goes', 'going', 'gone', 'get', 'gets',
        'got', 'getting', 'give', 'gives', 'given', 'giving', 'know', 'knows',
        'knew', 'known', 'look', 'looks', 'looked', 'make', 'makes', 'made',
        'making', 'move', 'moves', 'moved', 'put', 'puts', 'see', 'sees',
        'seen', 'take', 'takes', 'took', 'taken', 'taking', 'think', 'thinks',
        'thought', 'thinking', 'use', 'uses', 'used', 'using', 'want', 'wants',
        'wanted', 'wanting', 'feel', 'felt', 'find', 'found', 'help', 'helps',
        'helped', 'need', 'needs', 'needed', 'work', 'works', 'worked',
        'working', 'create', 'creates', 'created', 'creating',
        # Generic nouns / fillers common in JD prose
        'people', 'someone', 'something', 'thing', 'things', 'time', 'times',
        'way', 'ways', 'place', 'part', 'parts', 'kind', 'sort', 'lot',
        'good', 'great', 'best', 'better', 'big', 'small', 'large',
        'new', 'old', 'first', 'last', 'next', 'previous',
        'today', 'tomorrow', 'yesterday', 'year', 'years', 'month', 'months',
        'week', 'weeks', 'day', 'days',
        'company', 'companies', 'team', 'teams', 'role', 'roles', 'job', 'jobs',
        'career', 'careers', 'position', 'positions', 'opportunity',
        'opportunities', 'candidate', 'candidates', 'applicant', 'applicants',
        'description', 'qualification', 'qualifications', 'requirement',
        'requirements', 'responsibility', 'responsibilities',
        'title', 'level', 'industry', 'sector',
        'customer', 'customers', 'client', 'clients', 'user', 'users',
        'product', 'products', 'service', 'services', 'business',
        # Generic adjectives often in JD prose
        'able', 'available', 'comfortable', 'confident', 'continuous',
        'continuously', 'constant', 'constantly', 'eager', 'enthusiastic',
        'excellent', 'fast', 'flexible', 'open', 'passionate', 'positive',
        'possible', 'professional', 'ready', 'real', 'reliable', 'self',
        'strong', 'successful', 'true', 'whole',
        # Misc filler words seen in JDs
        'expand', 'grow', 'growth', 'improve', 'improvement', 'impact',
        'future', 'generations', 'revolutionizing', 'striving', 'together',
        'whether', 'frontend', 'backend', 'tech', 'script', 'cse',
        'ect', 'etc', 'around', 'almost',
    }

    words = re.findall(r'\b[a-z]{2,}\b', text_lower)
    keywords = set(w for w in words if w not in stop_words and len(w) > 2)
    return keywords


def check_formatting(text):
    """Check ATS-friendly formatting (20 points max)"""
    score = 0
    
    # Check for proper structure
    has_sections = bool(re.search(r'\b(summary|skills|experience|education|projects|certifications)\b', text, re.IGNORECASE))
    if has_sections:
        score += 5
    
    # Check for dates (YYYY or MM/YYYY format)
    has_dates = bool(re.search(r'\b(20\d{2}|0[1-9]/20\d{2}|1[0-2]/20\d{2})\b', text))
    if has_dates:
        score += 5
    
    # Check for email
    has_email = bool(re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', text))
    if has_email:
        score += 5
    
    # Check for phone number
    has_phone = bool(re.search(r'\b[\d\-()+ ]{10,}\b', text))
    if has_phone:
        score += 5
    
    return min(score, 20)


def check_structure(text):
    """Check resume structure for ATS compatibility (20 points max)"""
    score = 0
    
    # Check for standard sections
    sections = ['summary', 'experience', 'education', 'skills', 'projects']
    found_sections = 0
    
    for section in sections:
        if re.search(rf'\b{section}\b', text, re.IGNORECASE):
            found_sections += 1
    
    # Award points based on sections found
    if found_sections >= 4:
        score += 12
    elif found_sections >= 3:
        score += 8
    elif found_sections >= 2:
        score += 4
    
    # Check for bullet points (ATS friendly)
    bullet_patterns = [
        r'^\s*[•\-\*]\s',  # Bullet points
        r'^\s*\d+\.\s',    # Numbered lists
    ]
    
    lines = text.split('\n')
    bullet_count = sum(1 for line in lines if any(re.match(p, line) for p in bullet_patterns))
    
    if bullet_count > 5:
        score += 8
    elif bullet_count > 0:
        score += 4
    
    return min(score, 20)


def check_readability(text):
    """Check text readability for ATS (20 points max)"""
    score = 0
    
    lines = text.split('\n')
    
    # Check for reasonable line length (not too long)
    avg_line_length = sum(len(line) for line in lines) / max(len(lines), 1)
    if avg_line_length < 100:  # Reasonable for ATS
        score += 5
    
    # Check for content length (not too short, not too long)
    word_count = len(text.split())
    if 300 < word_count < 1500:  # Typical resume length
        score += 5
    
    # Check for meaningful content (has actual experience, not just metadata)
    if re.search(r'\b(developed|designed|implemented|managed|led|created|built)\b', text, re.IGNORECASE):
        score += 5
    
    # Check for quantifiable metrics
    if re.search(r'\d+[%+]?', text):
        score += 5
    
    return min(score, 20)


def generate_ats_report(resume_text, job_description):
    """Generate a detailed ATS report"""
    
    total_score, breakdown, job_keywords, resume_keywords = calculate_ats_score(resume_text, job_description)
    
    missing_keywords = job_keywords - resume_keywords
    matched_keywords = job_keywords.intersection(resume_keywords)
    
    report = {
        'total_score': total_score,
        'breakdown': breakdown,
        'matched_keywords': matched_keywords,
        'missing_keywords': missing_keywords,
        'keyword_match_percentage': int((len(matched_keywords) / max(len(job_keywords), 1)) * 100) if job_keywords else 0,
        'recommendations': get_ats_recommendations(breakdown, missing_keywords)
    }
    
    return report


def get_ats_recommendations(breakdown, missing_keywords):
    """Get specific ATS improvement recommendations"""
    recommendations = []
    
    if breakdown['keyword_match'] < 20:
        recommendations.append("❌ Add more industry-specific keywords from the job description")
    elif breakdown['keyword_match'] < 32:
        recommendations.append("⚠️ Include more relevant keywords to improve keyword match")
    
    if breakdown['formatting'] < 15:
        recommendations.append("❌ Improve formatting: Use standard section headers and bullet points")
    
    if breakdown['structure'] < 15:
        recommendations.append("❌ Add missing sections: Summary, Experience, Education, Skills")
    
    if breakdown['readability'] < 15:
        recommendations.append("⚠️ Add quantifiable achievements and action verbs")
    
    return recommendations
