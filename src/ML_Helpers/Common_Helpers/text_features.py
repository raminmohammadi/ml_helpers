import numpy as np 
import random, re
random.seed(42)
import sys, re, os

from bisect import *
from collections import Counter
from .text_normalization import getNumberOfWords, getNumberOfNumbers, getSpecialCharchterRatio

from ..config import TAUSIGHT_LEXICONS_DIR

import pyonmttok

onmt_tokenizer = pyonmttok.Tokenizer("conservative", joiner_annotate=False, segment_case = True)

with open(TAUSIGHT_LEXICONS_DIR + '/stop_words.txt', 'r') as f:
    stop_words = f.read()
stop_words = stop_words.split(',')

with open(TAUSIGHT_LEXICONS_DIR + '/medterms.txt', 'r') as f:
    medical_terms = f.read()
medical_terms = [t.lower() for t in medical_terms.split('\n')]

with open(TAUSIGHT_LEXICONS_DIR + '/icd10_bigram.txt', 'r') as f:
    icd_10_bigram_terms = f.read()   
icd_10_bigram_terms = [t.lower() for t in icd_10_bigram_terms.split('\n')]

with open(TAUSIGHT_LEXICONS_DIR + '/icd10_trigram.txt', 'r') as f:
    icd_10_trigram_terms = f.read()   
icd_10_trigram_terms = [t.lower() for t in icd_10_trigram_terms.split('\n')]

with open(TAUSIGHT_LEXICONS_DIR + '/icd9_bigram.txt', 'r') as f:
    icd_9_bigram_terms = f.read()   
icd_9_bigram_terms = [t.lower() for t in icd_9_bigram_terms.split('\n')]

with open(TAUSIGHT_LEXICONS_DIR + '/icd9_trigram.txt', 'r') as f:
    icd_9_trigram_terms = f.read()   
icd_9_trigram_terms = [t.lower() for t in icd_9_trigram_terms.split('\n')]

with open(TAUSIGHT_LEXICONS_DIR + '/Drugs.txt', 'r') as f:
    drugs_terms = f.read()   
drugs_terms = [t.lower() for t in drugs_terms.split('\n')]


def getPiiRegex(type_ = 'all', nns = True, pii_tracking = False):       


    pii_regex = {
        'count_regex_name': re.compile(r"(?i)\b(?:patient name|patient profile|emergency contact:|name\s*:|patient\s*:|pt name|first name|last name|f name|first name:|pt name:|patient name:|p\.t\.name:)\s*[:\s]+(\S+)(?:\s+(\S+))?"),
        'count_regex_mrn': re.compile(r"(?i)(?:MR\s*(?:N(?:[\s#:]+|\s*is\s*|\s*\:\s*))?|patient\s+\b\w*\b\s*(?:id|number)\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)|medical\s+record\s*(?:id|number|#)\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)|MR\s*(?:[\s#:]+|\s*\:\s*)?|account number\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)?|patient\s+account\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*))(?P<id>\d{6,})"),
        'count_regex_zipcode': re.compile(r'\b\d{5}(?:-\d{4})?\b'),
        'count_regex_dob': re.compile(r"(?i)(?:d\.o\.b|D\.O\.B|DOB|date of birth|was born on|birth date)\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)(\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{1,4}[-/]\d{1,2}[-/]\d{2}|\d{1,2}[-/]\d{1,2}[-/]\d{2}|\d{1,2}[-/]\d{1,2}[-/]\d{4})"),
        'count_regex_age': re.compile(r'\b(?:patient age is|patient is|he is|she is|patient age\s*:|pt. is a|p age\s*:|age\s*:)\s*(\d{1,3})\s*(?:y(?:ears?)? old|year old|yo|y.o.|yrs)?\b', re.IGNORECASE),
        'count_regex_date': re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2}(?:\d{2})?|\d{1,2}[/-]\d{4})\b"),
        'count_regex_clinicians': re.compile(r'(?i)(?:attending (?:MD|doctor|PA|nurse)|\b(?:M\.D\.|D\.O\.|D\.D\.S\.|D\.M\.D\.|D\.V\.M\.|D\.P\.M\.|Pharm\.D\.|D\.C\.|Psy\.D\.|D\.N\.P\.|D\.C\.N\.|D\.P\.T\.|O\.D\.|D\.Psy\.|D\.S\.N\.|D\.H\.Sc\.|D\.B\.A\.|D\.H\.A\.|D\.H\.Ed\.|D\.P\.A\.|C\.C\.P|PAC|NP|DNP|PA|G\.N\.P)\s*:\s*|\b(?:MD|doctor|PA|nurse)\s*:\s*)\s*(\w+ \w+)'),
        'count_regex_phone':re.compile(r'(?i)(?:(?:(?:phone|telephone|cell\s*phone)\s*(?:number|no\.|num\.|n\.|:)?)|(?:tel\.?))?\s*[:#]?\s*(?:(?:\+|00)\d{1,3})?[()\d.-]*\d{3}[()\d.-]*\d{3}[()\d.-]*\d{4}'),
        'count_regex_email': re.compile(r'\b[A-Za-z0-9._%+-]+@(?:[A-Za-z0-9.-]+(?:\.[A-Z|a-z]{2,})?(?:\.[A-Za-z]{2,})?)\b'),
        'count_regex_ssn': re.compile(r'(?i)(?<!\d)(?<!SSN)(?<!\d\d\d-\d\d-)(?!000|666|9[0-9][0-9])\d{3}-(?!00)\d{2}-(?!0{4})\d{4}(?!\d)'),
        'count_regex_gender': re.compile( r'(?i)\b(?:gender\s*[:,]?\s*)?(f|m|binary|queer|male|female|agender|bigender|trans(?:gender)?|[FM])\b|\b(binary|queer|male|female|agender|bigender|trans(?:gender)?)\b', re.IGNORECASE ),
        'count_regex_maritial_status': re.compile(r"(?i)\bsingle\b|\bmarry\b|\bmarried\b|\bdivorced\b|\bspouse\b"),
        'count_regex_weight':re.compile(r'(?i)(?:weight:?\s*|weight:?\s*|wt:?\s*|WT:?\s*|weight\s*:?\s*)(\d+(?:\.\d+)?)(?:\s*(?:lbs|lb|kg)\b|\s*(?=\d)|\s+)(\d+(?:\.\d+)?)?'),
        'count_regex_race': re.compile(r'(?i)\b(?:race:?\s*(\w+)\b|ethnicity:?\s*(\w+)\b|\b(\w+)\s*desc(?:ent)?\b)'),
        'count_regex_credit_card': re.compile(r'(?:4[0-9]{12}(?:[0-9]{3})?|(?:5[1-5][0-9]{2}|222[1-9]|22[3-9][0-9]|2[3-6][0-9]{2}|27[01][0-9]|2720)[0-9]{12}|3[47][0-9]{13}|3(?:0[0-5]|[68][0-9])[0-9]{11}|6(?:011|5[0-9]{2})[0-9]{12}|(?:2131|1800|35\d{3})\d{11}|81[0-7][0-1][0-9]{12})')}     
    
    if pii_tracking:
        pii_regex = {
            'insurance': re.compile(r"(?i)\b(Aetna|Blue Cross Blue Shield|Cigna|Humana|Kaiser Permanente|UnitedHealthcare|Anthem|Centene Corporation|Molina Healthcare|WellCare|Oscar Health|Medica|Amerigroup|Health Net|Highmark|Independence Blue Cross|Premera Blue Cross|CareFirst BlueCross BlueShield|Tufts Health Plan|Harvard Pilgrim Health Care|EmblemHealth|Geisinger Health Plan|Priority Health|Fidelis Care|Bright Health|Community Health Choice|Group Health Cooperative|Sutter Health Plus|Sharp Health Plan|UPMC Health Plan|Capital BlueCross|Excellus BlueCross BlueShield|Horizon Blue Cross Blue Shield of New Jersey|Ambetter|PacificSource Health Plans|ConnectiCare|Moda Health|HealthPartners|Dean Health Plan|Quartz Health Solutions|Security Health Plan|Network Health|SummaCare|Viva Health|Florida Blue|BayCare Health Plans|AvMed|Health First Health Plans|Optima Health|Celtic Insurance|Independence Health Group)\b"),
            'name': re.compile(r"(?i)\b(?:patient name|patient profile|next of kin\/ contact|subscriber|emergency contact|name|patient|pt name|first name|firstname|lastname|last name|f name|p\.t\.name)\s*[:=]\s*(\S+)(?:\s+(\S+))?"), 'last_name': re.compile(r"(?i)\b(?:last name|lastname|l name|patient last name|pt last name|emergency contact last name)\s*[:=]\s*([A-Za-z'-]+)(?:\s+([A-Za-z'-]+))?"),
            'clinicians': re.compile(r'(?i)\b(?:attending|referring)\s+(?:MD|doctor|dr.|dr|PA|nurse|physician|PCP|specialist|M\.D\.|D\.O\.|D\.D\.S\.|D\.M\.D\.|D\.V\.M\.|D\.P\.M\.|Pharm\.D\.|D\.C\.|Psy\.D\.|D\.N\.P\.|D\.C\.N\.|D\.P\.T\.|O\.D\.|D\.Psy\.|D\.S\.N\.|D\.H\.Sc\.|D\.B\.A\.|D\.H\.A\.|D\.H\.Ed\.|D\.P\.A\.|C\.C\.P|PAC|NP|DNP|PA|G\.N\.P)\s*(?::?\s*)\b(\w+ \w+)\b'),
            'mrn': re.compile(r"(?i)(?:MR\s*(?:N(?:[\s#:]+|\s*is\s*|\s*\:\s*))?|patient\s+\b\w*\b\s*(?:id|number)\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)|medical\s+record\s*(?:id|number|#)\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)|MR\s*(?:[\s#:]+|\s*\:\s*)?|account number\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)?|patient\s+account\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*))(?P<id>\d{6,})"),
            'zipcode': re.compile(r'\b\d{5}(?:-\d{4})?\b'),
            'hospitals': re.compile(r"(?i)\b(Mayo Clinic|MC|Cleveland Clinic|CC|Johns Hopkins Hospital|JHH|Massachusetts General Hospital|MGH|UCLA Medical Center|UCLA|Cedars-Sinai Medical Center|CSMC|NewYork-Presbyterian Hospital|NYP|Mount Sinai Hospital|MSH|Duke University Hospital|DUH|Houston Methodist Hospital|HMH|Northwestern Memorial Hospital|NMH|NYU Langone Health|NYULH|Stanford Health Care|SHC|University of Michigan Hospitals and Health Centers|UMHHC|Hospital of the University of Pennsylvania|HUP|Brigham and Women's Hospital|BWH|Keck Hospital of USC|KHUSC|UCSF Medical Center|UCSF|Barnes-Jewish Hospital|BJH|Vanderbilt University Medical Center|VUMC|laurance general hospital|lgh)\b"),
            'language': re.compile(r'(?i)\b(afrikaans|albanian|amharic|arabic|armenian|azerbaijani|basque|belarusian|bengali|bosnian|bulgarian|catalan|cebuano|chichewa|chinese|corsican|croatian|czech|danish|dutch|english|esperanto|estonian|farsi|filipino|finnish|french|frisian|galician|georgian|german|greek|gujarati|haitian\ creole|hausa|hawaiian|hebrew|hindi|hmong|hungarian|icelandic|igbo|indonesian|irish|italian|japanese|javanese|kannada|kazakh|khmer|kinyarwanda|korean|kurdish\ \(kurmanji\)|kyrgyz|lao|latin|latvian|lithuanian|luxembourgish|macedonian|malagasy|malay|malayalam|maltese|maori|marathi|mongolian|myanmar\ \(burmese\)|nepali|norwegian|odia\ \(oriya\)|pashto|persian|polish|portuguese|punjabi|romanian|russian|samoan|scots\ gaelic|serbian|sesotho|shona|sindhi|sinhala|slovak|slovenian|somali|spanish|sundanese|swahili|swedish|tajik|tamil|tatar|telugu|thai|turkish|turkmen|ukrainian|urdu|uyghur|uzbek|vietnamese|welsh|xhosa|yiddish|yoruba|zulu)\b'),
            'address': re.compile(r"(?i)\b(?:city|address|country)\s*[:=]\s*([A-Za-z'-]+)?"),
            'age': re.compile(r'\b(?:patient age is|patient is|patient is a|he is|she is|patient age\s*:|pt. is a|p age\s*:|age\s*:)\s*(\d{1,3})\s*(?:y(?:ears?)? old|year old|yo|y.o.|yrs)?\b', re.IGNORECASE),
            'dob': re.compile(r"(?i)(?:d\.o\.b|D\.O\.B|DOB|date of birth|was born on|birth date)\s*(?:[\s#:]+|\s*is\s*|\s*\:\s*)(\d{1,2}[-/]\d{1,2}[-/]\d{2,4}|\d{1,4}[-/]\d{1,2}[-/]\d{2}|\d{1,2}[-/]\d{1,2}[-/]\d{2}|\d{1,2}[-/]\d{1,2}[-/]\d{4})"),
            'date': re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2}(?:\d{2})?|\d{1,2}[/-]\d{4})\b|\b(\d{1,4}[/-]\d{1,2}[/-]\d{1,4})\b"),
            'phone':re.compile(r'(?i)(?:(?:(?:phone|telephone|cell\s*phone)\s*(?:number|no\.|num\.|n\.|:)?)|(?:tel\.?))?\s*[:#]?\s*(?:(?:\+|00)\d{1,3})?[()\d.-]*\d{3}[()\d.-]*\d{3}[()\d.-]*\d{4}'),
            'email': re.compile(r'\b[A-Za-z0-9._%+-]+@(?:[A-Za-z0-9.-]+(?:\.[A-Z|a-z]{2,})?(?:\.[A-Za-z]{2,})?)\b'),
            'ssn': re.compile(r'(?i)(?<!\d)(?<!SSN)(?<!\d\d\d-\d\d-)(?!000|666|9[0-9][0-9])\d{3}-(?!00)\d{2}-(?!0{4})\d{4}(?!\d)'),
            'gender': re.compile(r'(?i)\b(?:gender\s*[:,]?\s*)?(f|m|binary|queer|male|female|agender|bigender|trans(?:gender)?|[FM])\b|\b(binary|queer|male|female|agender|bigender|trans(?:gender)?)\b', re.IGNORECASE),
            'maritial_status': re.compile(r"(?i)\bsingle\b|\bmarry\b|\bwidow\b|\bmarried\b|\bdivorced\b|\bspouse\b"),
            'weight':re.compile(r'(?i)(?:weight:?\s*|weight:?\s*|wt:?\s*|WT:?\s*|weight\s*:?\s*)(\d+(?:\.\d+)?)(?:\s*(?:lbs|lb|kg)\b|\s*(?=\d)|\s+)(\d+(?:\.\d+)?)?'),
            'race': re.compile(r'(?i)\b(?:race:?\s*(\w+)\b|ethnicity:?\s*(\w+)\b|\b(\w+)\s*desc(?:ent)?\b)'),
            'credit_card': re.compile(r'(?:4[0-9]{12}(?:[0-9]{3})?|(?:5[1-5][0-9]{2}|222[1-9]|22[3-9][0-9]|2[3-6][0-9]{2}|27[01][0-9]|2720)[0-9]{12}|3[47][0-9]{13}|3(?:0[0-5]|[68][0-9])[0-9]{11}|6(?:011|5[0-9]{2})[0-9]{12}|(?:2131|1800|35\d{3})\d{11}|81[0-7][0-1][0-9]{12})')}

        return pii_regex

    if type_ == 'all':
        return pii_regex
    
    if type_ == 'rfe':
        pii_regex_ = {key: pii_regex[key] for key in ['count_regex_name','count_regex_mrn',
                                                     'count_regex_zipcode','count_regex_dob',
                                                     'count_regex_date','count_regex_ssn',
                                                     'count_regex_gender']}
    if type_ == 'optimized':
        pii_regex_ = {key: pii_regex[key] for key in ['count_regex_name', 'count_regex_mrn',
                   'count_regex_zipcode', 'count_regex_dob', 'count_regex_date', 'count_regex_email',
                   'count_regex_gender', 'count_regex_weight', 'count_regex_ssn']}

    if not nns:
        pii_regex_ = {key: pii_regex[key] for key in pii_regex if key not in pii_regex_}
    
    return pii_regex_

def count_unique_pii_regex_matches(text, pii_regex):
    # Initialize counts dictionary
    counts = {key: 0 for key in pii_regex.keys()}
    # Check regex patterns against text and update counts dictionary
    for key, regex in pii_regex.items():
        matches = set(re.findall(regex, text))
        if matches:
            counts[key] = len(matches)
    return counts

def create_identifiers_dict(type_, nns=True):
    identifiers_dict = {'count_name_label':['name','last name','full name','middle name'],
                           'count_patient_name_label':['ptname', 'patname', 'patient name', 'pt name', 'pt. name',
                                           'pt. name:', 'patient list', 'patients list', 'patients full name'],
                           'count_address_label':['city','state','zip','address','town/zip'],
                           'count_date_label':['date'],
                           'count_dob_label':['dob','d.o.b','birthday','birthdate', 'date of birth',
                                          'birth date', 'date birth'],
                           'count_phone_number_label':['phone','mobile n'],
                           'count_fax_number_label':['fax'],
                           'count_health_insurance_label':['hicn','insurance number'],
                           'count_account_number_label':['account n','account#'],
                           'count_incidence_label': ['incident', 'incidence', 'visit'], 
                           'count_email_label':['e-mail','email'],
                           'count_ssn_label':['ssn','social security number', 'ss#'],
                           'count_mrn_label':['mrn','medical record number', 'medical record',
                                                     'medical record:','medical record#', 'medical record #',
                                                     'medical record:#', 'm.r. #', 'patient record number',
                                                    'patient record #','m.r.#', 'mr #',
                                                    'med rec#', 'mr: #', 'mr : #'],
                           'count_admission_label': ['inpatient', 'discharge', 'admission', 'admitted', 'discharged', 'outpatient'],
                           'count_web_url_label':['website',' url ']}      
        
    if type_ == 'rfe':
        identifiers_dict_ = {'count_patient_name_label':['ptname', 'patname', 'patient name', 'pt name', 'pt. name',
                                           'pt. name:', 'patient list', 'patients list', 'patients full name'],
                           'count_date_label':['date'],
                           'count_dob_label':['dob','d.o.b','birthday','birthdate', 'date of birth',
                                          'birth date', 'date birth'],
                           'count_incidence_label': ['incident', 'incidence', 'visit'], 
                           'count_ssn_label':['ssn','social security number', 'ss#'],
                           'count_mrn_label':['mrn','medical record number', 'medical record',
                                                     'medical record:','medical record#', 'medical record #',
                                                     'medical record:#', 'm.r. #', 'patient record number',
                                                    'patient record #','m.r.#', 'mr #',
                                                    'med rec#', 'mr: #', 'mr : #']}
    elif type_ == 'optimized':
        identifiers_dict_ = {'count_name_label':['name','last name','full name','middle name'],
                   'count_date_label':['date'],
                   'count_dob_label':['dob','d.o.b','birthday','birthdate', 'date of birth',
                   'birth date', 'date birth'],
                   'count_incidence_label': ['incident', 'incidence', 'visit'],
                   'count_mrn_label':['mrn','medical record number', 'medical record',
                                                     'medical record:','medical record#', 'medical record #',
                                                     'medical record:#', 'm.r. #', 'patient record number',
                                                    'patient record #','m.r.#', 'mr #',
                                                    'med rec#', 'mr: #', 'mr : #']}

    else:
        raise ValueError("Invalid type_ was passed")

    if not nns:
        identifiers_dict_ = {key: identifiers_dict[key] for key in identifiers_dict if key not in identifiers_dict_}
        
    return identifiers_dict_

def find_pii_regex_matches(text, pii_regex):
    # Initialize counts dictionary
    counts = {key: "Nothing Found" for key in pii_regex.keys()}
    # Check regex patterns against text and update counts dictionary
    for key, regex in pii_regex.items():
        matches = set(re.findall(regex, text))
        if matches:
            counts[key] = matches
    return counts
def find_pii_regex_matches(text, pii_regex):
    # Initialize counts dictionary
    counts = {key: "Nothing Found" for key in pii_regex.keys()}
    # Check regex patterns against text and update counts dictionary
    for key, regex in pii_regex.items():
        matches = set(re.findall(regex, text))
        if matches:
            counts[key] = matches
    return counts


def _words_generator(text):
    '''
    returns list of words in the cleaned text
    text: cleaned text in string format 
    non_phi_list: list of non-phi words
    phi_list: list of phi words
    '''
    words = onmt_tokenizer(text)
    if len(words) == 0:
        words = text.split()
    return words

def _word_count_dict(words):
    '''
    returns count dictionary of words in the document
    words: list of words in the document 
    '''
    return dict(Counter(words))

def _medical_words_cnt(count_dict_words, source):
    '''
    returns count of medical terms in the document
    count_dict_words: count dictionary of words in the document
    '''
    return sum([count_dict_words[w] for w in (count_dict_words.keys() & source)])


def _addmission_codes_cnt(sentence, source):
    # Loop through the substrings and check if they are in the wordset
    found_terms = set()
    value = 0      
    for substring in source:
        count = sentence.count(substring)
        if count > 0:
            found_terms.add(substring)
        value+= count
    return value , len(found_terms)

def _stopwords_ratio(count_dict_words, words):
    '''
    returns ratio of stop words in the document
    count_dict_words: count dictionary of words in the document
    words: list of words in the document
    '''
    return (sum(count_dict_words[w] for w in (count_dict_words.keys() & stop_words)) + 0.00001)/len(words)

def _unique_wrds_ratio(count_dict_words, words):
    '''
    returns ratio of unique words in the document
    words: list of words in the document
    count_dict_words: count dictionary of words in the document
    '''
    return len(count_dict_words)/len(words)

def _numeric_density(uncleaned_text):
    '''
    returns ratio of numeric digits in the document
    uncleaned_text: document in the string format without cleaning 
    '''
    return (sum(map(str.isdigit, uncleaned_text)) + 0.00001)/len(uncleaned_text)

def _oov_word_cnt(count_dict_words, complete_list):
    '''
    returns the count of words that are not in both the phi and non phi list of words
    count_dict_words: count dictionary of words in the document
    complete_list: union of phi words, non-phi words and stop words
    '''
    return sum([count_dict_words[w] for w in (set(count_dict_words)).difference(complete_list)])

def _word_length_quantile(words, quantile):
    '''
    returns the specified quantile value of word length in the document. 
    quantile = 0 --> minimum, quantile = 1 --> maximum, quantile = 0.5 --> median
    words: list of words in the document
    quantile: quantile in float (0.0 to 1.0)
    '''
    return np.quantile(list(map(len, words)), quantile)

def _sentence_length_quantile(uncleaned_text, quantile):
    '''
    returns the specified quantile value of sentence length in the document. 
    quantile = 0 --> minimum, quantile = 1 --> maximum, quantile = 0.5 --> median
    uncleaned_text: uncleaned document in string format 
    quantile: quantile in float (0.0 to 1.0)
    '''
    regex = re.compile(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s')
    # return np.quantile([len(sent.split()) for sent in nltk.sent_tokenize(uncleaned_text)], quantile)
    return np.quantile([len(sent.split()) for sent in re.split(regex, uncleaned_text)], quantile)

def _count_identifiers(words, count_dict_words, type_, nns):
    '''
    returns count dictionary of all 18 identifiers
    words: list of words in the document
    count_dict_words: count dictionary of words in the document
    type_: str, indicate if to have all pii indicators searched for or a shorter list
    '''
    identifiers_dict = create_identifiers_dict(type_, nns)
    bigrams = dict(Counter([j for j in zip(words[:-1], words[1:])]))
    trigrams = dict(Counter([j for j in zip(words[:-1], words[1:], words[2:])]))
    identifiers_count_dict = dict.fromkeys(identifiers_dict, 0)
    for k, v in identifiers_dict.items():
        for tkn in v:
            if len(tkn.split())==1:
                try:
                    identifiers_count_dict[k]+=count_dict_words[tkn]
                except:
                    pass
            elif len(tkn.split())==2:
                try:
                    identifiers_count_dict[k]+=bigrams[tuple(tkn.split())]
                except:
                    pass
            elif len(tkn.split())==3:
                try:
                    identifiers_count_dict[k]+=trigrams[tuple(tkn.split())]
                except:
                    pass

    return list(identifiers_count_dict.values())

def text_feats_generator(text, type_, medical_codes = False):
    '''
    generates text features and returns a numpy array of the features
    text: uncleaned text document as a string 
    '''
    if type_ not in ['rfe', 'optimized', 'long', 'short']:
        raise ValueError('Only select one of the [rfe, optimized, long, short] options')
        
    features = {}
    nn_pii_regex = getPiiRegex(type_)
    nn_pii_counts = list(count_unique_pii_regex_matches(text, nn_pii_regex).values())
    features['NNs_PII_counts'] = nn_pii_counts        

    dm_pii_regex = getPiiRegex(type_, nns=False)
    dm_pii_counts = list(count_unique_pii_regex_matches(text, dm_pii_regex).values())
    features['DM_PII_counts'] = dm_pii_counts        
        
    text = text.lower()
    words = _words_generator(text)
    count_dict_words = _word_count_dict(words)
    cnt_medical_words = _medical_words_cnt(count_dict_words, source = medical_terms)  
    features['count_medical_term'] = cnt_medical_words
    
    cnt_icd10_bigram_words, cnt_unique_icd10_bigram_words = _addmission_codes_cnt(text,
                                                                                  source = icd_10_bigram_terms)
    features['count_unique_icd10_bigram_word'] = cnt_unique_icd10_bigram_words

    ratio_stopwords = _stopwords_ratio(count_dict_words, words)
    features['stop_word_ratio'] = ratio_stopwords
    
    ratio_unique_words = _unique_wrds_ratio(count_dict_words, words)
    features['unique_word_ratio'] = ratio_unique_words
    
    density_numchar = _numeric_density(text)
    features['density_number_char'] = density_numchar
    
    median_word_length = _word_length_quantile(words, 0.5)
    features['median_word_length_float'] = median_word_length
    
    median_sent_length = _sentence_length_quantile(text, 0.5)
    features['median_sentence_length_float'] = median_sent_length

    nns_cnt_identifiers = _count_identifiers(words, count_dict_words, type_ = type_, nns=True)
    features['NNS_CountIdentifiers'] = nns_cnt_identifiers

    dm_cnt_identifiers = _count_identifiers(words, count_dict_words, type_ = type_, nns=False)
    features['DM_CountIdentifiers'] = dm_cnt_identifiers

    cnt_number_of_numbers = getNumberOfNumbers(text)
    features['number_of_numbers'] = cnt_number_of_numbers

    special_character_ratio = getSpecialCharchterRatio(text)
    features['special_char_ratio'] = special_character_ratio
    
    if medical_codes:
        cnt_icd9_bigram_words, cnt_unique_icd9_bigram_words = _addmission_codes_cnt(text,
                                                                                    source = icd_9_bigram_terms)
        cnt_drug_words, cnt_unique_drug_words = _addmission_codes_cnt(text,
                                                                      source = drugs_terms)
        features['count_idc9_bigram_word'] = cnt_icd9_bigram_words
        features['count_unique_idc9_bigram_word'] = cnt_unique_icd9_bigram_words
        features['count_drug_word'] = cnt_drug_words
        features['count_unique_drug_word'] = cnt_unique_drug_words

    return features

def get_pii_counts(text, type_):
    pii_regex_ = getPiiRegex(type_)
    pii_regex_counts = count_unique_pii_regex_matches(text, pii_regex_)
    return pii_regex_counts

def count_medical_words(text, type_):
    text = text.lower()
    words = _words_generator(text)
    count_dict_words = _word_count_dict(words)
    cnt_medical_words = _medical_words_cnt(count_dict_words, source=medical_terms)
    return cnt_medical_words

def count_icd10_codes(text, type_):
    cnt_icd10_bigram_words, cnt_unique_icd10_bigram_words = _addmission_codes_cnt(text, source=icd_10_bigram_terms)
    return cnt_unique_icd10_bigram_words

def stop_words_ratio(text, type_):
    text = text.lower()
    words = _words_generator(text)
    count_dict_words = _word_count_dict(words)
    ratio_stopwords = _stopwords_ratio(count_dict_words, words)
    return ratio_stopwords

def unique_word_ratio(text, type_):
    text = text.lower()
    words = _words_generator(text)
    count_dict_words = _word_count_dict(words)
    ratio_unique_words = _unique_wrds_ratio(count_dict_words, words)
    return ratio_unique_words

def density_numchar(text, type_):
    text = text.lower()
    density_numchar = _numeric_density(text)
    return density_numchar

def median_word_length(text, type_):
    text = text.lower()
    words = _words_generator(text)
    median_word_length = _word_length_quantile(words, 0.5)
    return median_word_length

def median_sentence_length(text, type_):
    text = text.lower()
    median_sent_length = _sentence_length_quantile(text, 0.5)
    return median_sent_length

def count_identifiers(text, type_):
    text = text.lower()
    words = _words_generator(text)
    count_dict_words = _word_count_dict(words)
    cnt_identifiers = _count_identifiers(words, count_dict_words, type_=type_, nns = True)
    return cnt_identifiers

def count_number_of_numbers(text, type_):
    text = text.lower()
    cnt_number_of_numbers = getNumberOfNumbers(text)
    return cnt_number_of_numbers

def special_character_ratio(text, type_):
    text = text.lower()
    special_character_ratio = getSpecialCharchterRatio(text)
    return special_character_ratio

def count_icd9_codes(text, type_):
    features = {}
    cnt_icd9_bigram_words, cnt_unique_icd9_bigram_words = _addmission_codes_cnt(text, source=icd_9_bigram_terms)
    features['count_idc9_bigram_word'] = cnt_icd9_bigram_words
    features['count_unique_idc9_bigram_word'] = cnt_unique_icd9_bigram_words
    return features

def count_drug_codes(text, type_):
    features = {}
    cnt_drug_words, cnt_unique_drug_words = _addmission_codes_cnt(text, source=drugs_terms)
    features['count_drug_word'] = cnt_drug_words
    features['count_unique_drug_word'] = cnt_unique_drug_words
    return features
   
# Define your functions
functions = {
    "nns_pii_counts": get_pii_counts,
    "dm_pii_counts": get_pii_counts,
    "count_medical_term": count_medical_words,
    "count_icd10_codes": count_icd10_codes,
    "stop_words_ratio": stop_words_ratio,
    "unique_word_ratio": unique_word_ratio,
    "density_numchar": density_numchar,
    "median_word_length_float": median_word_length,
    "median_sentence_length_float": median_sentence_length,
    "nns_count_identifiers": count_identifiers,
    "count_number_of_numbers": count_number_of_numbers,
    "special_character_ratio": special_character_ratio,
    "count_icd9_codes": count_icd9_codes,
    "count_drug_codes": count_drug_codes,
}          

def text_feats_generator_nn(text, type_, features_list):
    '''
    generates text features and returns a numpy array of the features
    text: uncleaned text document as a string 
    '''
    features = {}
    for feature in features_list:
        func = functions[feature]
        value = func(text, type_)
        if isinstance(value, dict):
            features.update(value) 
        else:
            features[feature] = value
    return list(features.values())
