import re

# ---------------------------------------------------------
# 1. Known section headers (expanded, flexible)
# ---------------------------------------------------------
SECTION_HEADERS = {
    "summary": [
        r"summary", r"professional summary", r"profile",
        r"career summary", r"career objective", r"objective"
    ],
    "skills": [
        r"skills", r"technical skills", r"tech skills",
        r"skills & abilities", r"core competencies",
        r"technical competencies"
    ],
    "experience": [
        r"experience", r"work experience", r"professional experience",
        r"employment history", r"work history", r"career history",
        r"relevant experience"
    ],
    "projects": [
        r"projects", r"personal projects", r"academic projects",
        r"selected projects"
    ],
    "certifications": [
        r"certifications", r"certificates", r"courses",
        r"licenses", r"trainings", r"completed courses",r"certification"
    ],
    "education": [
        r"education", r"academic background", r"qualifications",
        r"academic qualifications", r"academics"
    ],
    "achievements": [
        r"achievements", r"awards", r"honors", r"recognition",
        r"accomplishments"
    ]
}


HEADER_PATTERN = r"^\s*(%s)\s*:?\s*$"


# ---------------------------------------------------------
# 2. Merge multi-line uppercase headings (TECHNICAL\nSKILLS → TECHNICAL SKILLS)
# ---------------------------------------------------------
def merge_uppercase_headings(text):
    lines = text.split("\n")
    merged = []
    buffer = []

    for line in lines:
        stripped = line.strip()

        # Uppercase fragments (likely headings split into lines)
        if stripped.isupper() and 1 < len(stripped) < 30:
            buffer.append(stripped)
        else:
            if buffer:
                merged.append(" ".join(buffer))
                buffer = []
            merged.append(line)

    if buffer:
        merged.append(" ".join(buffer))

    return "\n".join(merged)


# ---------------------------------------------------------
# 3. Auto-fix inline headings (PROJECTSsomething → PROJECTS\nsomething)
# ---------------------------------------------------------
def auto_fix_headers(text):
    for heading_list in SECTION_HEADERS.values():
        for h in heading_list:
            pattern = rf"({h})"
            text = re.sub(pattern, r"\n\1\n", text, flags=re.I)
    return text


# ---------------------------------------------------------
# 4. STRICT, bulletproof header detector
# ---------------------------------------------------------
def detect_header(line, current_section=None):
    stripped = line.strip().rstrip(":")

    if not stripped or len(stripped) < 3:
        return None

    # ---------------------------------------
    # Rule 1: Header must be short (1–4 words)
    # ---------------------------------------
    if len(stripped.split()) > 4:
        return None

    # ---------------------------------------------------
    # Rule 2: Must be ALL CAPS or Title Case
    # Prevents "experience" or "projects" in sentences
    # ---------------------------------------------------
    if not (stripped.isupper() or stripped.istitle()):
        return None

    # ---------------------------------------------------
    # Rule 3: Must NOT contain punctuation or bullets
    # ---------------------------------------------------
    if any(p in stripped for p in [".", ",", "-", "•", "*"]):
        return None

    # ---------------------------------------------------
    # Rule 4: Don't break inside EXPERIENCE section
    # Prevents splitting by lowercase words like "projects"
    # ---------------------------------------------------
    if current_section == "experience":
        # Words that appear commonly inside experience paragraphs
        if stripped.lower() in ["projects", "experience", "skills"]:
            return None

    # ---------------------------------------------------
    # Rule 5: Must match known header patterns EXACTLY
    # ---------------------------------------------------
       # 5. Must match known header patterns
    for section, patterns in SECTION_HEADERS.items():
        for p in patterns:
            if re.fullmatch(p, stripped, flags=re.I):
                # 🚫 If we are already in this section, ignore repeated header
                # This prevents "Skills" inside SKILLS from starting a new section
                if section == current_section:
                    return None
                return section

    return None



# ---------------------------------------------------------
# 5. MAIN PARSER
# ---------------------------------------------------------
def find_sections(text):
    # Step 1: Fix broken uppercase headers
    text = merge_uppercase_headings(text)

    # Step 2: Insert newlines around inline headers
    text = auto_fix_headers(text)

    lines = text.split("\n")
    sections = {}
    current_section = None
    buffer = []

    for line in lines:
        stripped = line.strip()

        # Try to detect a new header based on strict rules
        new_section = detect_header(stripped, current_section)

        if new_section:
            # Save previous section
            if current_section and buffer:
                sections[current_section] = "\n".join(buffer).strip()

            # Switch to new section
            current_section = new_section
            buffer = []
        else:
            # Append content to the current section
            if current_section:
                buffer.append(line)

    # Save last section
    if current_section and buffer:
        sections[current_section] = "\n".join(buffer).strip()

    return sections
