# import re
import spacy
import en_core_web_sm

nlp = en_core_web_sm.load()

EMAIL_REGEX = r'[\w\.-]+@[\w\.-]+'
PHONE_REGEX = r'(?:\+91[-\s]?)?[6-9]\d{4}[-\s]?\d{5}'
KNOWN_LOCATIONS = [
    "Hyderabad", "Bangalore", "Chennai", "Mumbai", "Pune", "Delhi","noida","kolkata","gurgaon","india"
]

IGNORE_WORDS = [
    "resume", "cv", "profile", "summary", "professional",
    "experience", "education", "skills", "objective","mobile","sdlc","linux","software"
]

INVALID_NAMES = ["india", "hyderabad", "bangalore", "chennai"]

COUNTRIES = ["india"]


def extract_email(text):
    match = re.findall(EMAIL_REGEX, text)
    return match[0] if match else ""


def extract_phone(text):
    match = re.findall(PHONE_REGEX, text)
    return match[0] if match else ""


def is_valid_name(line):
    line_lower = line.lower()

    # Reject keywords
    if any(word in line_lower for word in IGNORE_WORDS):
        return False

    # # Reject known non-name words
    # if line_lower in INVALID_NAMES:
    #     return False

    words = line.split()

    # 1–3 words only
    if not (1 <= len(words) <= 5):
        return False

    # alphabets + dot allowed
    for word in words:
        if not word.replace('.', '').isalpha():
            return False
        # if not all(word.replace('.', '').isalpha() for word in words):
        #     return False

    return True


from difflib import SequenceMatcher
import re


def similarity(a, b):

    a_words = set(a.lower().split())
    b_words = set(b.lower().split())

    common = a_words.intersection(b_words)

    return len(common)


def clean_email_username(email):

    username = email.split("@")[0]

    # remove digits
    username = re.sub(r'\d+', '', username)

    # replace separators with space
    username = re.sub(r'[._-]+', ' ', username)

    username = username.strip()

    return username


def extract_name(text):
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    email = extract_email(text)

    if email:

        username = clean_email_username(email)

        best_match = ""
        best_score = 0

        for line in lines[:20]:

            if not is_valid_name(line):
                continue

            score = similarity(username, line)

            if score > best_score:
                best_score = score
                best_match = line

        # BOTH WORDS MATCHED
        if best_score >= 2:
            return best_match.title()

    # fallback
    for line in lines[:10]:

        if is_valid_name(line):
            return line.title()

    return ""



def normalize(text):
    text = text.lower()

    # unify newlines/spaces
    text = text.replace("\n", " ")

    # remove punctuation
    text = re.sub(r'[^a-z\s]', ' ', text)

    # collapse spaces
    text = re.sub(r'\s+', ' ', text)

    return text

def extract_location(text):
    text_lower = text.lower()
    compact = text_lower.replace(" ", "")

    for city in [
        "hyderabad", "bangalore", "chennai", "mumbai",
        "pune", "delhi", "noida", "gurgaon", "kolkata"
    ]:
        if city in text_lower or city in compact:
            return city.title()

    if "india" in text_lower:
        return "India"

    return ""



def extract_experience(text):
    text_lower = text.lower()
    lines = text_lower.split("\n")

    exp_candidates = []


    for line in lines[:40]:
        if "experience" in line:
            matches = re.findall(r'(\d+\.?\d*)\s*\+?\s*(year|years|yrs)', line)
            for m in matches:
                exp_candidates.append(float(m[0]))

    if exp_candidates:
        return f"{max(exp_candidates)} years"

    # Step 2: Look for summary/profile lines
    for line in lines[:40]:
        if any(word in line for word in ["summary", "profile", "objective"]):
            matches = re.findall(r'(\d+\.?\d*)\s*\+?\s*(year|years|yrs)', line)
            for m in matches:
                exp_candidates.append(float(m[0]))

    if exp_candidates:
        return f"{max(exp_candidates)} years"

    # Step 3: Fallback — scan first part
    matches = re.findall(r'(\d+\.?\d*)\s*\+?\s*(year|years|yrs)', text_lower[:1500])

    values = [float(m[0]) for m in matches]

    if values:

        values = [v for v in values if v > 0]

        if values:
            return f"{min(values)} years"

    return ""


import re


SKILL_HEADERS = [
    "skills",
    "technical skills",
    "core skills",
    "professional skills",
    "skills summary",
    "technical expertise",
    "expertise",
    "competencies",
    "tools",
    "technologies"
]

STOP_HEADERS = [
    "experience",
    "professional experience",
    "work experience",
    "education",
    "projects",
    "academic qualification",
    "certifications",
    "summary",
    "objective",
    "declaration"
]


def clean_text(text):

    replacements = [
        "\uf0b7",
        "",
        "◦",
        "▪",
        "■"
    ]

    for r in replacements:
        text = text.replace(r, "\n")

    text = text.replace("￾", "")
    text = re.sub(r'\s+', ' ', text)

    # restore newlines roughly
    text = text.replace(" . ", ".\n")

    return text


def is_header(line, headers):

    line = line.strip().lower()

    return any(h == line for h in headers)


def split_skills(line):

    # Remove heading part
    if ":" in line:
        line = line.split(":", 1)[1]

    parts = re.split(
        r',|;|\||•|\n|\u2022',
        line
    )

    skills = []

    for p in parts:

        skill = p.strip(" .-\t\r")

        if not skill:
            continue

        # ignore huge paragraphs
        if len(skill.split()) > 8:
            continue

        skills.append(skill)

    return skills


def extract_expertise(text):

    text = clean_text(text)

    lines = text.split("\n")

    capture = False

    skills = []

    for line in lines:

        line = line.strip()

        if not line:
            continue

        lower = line.lower()

        # START
        if any(h in lower for h in SKILL_HEADERS):

            capture = True

            extracted = split_skills(line)

            skills.extend(extracted)

            continue

        # STOP
        if capture and any(h in lower for h in STOP_HEADERS):

            capture = False
            continue

        if capture:

            extracted = split_skills(line)

            skills.extend(extracted)

    # CLEANUP

    final = []

    garbage = [
        "skills",
        "technical skills",
        "professional skills",
        "tools",
        "technologies"
    ]

    for s in skills:

        s = s.strip()

        if len(s) < 2:
            continue

        if s.lower() in garbage:
            continue

        if s not in final:
            final.append(s)

    return final



def extract_data(text, file_path):
    loc = extract_location(text)
    print("STEP 1 (function output):", loc)
    return {
        "Name": extract_name(text),
        "Email": extract_email(text),
        "Phone": extract_phone(text),
        "Location": extract_location(text),

        "Experience": extract_experience(text),
        "Expertise": extract_expertise(text),
        "Resume_Path": file_path,
        "status":"",
        "skills": ""

    }
