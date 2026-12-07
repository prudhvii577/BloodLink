from datetime import timedelta

# Educational red-cell compatibility table (not clinical screening).
GIVES_TO = {
    'O-': ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'],
    'O+': ['O+', 'A+', 'B+', 'AB+'],
    'A-': ['A-', 'A+', 'AB-', 'AB+'],
    'A+': ['A+', 'AB+'],
    'B-': ['B-', 'B+', 'AB-', 'AB+'],
    'B+': ['B+', 'AB+'],
    'AB-': ['AB-', 'AB+'],
    'AB+': ['AB+'],
}

# Derive the reverse table rather than maintaining a second copy.
RECEIVES_FROM = {
    patient: [donor for donor, targets in GIVES_TO.items() if patient in targets]
    for patient in GIVES_TO
}
GROUPS = list(GIVES_TO)
COMPONENTS = ['Cryoprecipitate', 'Packed Red Cells', 'Plasma', 'Platelets', 'Whole Blood']
GAP = timedelta(days=90)


def choices(items):
    return [(item, item) for item in items]
