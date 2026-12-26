"""Simplified eligibility guidance. Always verify with the awarding body."""

EDUCATION_ORDER = {"School": 1, "Any": 1, "Undergraduate": 2, "Graduate": 3, "Professional": 4}

def check_eligibility(course, user_education, years_experience=0):
    needed = str(course.get("min_education", "Any"))
    level = str(course.get("level", ""))
    messages = []
    status = "Check official rules"
    if "School" in needed or needed == "Any":
        status = "Likely eligible to start"
        messages.append("Entry route appears open from school level or any background, subject to body rules.")
    elif "Graduate" in needed and user_education in ("Graduate", "Professional"):
        status = "Likely eligible to start"
        messages.append("Your education level matches the usual graduate entry route.")
    elif "Graduate" in needed:
        status = "May need degree or foundation route"
        messages.append("This route usually expects a degree, credits, or a foundation or preparatory route.")
    elif "Professional" in needed and user_education == "Professional":
        status = "Likely eligible to start"
        messages.append("Your professional background matches the usual entry expectation.")
    else:
        messages.append("Entry rules vary by prior subjects, credits, employer and country.")
    if level in ("Professional", "Specialist"):
        if years_experience <= 0:
            messages.append("Membership or licence may need work experience even if you can start studying now.")
        else:
            messages.append(f"You entered {years_experience} year(s) experience. Check whether the body accepts your role and supervisor.")
    messages.append("Check exemptions, subject prerequisites, English or maths rules, and registration deadlines on the official site.")
    return status, messages

def registration_checklist(course):
    name = course.get("name", "Course")
    body = course.get("awarding_body", "Awarding body")
    return [
        f"Open official {body} page for {name}",
        "Confirm eligibility with your exact education, subjects and marks",
        "Ask for exemptions in writing and note exemption fees",
        "Confirm total fees: registration, exam, membership, tuition, material, retake",
        "Confirm exam windows, centres or online proctoring, and last registration date",
        "Confirm practical training or work experience rules and approved supervisor",
        "Arrange ID, photo, transcripts, degree certificate and address proof",
        "Create student account only on official website",
        "Pay only through official payment page and save receipt",
        "Download syllabus, study guide, past papers and examiner reports",
        "Make study plan by subject and weekly hours",
        "Add exam and registration deadlines to calendar",
    ]
