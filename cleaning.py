import pandas as pd
import re
from datetime import datetime

def clean_column(value, col_type):
    if col_type == "name":
        return clean_name(value)
    if col_type == "relation name":
        return clean_relationName(value)
    elif col_type == "date":
        return clean_date(value)
    elif col_type == "phone":
        return clean_phone(value)
    elif col_type == "pan":
        return clean_pan(value)
    elif col_type == "pincode":
        return clean_pincode(value)
    elif col_type == "email":
        return clean_email(value)
    elif col_type == "equalities":
        return clean_equalities(value)
    return value

def clean_nameType(name):
    cleaned_name = re.sub(r'[^a-zA-Z\s]', '', name)
    cleaned_name = re.sub(r'[\s]{2,}', ' ', cleaned_name)
    cleaned_name = cleaned_name.strip()
    cleaned_name = re.sub(r'\(.*?\)', '', cleaned_name)
    
    for initial in ['Mr\\.', 'Miss\\.', 'Sri\\.', 'Mrs\\.', 'Ms\\.', 'Dr\\.']:
        cleaned_name = re.sub(initial, '', cleaned_name)

    titles = [r'\bMr\s', r'\bMrs\s', r'\bMs\s', r'\bDr\s', r'\bMiss\s', r'\bProf\s',r'\bSir\s', r'\bLady\s', r'\bCapt\s', r'\bCol\s']
    pattern = re.compile('|'.join(titles),re.IGNORECASE)
    cleaned_name = pattern.sub('',cleaned_name).strip()

    return cleaned_name.strip().lower()

relation_pattern = r'\s*(so|do|s o|d o)\s+'

def has_relation_pattern(full_name: str) -> bool:
    full_name = full_name.lower()
    return bool(re.search(relation_pattern, full_name))

def clean_name(name):
    if pd.isna(name):
        return name
    clean_name = clean_nameType(name)
    return re.split(relation_pattern, clean_name, maxsplit=1)[0].upper().strip() if has_relation_pattern(clean_name) else clean_name.upper()

def clean_relationName(name):
    if pd.isna(name):
        return name
    clean_name = clean_nameType(name)
    match = re.search(relation_pattern + r'(.+)',clean_name)
    return match.group(2).strip().upper() if match else clean_name.upper()

def clean_date(dob):
    dateFormats = ['%Y-%m-%d','%d-%m-%Y','%m-%d-%Y','%Y/%m/%d','%d/%m/%Y','%m/%d/%Y','%Y.%m.%d','%d.%m.%Y','%m.%d.%Y','%Y %m %d','%d %m %Y','%m %d %Y','%d-%b-%Y','%d-%b-%y','%d-%B-%Y','%d-%B-%y','%d/%b/%Y','%d/%b/%y','%d/%B/%Y','%d/%B/%y','%d.%b.%Y','%d.%b.%y','%d.%B.%Y','%d.%B.%y','%d %b %Y','%d %b %y','%d %B %Y','%d %B %y','%d-%m-%y','%y-%m-%d','%d/%m/%y','%y/%m/%d','%d.%m.%y','%y.%m.%d','%d %m %y','%y %m %d']
    for dateFormat in dateFormats:
        try:
            parsedDate = datetime.strptime(dob, dateFormat)
            if parsedDate.year < 100:
                if parsedDate.year + 2000 <=  datetime.now().year:
                    parsedDate = parsedDate.replace(year = parsedDate.year + 2000)
                else:
                    parsedDate = parsedDate.replace(year = parsedDate.year + 1900)
            if parsedDate.year < 1000 or parsedDate.month == 0 or parsedDate.day == 0:
                raise ValueError("Invalid date components")
            return parsedDate.strftime('%Y-%m-%d')
        except ValueError:
            continue
    return None

def clean_pan(pan):
    if pd.isna(pan):
        return pan
    cleaned_pan = re.sub(r'[^0-9a-zA-Z]', '', pan)
    match = re.compile(r'[A-Z]{5}\d{4}[A-Z]', re.IGNORECASE).search(cleaned_pan)
    if match:
        cleaned_pan = match.group()
        return cleaned_pan.upper()
    else:
        return None

def clean_phone(phone):
    if pd.isna(phone):
        return phone
    cleaned_phone = re.sub(r'\D', '', str(phone)).lstrip("0")
    if len(cleaned_phone) == 10 and cleaned_phone.startswith(('6','7','8','9')):
        return cleaned_phone
    elif len(cleaned_phone) == 12 and cleaned_phone.startswith('91'):
        return cleaned_phone[2:]
    return None

def clean_pincode(pincode):
    if pd.isna(pincode):
        return pincode
    cleaned_pin = re.sub(r'\D', '', str(pincode)).lstrip("0")
    return cleaned_pin if len(cleaned_pin)==6 else None

def clean_email(email):
    if pd.isna(email):
        return email
    # email_pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return email if re.match(email_pattern, email) else None

def clean_equalities(value):
    if pd.isna(value):
        return value
    cleaned_value = re.sub(r'[0-9a-zA-Z]', '', str(value))
    return cleaned_value if cleaned_value else None
