"""Fee planning with user-entered amounts. No fee is invented here."""

def total_cost(registration=0, exam_per_paper=0, papers=0, membership_per_year=0, years=1,
               tuition=0, material=0, travel=0, retakes=0, retake_fee=0, other=0):
    parts = {
        "Registration": registration,
        "Exam fees": exam_per_paper * papers,
        "Membership": membership_per_year * years,
        "Tuition": tuition,
        "Material": material,
        "Travel and centre costs": travel,
        "Retake scenario": retakes * retake_fee,
        "Other": other,
    }
    return sum(parts.values()), parts

def monthly_saving(total, months):
    if months <= 0:
        return total
    return total / months

def convert(amount, rate):
    if rate <= 0:
        return 0
    return amount / rate
