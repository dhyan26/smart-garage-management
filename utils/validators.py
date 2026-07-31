import re

def validate_email(email):
    if not email:
        return True  # Email is optional in some forms
    pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    if not phone:
        return False
    # Allow numbers, spaces, hyphens, plus sign
    pattern = r'^[+\d\s\-\(\)]{7,20}$'
    return re.match(pattern, phone) is not None

def validate_vin(vin):
    if not vin:
        return True
    return len(vin.strip()) >= 11 and len(vin.strip()) <= 17

def validate_license_plate(plate):
    if not plate:
        return False
    return len(plate.strip()) >= 2 and len(plate.strip()) <= 20
