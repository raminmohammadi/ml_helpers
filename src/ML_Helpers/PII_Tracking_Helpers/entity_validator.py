import os
import re
import glob
import string, json

from deprecated import deprecated
from collections import Counter
from ..Common_Helpers.general import under_repair
from ..config import TAUSIGHT_LEXICONS_DIR, EMBEDDINGS_DIR

tausight_lexicons = {file.split("/")[-1].split('.')[0]:open(file, 'r').read().split() for file in list(glob.glob(TAUSIGHT_LEXICONS_DIR+"/*.txt"))}

clinicians_suffix = ["A.C.L.S.", "AMS", "C.C.P", "C.C.R.N.", "C.N.E.", "C.N.M.", "C.N.P.", "C.N.S.", 
                                "D.B.A.", "D.C.", "D.C.N.", "D.D.S.", "D.D.M.", "D.H.A.", "D.H.Ed.", 
                                "D.H.Sc.", "D.M.D.", "D.N.P.", "D.P.A.", "D.P.M.", "D.P.T.", "D.Psy.", 
                                "D.S.N.", "D.V.M.", "G.N.P", "LICSW", "M.D.", "MSW", "N.P.", "O.D.", "PAC", "P.A.L.S.", 
                                "P.M.H.N.P.", "Pharm.D.", "Psy.D.", "R.N", "R.N.", "L.P.N.", "L.V.N.", 
                                "NP", "PA", "DNP"]

clinicians_suffix = [x.lower() for x in clinicians_suffix]
clinicians_suffix = [x.replace('.', '') for x in clinicians_suffix]


def find_closest_to_center_index(term, word_list):
    """
    Find the index of the occurrence of a word in a given list that is closest to the center.
    If there are multiple occurrences, the index closest to the center is returned.
    If the word is not found, a ValueError is raised.

    Args:
        term (str): The word to find in the list.
        word_list (list): The list in which to search for the word.

    Returns:
        int: The index of the occurrence closest to the center of the list.
             Raises a ValueError if the word is not found.
    
    Example:
        >>> word_list = ["apple", "banana", "cherry", "apple", "date", "apple"]
        >>> term = "apple"
        >>> find_closest_to_center_index(word, word_list)
        3
    """
    # Find all occurrences of the word in the list
    indices = [i for i, w in enumerate(word_list) if w == term]
    
    # Raise ValueError if the word is not found
    if not indices:
        raise ValueError(f"The word '{term}' was not found in the list.")

    if not term.isalpha():
        return False
    
    # Calculate the center index of the list
    center_index = len(word_list) // 2
    
    # Find the index closest to the center
    closest_index = min(indices, key=lambda x: abs(x - center_index))
    
    return closest_index

# Function for Address Validation


def containsState(term: str) -> bool:
    """
    Check if the given term contains any U.S. state abbreviation or full name.

    Parameters:
    term (str): The term to check.

    Returns:
    bool: True if the term contains a state abbreviation or full name, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    if not term.isalpha():
        return False
    pattern = r'(?i)\b(al|ky|oh|ak|la|ok|az|me|or|ar|md|pa|as|ma|pr|ca|mi|ri|co|mn|sc|ct|ms|sd|de|mo|tn|dc|mt|tx|fl|ne|tt|ga|nv|ut|gu|nh|vt|hi|nj|va|id|nm|vi|il|ny|wa|in|nc|wv|ia|nd|wi|ks|mp|wy|alabama|kentucky|ohio|alaska|louisiana|oklahoma|arizona|maine|oregon|arkansas|maryland|pennsylvania|american samoa|massachusetts|puerto rico|california|michigan|rhode island|colorado|minnesota|south carolina|connecticut|mississippi|south dakota|delaware|missouri|tennessee|district of columbia|montana|texas|florida|nebraska|trust territories|georgia|nevada|utah|guam|new hampshire|vermont|hawaii|new jersey|virginia|idaho|new mexico|virgin islands|illinois|new york|washington|indiana|north carolina|west virginia|iowa|north dakota|wisconsin|kansas|northern mariana islands|wyoming)\b'
    return bool(re.search(pattern, term))


def containsCities(term: str) -> bool:
    """
    Check if the given term contains any city name from a predefined list.

    Parameters:
    term (str): The term to check.

    Returns:
    bool: True if the term contains any city name from the list, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    if not term.isalpha():
        return False
        
    cities = "|".join(tausight_lexicons['addresses'])
    pattern = fr'(?i)\b({cities})\b'
    results = re.findall(pattern, term)
    return any(x != '' for x in results)


def containsCounties(term: str) -> bool:
    """
    Check if the given term contains any county name from a predefined list.

    Parameters:
    term (str): The term to check.

    Returns:
    bool: True if the term contains any county name from the list, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    if not term.isalpha():
        return False
    
    counties = "|".join(tausight_lexicons['counties'])
    pattern = fr'(?i)\b({counties})\b'
    results = re.findall(pattern, term)
    return any(x != '' for x in results)


def containsZip(term: str) -> bool:
    """
    Check if the given term contains any ZIP code from a predefined list.

    Parameters:
    term (str): The term to check.

    Returns:
    bool: True if the term contains any ZIP code from the list, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")

    if re.search(r'[a-zA-Z]', term):
        return False
    
    zipcodes = "|".join(tausight_lexicons['zipcodes'])
    pattern = fr'(?i)\b({zipcodes})\b'
    results = re.findall(pattern, term)
    return any(x != '' for x in results)


def containsCountries(term: str) -> bool:
    """
    Check if the given term contains any country name from a predefined list.

    Parameters:
    term (str): The term to check.

    Returns:
    bool: True if the term contains any country name from the list, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")

    if not term.isalpha():
        return False
    
    countries = "|".join(tausight_lexicons['countries'])
    pattern = fr'(?i)\b({countries})\b'
    results = re.findall(pattern, term)
    return any(x != '' for x in results)


def isCityWithSuffix(term: str) -> bool:
    """
    Check if the given term is a city name that ends with any of the predefined suffixes.

    Parameters:
    term (str): The term to check.

    Returns:
    bool: True if the term ends with any of the city suffixes and is longer than the suffix, False otherwise.
    """
    # Check if the term ends with any suffix from the predefined list
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    term = term.replace('-','')

    if term.isalpha():
        return any([term.endswith(suffix) and len(term) > len(suffix) for suffix in tausight_lexicons['city_suffixes']])
    return False

def isCityWithPrefix(term: str) -> bool:
    """
    Check if the given term is a city name that starts with any of the predefined prefixes.

    Parameters:
    term (str): The term to check.

    Returns:
    bool: True if the term starts with any of the city prefixes and is longer than the prefix, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")

    term = term.replace('-', '')

    if term.isalpha():
        # Check if the term starts with any prefix from the predefined list
        return any([term.startswith(prefix) and len(term) > len(prefix) for prefix in tausight_lexicons['city_prefixes']])
    return False


@deprecated(reason="This function is not being used anymore.")
def check_cities(terms: list, city_prefixes: list, city_suffixes: list) -> bool:
    """
    Check if any term in the given list matches known city prefixes or suffixes, 
    based on the provided entity value.

    Parameters:
    terms (list): A list of terms to check. Expected to have three elements,
                  where terms[0] and terms[2] will be checked against the city prefixes
                  and suffixes respectively.
    city_prefixes (list): A list of known city prefixes.
    city_suffixes (list): A list of known city suffixes.

    Returns:
    bool: True if terms[0] matches any city prefix or terms[2] matches any city suffix,
          False otherwise.
    """
    if not isinstance(terms, list):
        raise TypeError(f"Input must be a list, but got {type(terms).__name__} instead.")
    
    if not isinstance(city_prefixes, list):
        raise TypeError(f"Input must be a list, but got {type(city_prefixes).__name__} instead.")

    if not isinstance(city_suffixes, list):
        raise TypeError(f"Input must be a list, but got {type(city_suffixes).__name__} instead.")

    if len(terms) <=1 :
        return False
    
    # Check if the first term matches any city prefix
    if terms[0] in city_prefixes:
        return True
    # Check if the third term matches any city suffix
    if terms[2] in city_suffixes:
        return True
    return False


def isAddress(term, far_neighboors: str) -> bool:
    """
    Determine if the given term is related to an address, including state, city, county,
    ZIP code, or country information.

    Parameters:
    term (str): string idicating the term found with entity ADDRESS
    far_neighboors (str): string containing 5 terms before and 5 terms after the ADDRESS entity found.

    Returns:
    bool: True if the term is related to an address or contains relevant state, city, 
          county, ZIP code, or country information, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")

    if not isinstance(far_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(far_neighboors).__name__} instead.")

    pattern = r'\d+[ ](?:[A-Za-z0-9.-]+[ ]?)+(?:Avenue|Lane|Road|Boulevard|Drive|Street|Ave|Dr|Rd|Blvd|Ln|St)?'
    term = term.replace('-', '')

    # Check for address-related patterns
    if re.search(pattern, far_neighboors):
        return True
    elif containsCities(far_neighboors) or containsZip(term) or containsCountries(far_neighboors):
        return True  
    elif isCityWithSuffix(term) or isCityWithPrefix(term) or term in tausight_lexicons['street_suffixes']:
        return True
    return False


def is_Ethnicity(term: str) -> bool:
    """
    Check if a given term represents an ethnicity.

    Args:
        term (str): The term to check.

    Returns:
        bool: True if the term is an ethnicity, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")

    if not term.isalpha():
        return False

    if term.lower() in tausight_lexicons['Nationalities']:
        return True
    return False


def is_valid_email(term: str) -> bool:
    """
    Validate if a given term is a valid email address.

    Args:
        term (str): The term to check.

    Returns:
        bool: True if the term is a valid email address, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    if term.isnumeric():
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+(\.[a-zA-Z]{2,})?$'
    if re.match(pattern, term) is not None:
        return True
    return False


@under_repair
def is_valid_plate(term: str) -> bool:
    """
    Validate if a given term is a valid license plate number.

    Args:
        term (str): The term to check.

    Returns:
        bool: True if the term is a valid license plate number, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    pattern = r"\b([A-Z0-9]{1,7}|[A-Z]{1,3}[- ]?[0-9]{1,4}|[0-9]{1,4}[- ]?[A-Z]{1,3})\b"

    if not term.isalnum():
        return False
        
    if len(term) < 5:
        return False
    if re.match(pattern, term):
        return True
    return False


def is_job_title(term: str) -> bool:
    """
    Check if a given term is a job title.

    Args:
        term (str): The term to check.

    Returns:
        bool: True if the term is a job title, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    if not term.isalpha():
        return False

    pattern = r'(?i)\b(junior|tem lead|leader|assistant|fellow|associate|chief|director|manager|engineer|developer|analyst|consultant|specialist|officer|administrator|technician|coordinator|supervisor|architect|designer|strategist|planner|scientist|instructor|teacher|professor|advisor|auditor|trainer|executive|representative|clerk|worker|operator|staff|doctor|physician|nurse|surgeon|dentist|pharmacist|therapist|optometrist|podiatrist|radiologist|oncologist|cardiologist|neurologist|psychiatrist|psychologist|chiropractor|pathologist|anesthesiologist|gynecologist|pediatrician|dermatologist|urologist|gastroenterologist|endocrinologist|hematologist|immunologist|nephrologist|orthopedist|pulmonologist|rheumatologist|virologist|geneticist|toxicologist|microbiologist|nutritionist|dietitian|midwife|paramedic|EMT|medical|healthcare|clinical)\b'
    if re.search(pattern, term, re.IGNORECASE) is not None:
        return True
    return False


@under_repair
def is_valid_phone(term: str) -> bool:
    """
    Validate if a given term is a valid phone number.

    Args:
        term (str): The term to check.

    Returns:
        bool: True if the term is a valid phone number, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")

    pattern = r'^\s*[:#]?\s*(?:\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4})\s*$'
    if re.match(pattern, term):
        return True
    return False


def is_patient_phone(text):
    """
    Check if any of the specified terminology exists within a given string.
    
    The function searches for the presence of terms related to patients, family members, and contact information 
    such as 'patient', 'son', 'daughter', 'emergency contact', 'cell', 'home phone', and others.
    
    Parameters:
    text (str): The input string to be searched.
    
    Returns:
    bool: True if any of the specified terms are found in the input string, False otherwise.
    """
    if not isinstance(text, str):
        raise TypeError(f"Input must be a string, but got {type(text).__name__} instead.")

    # List of terms to search for
    terms = [
        r'\bpatient\b', r'\bson\b', r'\bdaughter\b', r'\bemergency contact\b', r'\bhome\b',
        r'\bcell\b', r'\bhome phone\b', r'\bcontact\b', r'\bspouse\b', r'\bbrother\b',
        r'\bfather\b', r'\bmother\b', r'\bfamily\b', r'\bguardian\b', r'\bsister\b',
    ]
    
    # Combine all terms into a single regex pattern
    pattern = re.compile('|'.join(terms), re.IGNORECASE)
    
    # Search for any of the terms in the input text
    return bool(pattern.search(text))


def is_clinicians_phone(text):
    """
    Check if any of the specified terminology exists within a given string.
    
    The function searches for the presence of terms related to clinicians' titles, medical abbreviations, and 
    contact information such as 'pcp', 'doctor', and others.
    
    Parameters:
    text (str): The input string to be searched.
    
    Returns:
    bool: True if any of the specified terms are found in the input string, False otherwise.
    """
    if not isinstance(text, str):
        raise TypeError(f"Input must be a string, but got {type(text).__name__} instead.")

    # List of terms to search for
    terms = [
        r'\bpcp\b', r'\bdoctor\b', r'\bnurse\b', r'\bmanager\b',
        r'\bphysician\b',
        r'\bA\.C\.L\.S\.\b', r'\bAMS\b', r'\bC\.C\.P\b', r'\bC\.C\.R\.N\.\b', r'\bC\.N\.E\.\b',
        r'\bC\.N\.M\.\b', r'\bC\.N\.P\.\b', r'\bC\.N\.S\.\b', r'\bD\.B\.A\.\b', r'\bD\.C\.\b',
        r'\bD\.C\.N\.\b', r'\bD\.D\.S\.\b', r'\bD\.D\.M\.\b', r'\bD\.H\.A\.\b', r'\bD\.H\.Ed\.\b',
        r'\bD\.H\.Sc\.\b', r'\bD\.M\.D\.\b', r'\bD\.N\.P\.\b', r'\bD\.P\.A\.\b', r'\bD\.P\.M\.\b',
        r'\bD\.P\.T\.\b', r'\bD\.Psy\.\b', r'\bD\.S\.N\.\b', r'\bD\.V\.M\.\b', r'\bG\.N\.P\b',
        r'\bLICSW\b', r'\bM\.D\.\b', r'\bMSW\b', r'\bN\.P\.\b', r'\bO\.D\.\b', r'\bPAC\b',
        r'\bP\.A\.L\.S\.\b', r'\bP\.M\.H\.N\.P\.\b', r'\bPharm\.D\.\b', r'\bPsy\.D\.\b',
        r'\bR\.N\b', r'\bR\.N\.\b', r'\bL\.P\.N\.\b', r'\bL\.V\.N\.\b', r'\bNP\b', r'\bPA\b',
        r'\bDNP\b', r'\bPOT\b'
    ]
    
    # Combine all terms into a single regex pattern
    pattern = re.compile('|'.join(terms), re.IGNORECASE)
    
    # Search for any of the terms in the input text
    return bool(pattern.search(text))


def find_driver_license_patterns(text: str) -> bool:
    """
    Check if a given text contains driver license related keyterms.

    Args:
        text (str): The text to check.

    Returns:
        bool: True if the text contains driver license related keyterms, False otherwise.
    """
    if not isinstance(text, str):
        raise TypeError(f"Input must be a string, but got {type(text).__name__} instead.")

    regex_pattern = r'\b(?:driver[- _]?license|driving[- _]?licence|driving[- _]?permit|driver[- _]?permit|license[- _]?number|license[- _]?id|lic[- _]?num|id[- _]?number|lic[- _]?no|id[- _]?no|lic[- _]?id|lic[- _]?code|permit[- _]?number|permit[- _]?id|permit[- _]?code|driver\'?s?[- _]?license)\b'
    if re.search(regex_pattern, text, re.IGNORECASE):
        return True
    return False


def is_driver_license_number(term: str, far_neighboors: str) -> bool:
    """
    Validate if a given license number matches the format of a driver's license number.

    Args:
        term (str): The license number to check.
        far_neighboors (str): The surrounding text to check for context.

    Returns:
        bool: True if the license number matches the format of a driver's license number and the surrounding text contains driver license related keyterms, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    if not isinstance(far_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(far_neighboors).__name__} instead.")

    regex_pattern = r'\b(?:\d{1,7}|[A-Z]\d{6}|[A-Z]\d{8}|\d{9}|[A-Z]\d{7}|[A-Z]\d{3}[A-Z]{3}\d|\d{11}|[A-Z]\d{3}[A-Z]{4}|[A-Z]\d{4}[A-Z]{2}\d|\d{13}|[A-Z]\d{6}[A-Z]{3}|[A-Z]{2}\d{3}[A-Z]\d{5}|[A-Z]\d{14}|\d{12}|[A-Z]\d{12}|\d{8}|[A-Z]\d{8}|\d{10}|[A-Z]\d{9})\b'
    if re.match(regex_pattern, term):
        if find_driver_license_patterns(far_neighboors):
            return True
    return False


def isDOB(text):
    """
    Checks if the given text contains any indication of a date of birth.

    The function searches for various common patterns that indicate a date of birth,
    such as "DOB", "d.o.b", "date of birth", "was born on", and "birth date".
    It returns True if any of these patterns are found in the text, and False otherwise.

    Args:
        text (str): The text to search for date of birth indications. Last term of this 
                    string should be the date.

    Returns:
        bool: True if any indication of a date of birth is found, False otherwise.
    """
    if not isinstance(text, str):
        raise TypeError(f"Input must be a string, but got {type(text).__name__} instead.")

    # Regular expression pattern to match various date of birth indications
    pattern = r'\b(?:d\.o\.b|D\.O\.B|DOB|date of birth|was born on|birth\s*date)\b'
    
    # Perform the search using the regex pattern
    match = re.search(pattern, text, re.IGNORECASE)
    
    # Return True if a match is found, otherwise False
    return bool(match)


def isDate(term: str) -> bool:
    """
    Check if a given term represents a date.

    Args:
        term (str): The term to check.

    Returns:
        bool: True if the term represents a date, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    # Check for dates in the format with slashes
    if '/' in term:
        terms = term.split('/')
        if all(x.isdigit() for x in terms):
            if len(terms) == 3:
                if len(terms[2]) == 2:
                    terms[2] = '20' + terms[2]
                if int(terms[0]) > 12 or int(terms[1]) > 31 or int(terms[2]) < 1500 or int(terms[2]) > 2100:
                    return False
                return True
            elif len(terms) == 2:
                if int(terms[0]) > 12 or int(terms[1]) > 31:
                    return False
                return True

        # Check for a general date pattern
        pattern = r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{1,4}|\d{1,2}[/-]\d{1,2}|\d{1,2}[/-]\d{1,4})\b"
        if re.search(pattern, term):
            return True
        return False
    
    elif '-' in term:
        terms = term.split('-')
        if all(x.isdigit() for x in terms):
            if len(terms) == 3:
                if len(terms[0]) == 4:
                    terms = [terms[1], terms[2], terms[0]]
                elif len(terms[2]) == 2:
                    terms[2] = '20' + terms[2]
                if int(terms[0]) > 12 and int(terms[1]) <= 12:
                    terms = [terms[1], terms[0], terms[2]]
                if int(terms[0]) > 12 or int(terms[1]) > 31 or int(terms[2]) < 1500 or int(terms[2]) > 2100:
                    return False
                return True
            elif len(terms) == 2:
                if int(terms[0]) > 12 or int(terms[1]) > 31:
                    return False
                return True

        # Check for a general date pattern
        pattern = r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{1,4}|\d{1,2}[/-]\d{1,2}|\d{1,2}[/-]\d{1,4})\b"
        if re.search(pattern, term):
            return True
        return False

    # Check for dates with month names
    if re.search(r'(?i)\b(january|jan|february|feb|march|mar|april|apr|may|june|jun|july|jul|august|aug|september|sept|sep|october|oct|november|nov|december|dec|winter|summer|fall|spring|sunday|monday|tuesday|wednesday|thursday|friday|saturday)\b', term):
        return True

    # Check for a year between 1930 and 2035
    if term.isdigit() and 1930 < int(term) < 2035:
        return True

    return False


def isAge(close_neighboors: str) -> bool:
    """
    Check if the term contains an age-related phrase.

    Args:
        close_neighbors (str): The string to check.

    Returns:
        bool: True if the term contains an age-related phrase, False otherwise.
    """
    if not isinstance(close_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(close_neighboors).__name__} instead.")
   
    if close_neighboors.split()[4].lower() == 'age' and close_neighboors.split()[5].lower().endswith('y'):
        return True
    
    if close_neighboors.split()[5].isnumeric() and (close_neighboors.split()[6].lower() in ['y/o'] or\
                                                     any([" ".join(close_neighboors.lower().split()[6:8]) == x for x in ['year old', 'years old']])):
        return True
    
    pattern = r"(?i)(?:(?:patient age is|patient is|he is|she is|is|patient age\s*:|p age\s*:|age\s*:)?)\D*(\b\d{1,2}\b)(?:\s*(?:y(?:ears?)?\s*old|year\s*old|y/o|yo|y\.o\.|yrs))(?!\w*(?:\W\w*){0,1}\d)"
    return bool(re.search(pattern, close_neighboors))


def isMRN(close_neighboors: str) -> bool:
    """
    Check if the term is a Medical Record Number (MRN).

    Args:
        x (str): The string to check.

    Returns:
        bool: True if the term is an MRN, False otherwise.
    """
    if not isinstance(close_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(close_neighboors).__name__} instead.")
    
    pattern = r"(?i)patient\s+\b\w*\b\s*(?:id|number)\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)|encounter\s*(?:id|number|#)\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)|medical\s+record\s*(?:id|number|#)\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)|MR\s*(?:N|#)\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)|csn\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)?|account number\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)?|patient\s+account\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)"
    return bool(re.findall(pattern, close_neighboors))


def isName(term):
    """
    Verifies if the term is a name by checking if it contains only alphabetic characters.
    This function should be called in conjunction with other functions like isClinicians and isPatient.
    
    Args:
        term (str): The term to verify.
    
    Returns:
        bool: True if the term contains only alphabetic characters, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    return bool(re.match(r'^[A-Za-z]+$', term))


def is_valid_url(term: str) -> bool:
    """
    Check if the term is a valid URL.

    Args:
        term (str): The string to check.

    Returns:
        bool: True if the term is a valid URL, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    pattern = r'^(?:(?:https?|ftp):\/\/)?(?:www\.)?[a-zA-Z0-9-]+\.[a-zA-Z]{2,3}$'
    return bool(re.match(pattern, term))


def isGender(term: str) -> bool:
    """
    Check if the term is gender-related.

    Args:
        term (str): The string to check.

    Returns:
        bool: True if the term is gender-related, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    pattern = r"(?i)\b(f|m|binary|queer|male|female|man|woman|agender|bigender|transgender)\b"
    return bool(re.search(pattern, term))


def is_marital_status(term):
    """
    Check if the given term is related to marital status.

    Parameters:
    term (str): The term to check.

    Returns:
    bool: True if the term is related to marital status, False otherwise.
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    # Define a list of common marital status terms
    marital_status_terms = {
        'married', 'single', 'divorced', 'widowed', 'widow', 'separated', 'engaged', 'partnered'
    }
    
    # Check if the term is in the list of marital status terms
    return term.lower() in marital_status_terms


def is_valid_credit_card(term):
    """
    params:
    - x (str or int): column value i.e., card number
    
    does: validating credit card using luhn algorithm
    returns(bool): True if credit card number is valid
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    digits = [int(digit) for digit in str(term) ]
    
    for i in range(len(digits) - 2, -1, -2):
        digits[i] *= 2
        digits[i] = digits[i] - 9 if digits[i] > 9 else digits[i]
    
    return sum(digits) % 10 == 0

    
def is_creditcard_number(term):
    """
    identify credit card number if they are valid via testing luhn algorithm
    
    params:
    - x (str or int): column value
    
    does: identify credit card number
    - Visa: All Visa card numbers start with a 4. New cards have 16 digits. Old cards have 13.
    - MasterCard: MasterCard numbers either start with the numbers 51 through 55 or with the numbers 2221 through 2720. All have 16 digits.
    - American Express: American Express card numbers start with 34 or 37 and have 15 digits.
    - Diners Club: Diners Club card numbers begin with 300 through 305, 36 or 38. All have 14 digits. There are Diners Club cards that begin with 5 and have 16 digits. These are a joint venture between Diners Club and MasterCard, and should be processed like a MasterCard.
    - Discover: Discover card numbers begin with 6011 or 65. All have 16 digits.
    - JCB: JCB cards beginning with 2131 or 1800 have 15 digits. JCB cards beginning with 35 have 16 digits.
    return (bool): True if credit card number
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.")
    
    patterns = r'^(?:4[0-9]{12}(?:[0-9]{3})?|(?:5[1-5][0-9]{2}|222[1-9]|22[3-9][0-9]|2[3-6][0-9]{2}|27[01][0-9]|2720)[0-9]{12}|3[47][0-9]{13}|3(?:0[0-5]|[68][0-9])[0-9]{11}|6(?:011|5[0-9]{2})[0-9]{12}|(?:2131|1800|35\d{3})\d{11}|81[0-7][0-1][0-9]{12})$'
    
    try:
        term = str(term) .replace('-', '').replace(' ', '').replace('.', '')
        if re.search(patterns, str(term)):
            if is_valid_credit_card(term):
                return True
        return False
    except:
        return False
    

@under_repair  # sentence dese only need to contain the term and word after not all
def is_organization(term, sentence):
    """
    Check if the given term in the sentence is referring to an organization, focusing on healthcare-related references.

    Parameters:
    term (str): The term to check.
    sentence (str): The sentence containing the term.

    Returns:
    bool: True if the term refers to an organization in the context of the sentence, False otherwise.
    
    """
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.") 

    if not isinstance(sentence, str):
        raise TypeError(f"Input must be a string, but got {type(sentence).__name__} instead.")
      
    # Define a list of common medical terms
    medical_terms = [
        'pharmacy', 'icu', 'urology', 'pacu', 'coronary care', 'pediatrics', 'neonatology',
        'cardiology', 'geriatrics', 'nephrology', 'gynaecology', 'burn',
        'outpatient department', 'oncology', 'nicu', 'orthopedics', 'neurology',
        'psychiatry', 'allergy', 'anesthesiology', 'cardiothoracic surgery', 'dermatology',
        'endocrinology', 'gastroenterology', 'hematology', 'infectious diseases',
        'internal medicine', 'neurosurgery', 'obstetrics', 'ophthalmology',
        'orthopedic surgery', 'pulmonology', 'radiology', 'rheumatology',
        'sports medicine', 'surgery', 'thoracic surgery', 'hospital'
    ]
    
    # Define a list of organizational terms that should follow the medical terms
    organizational_follow_criteria = ['org', 'organization', 'department', 'clinic',
                                       'center', 'hospital', 'store', 'office', 'pharmacy']

    # Normalize and split the sentence
    sentence_lower = sentence.lower()
    terms_in_sentence = sentence_lower.split()

    # Check if the term is in the list of medical terms
    if term.lower() in medical_terms:
        for i, w in enumerate(terms_in_sentence):
            if w == term.lower():
                # Check the next term
                if i + 1 < len(terms_in_sentence):
                    next_term = terms_in_sentence[i + 1]
                    if next_term in organizational_follow_criteria:
                        return True

    return False


def isPatient(close_neighboors, far_neighboors):
    """
    does: verifies if the term is related to a patient
    """    
    if not isinstance(close_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(close_neighboors).__name__} instead.") 

    if not isinstance(far_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(far_neighboors).__name__} instead.")

    # pattern = r"(?i)\b(patient name|patient profile|name\s*:|patient\s*:|pt name|first name|last name|f name|first name:|pt name:|patient name:|p\.t\.name:)\s*[:\s]+(\S+)(?:\s+(\S+))?"
    pattern = r"(?i)\b(?:patient name|patient profile|emergency contact|name|patient|pt name|first name|firstname|lastname|last name|f name|p\.t\.name)\s*[:=]\s*(\S+)(?:\s+(\S+))?"
    if re.search(pattern, close_neighboors):
        return True
    elif isMRN(far_neighboors):
        return True
    elif isDOB(close_neighboors):
        return True
    elif isAge(close_neighboors):
        return True        
    return False


def isRelatives(close_neighboors):
    """
    does: verifies if the term is related to a patient relatives
    """  
    if not isinstance(close_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(close_neighboors).__name__} instead.")

    # Define the regex pattern
    pattern = r'\b(sister|brother|daughter|husband|next of kin/ contact|emergency contact|wife|neighbor|spouse)\b(?:\s+(name(?:\s*\w*)?)|:|\s*)?'

    # Search for the pattern in the text
    match = re.search(pattern, close_neighboors, re.IGNORECASE)

    # Return True if there's a match, otherwise False
    return bool(match)


def isClinicians(term, close_neighboors):
    """
    does: verifies if the term is related to a clinicians
    """    
    if not isinstance(term, str):
        raise TypeError(f"Input must be a string, but got {type(term).__name__} instead.") 

    if not isinstance(close_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(close_neighboors).__name__} instead.")

    terms = close_neighboors.split()
    term_idx = find_closest_to_center_index(term, terms)
    for j in range(1, int(len(terms) // 2)):
        if j == 1 and terms[term_idx - j].lower().replace('.', "").replace(":", "").replace("-", "") in clinicians_suffix:
            return True
        elif term_idx - j >= 0 and terms[term_idx - j].lower().replace('.', "").replace(":", "").replace("-", "") in ['dr', 'nurse', 'attending',
                                                                                            'pcp', 'sales', 'referring',
                                                                                             'by',
                                                                                            'physician', 'doctor', 'signing']:
            return True
        elif terms[term_idx + j].lower().replace('.', "").replace(":", "").replace("-", "") in clinicians_suffix:
            return True
        
    return False


def split_text(text):
    # Regular expression to capture groups of digits and letters
    pattern = r'(\d+)([A-Za-z]+)?(?:\((.*?)\))?'
    match = re.match(pattern, text)

    if not isinstance(text, str):
        raise TypeError(f"Input must be a string, but got {type(text).__name__} instead.")

    if match:
        return match.groups()
    else:
        return None


def valid_entity(term_: str, close_neighboors:str, medium_neighboors: str, far_neighboors: str, entities: str , tausight_lexicons: dict) -> bool:
    """
    Validates if a given term fits the expected format for a specified entity type.

    This function checks if the provided term is valid based on its type (e.g., NAME, PHONE, EMAIL) and the context 
    provided by surrounding terms. It utilizes various validation functions and checks against predefined dictionaries 
    to determine the validity of the term.

    Parameters:
    term (str): The term to validate.
    close_neighboors (str): A string containing the main term and its surrounding 5 terms before and 5 terms after 
                            (e.g., 'X X X X X term X X X X X').
    far_neighboors (str): A string containing the main term and its surrounding 10 terms before and 10 terms after.
    entities (list): The type of entity to validate against for the word before and current word (e.g., 'NAME', 'PHONE', 'EMAIL').
    tausight_lexicons (dict): A dictionary where the values are lists of terms used for validation.

    Returns:
    bool: True if the term is valid according to the specified entity type and context, False otherwise.

    Notes:
    - The function uses predefined sets of terms and patterns for validation, including names, medical terms, and more.
    - Validation checks include regex patterns for special characters, alphabets, and format-specific checks for 
      phone numbers, dates, emails, and other entities.
    - The function assumes that 'tausight_lexicons' and other helper functions used for validation are defined elsewhere 
      in the code.
    """
    entity = entities[-1]
    prev_entity = entities[0]
    if not isinstance(term_, str):
        raise TypeError(f"Input must be a string, but got {type(term_).__name__} instead.") 
    
    if not isinstance(close_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(close_neighboors).__name__} instead.") 
    
    if not isinstance(medium_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(medium_neighboors).__name__} instead.") 

    if not isinstance(far_neighboors, str):
        raise TypeError(f"Input must be a string, but got {type(far_neighboors).__name__} instead.")
    
    if not isinstance(entity, str):
        raise TypeError(f"Input must be a string, but got {type(entity).__name__} instead.")
    
    if not isinstance(tausight_lexicons, dict):
        raise TypeError(f"Input must be a dict, but got {type(tausight_lexicons).__name__} instead.")

    term = term_.lower()
    validated_entity = None
    
    english_languages_grammer_terms = {key: tausight_lexicons[key] for key in ['adjectives', 'verbs', 'Adverbs',
                                                                                'common_english_terms']}
    
    medical_terms = {key: tausight_lexicons[key] for key in ['icds_unigram', 'icds_bigram',
                                                            'icds_trigram', 'Drugs']}
    
    if term in tausight_lexicons['hospitals'] or entity == 'HOSPITALS':
        return True, 'HOSPITALS'
                                                                        
    # Iterate through each list in the dictionary and check for the term
    elif any(term in term_list for term_list in list(english_languages_grammer_terms.values()) + clinicians_suffix):
        return False, validated_entity

    elif any(term in term_list for term_list in medical_terms.values() or term.endswith('ing')):
        return False, validated_entity
    
    elif term in tausight_lexicons['Languages'] or entity == 'LANGUAGE':
        return True, 'LANGUAGE' 

    if entity in ['PATIENT', 'CLINICIANS']:
        return True, entity

    # Regex pattern to match any non-alphanumeric character,
    # first check if special character exist then
    # check if number exist 
    elif entity in ['NAME', 'ADDRESS', 'ORG', 'PROFESSION', 'GENDER'] and\
          (bool(re.search(r'[^\w\s]', (term))) or\
            bool(re.search(r'^(?=.*[a-zA-Z])(?=.*\d)[a-zA-Z\d]+$', term))):
            if entity != 'GENDER' and len(term) <= 2:
                return False, validated_entity
            return False, validated_entity
    
    # Regex pattern to match any alphabetic character
    elif entity in ['MRN', 'SSN', 'DOB', 'PHONE', 'PATIENT_PHONE'] and bool(re.search(r'[a-zA-Z]', term.split('(')[0])):
        return False, validated_entity
    
    # Check Individual Elements
    
    elif entity in ['NAME', 'FIRST_NAME', 'LAST_NAME']:
        if isName(term)  and term in tausight_lexicons['names']: 
            if prev_entity == 'CLINICIANS':
                return True, 'CLINICIANS'
            if isClinicians(term_, medium_neighboors):
                return True, 'CLINICIANS'
            elif isPatient(medium_neighboors, far_neighboors):
                return True, 'PATIENT' + "_" + entity
            elif isRelatives(close_neighboors):
                return True, 'PATIENT_RELATIVES'
            return True, 'NAME' 
        elif isName(term):
            if prev_entity == 'CLINICIANS':
                return True, 'CLINICIANS'
            if isClinicians(term_, medium_neighboors):
                return True, 'CLINICIANS'
            elif isPatient(medium_neighboors, far_neighboors):  # might need to come before above
                return True, 'PATIENT' + "_" + entity
            elif isRelatives(close_neighboors):
                return True, 'PATIENT_RELATIVES'
        else:
            terms = close_neighboors.split()
            term_idx = find_closest_to_center_index(term, terms)

            if isName(terms[term_idx - 1]) and terms[term_idx - 1].lower() in tausight_lexicons['names']:
                return True, 'NAME'
            elif isName(terms[term_idx + 1]) and terms[term_idx + 1].lower() in tausight_lexicons['names']:
                return True, 'NAME'
            elif  terms[term_idx - 1].lower() in ['ms.', 'dr.', 'mr', 'ms']:
                return True, 'NAME'
        return False, validated_entity

    elif entity == 'ID':
        if term.isalpha() or re.search(r'[^a-zA-Z0-9]', term):
            return False, validated_entity
        return True, 'ID'
  
    elif entity == 'PHONE':
        if is_valid_phone(term):
            terms = far_neighboors.split()
            term_idx = find_closest_to_center_index(term, terms)
            terms_up_to_target = terms[:term_idx + 1]
            close_neighboors = ' '.join(terms_up_to_target)

            if is_clinicians_phone(close_neighboors):
                return True, 'CLINICIANS_PHONE'
            if is_patient_phone(close_neighboors) and not isClinicians(term_, far_neighboors):
                return True, 'PATIENT_PHONE'
            else:
                return True, 'PHONE'
        return False, validated_entity

    elif entity == 'ZIPCODE':
        if containsZip(term):
            return True, 'ZIPCODE'
        return False, validated_entity

    elif entity == 'ADDRESS':
        if isAddress(term, far_neighboors):
            return True, 'ADDRESS'
        return False, validated_entity

    elif entity == 'AGE':
        if term.isnumeric():
            if int(term) > 100:
                return False, validated_entity
        if isAge(medium_neighboors):
            return True, 'AGE'
        return False, validated_entity

    elif entity in ['DATE', 'DOB']:
        if isDate(term):
            terms = medium_neighboors.split()
            term_idx: int = find_closest_to_center_index(term_, terms)
            terms_up_to_target = terms[term_idx - 3:term_idx + 4]
            close_neighboors = ' '.join(terms_up_to_target)
            if isDOB(close_neighboors):
                return True, 'DOB'
            else:
                return True, 'DATE'
        return False, validated_entity
    
    elif entity == 'EMAIL':
        if is_valid_email(term):
            return True, 'EMAIL'
        return False, validated_entity

    elif entity == 'SSN':
        if term.isalpha() or re.search(r'[^0-9-]', term) or len(term.replace('-', '')) != 9:
            return False, validated_entity
        return True, 'SSN'

    elif entity == 'PLATE_NUMBER':
        if is_valid_plate(term):
            return True, 'PLATE_NUMBER'
        return False, validated_entity

    elif entity == 'PROFESSION':
        if is_job_title(term):
            return True, 'PROFESSION'
        return False, validated_entity

    elif entity == 'GENDER':
        if isGender(term):
            return True, 'GENDER'
        return False, validated_entity
    
    elif entity == 'MARITIAL_STATUS':
        if is_marital_status(term):
            return True, 'MARITIAL_STATUS'
        return False, validated_entity

    elif entity == 'CREDIT_CARD':
        if is_creditcard_number(term):
            return True, 'CREDIT_CARD'
        return False, validated_entity

    elif entity == 'ORG':
        if is_organization(term, medium_neighboors):
            return True, 'ORG'
        return False, validated_entity

    elif entity == 'MRN':
        if isMRN(medium_neighboors):
            return True, 'MRN'
        return False, validated_entity

    elif entity == 'CREDIT_CARD':
        if is_valid_credit_card(term, medium_neighboors):
            return True, 'CREDIT_CARD'
        return False, validated_entity

    elif entity == 'RACE':
        if is_Ethnicity(term):
            return True, 'RACE'
        return False, validated_entity

