import numpy as np
import re
import unicodedata
import json
import pickle
import sys  
import wordninja

import tensorflow as tf

from autocorrect import Speller

from ..config import TAUSIGHT_LEXICONS_DIR

spell = Speller(lang='en')

with open(TAUSIGHT_LEXICONS_DIR + '/stop_words.txt', 'r') as f:
    stop_words = f.read()
stop_words = stop_words.split(',')


def text_cleaning(txt):
    """
    
    """
    txt = replace_url(txt)
    txt = replace_email(txt)
    txt = strip_accents(txt)
    txt = remove_non_ascii_char(txt)
    txt = remove_encoded_chars(txt)
    txt = add_space_between_num_char(txt)
    txt = remove_all_numeric(txt)
    txt = remove_special_char(txt)
    txt = normalize_whitespace(txt)
    
    return txt


def clean_text(txt):
    """
    text cleaning pipeline
    """
    txt = splitComplicatedWords(txt)
    txt = strip_accents(txt)
    txt = normalize_whitespace(txt)
    txt = reduce_exaggerations(txt)
    txt = simplify_punctuation(txt)
    return txt

def word_list_spell_check(words):
    """
    cleans the words in a list
    
    """
    w_out = []
    for w in words:
        w_out += word_splitter(w)
    w_out = list(set(w_out))
    
    return [w for w in w_out if w in word_list]

def word_splitter(w):
    
    if w not in word_list:
        w_ = spell(w)
        if w_ not in word_list:
            w_l = wordninja.split(w)
            return w_l
        else:
            return w_

    return w

def digit_ratio(word):
    """
    number of digits in a word to all characters ratio

    """

    return sum(w_.isdigit() for w_ in word) / len(word)

def simplify_punctuation(text):
    """
    This function simplifies doubled or more complex punctuation.
    """
    corrected = str(text)
    corrected = re.sub(r'(\W)\1+', r'\1', corrected)
    
    return corrected

def remove_encoded_chars(txt):
    txt = re.sub(r'(\\x[a-z0-9]{2})',' ',txt)
    txt = re.sub(r'\x00', ' ', txt)
    txt = re.sub(r'\x01', ' ', txt)
    txt = re.sub(r'\x02', ' ', txt)
    txt = re.sub(r'\x03', ' ', txt)
    txt = re.sub(r'\x04', ' ', txt)
    txt = re.sub(r'\x05', ' ', txt)
    txt = re.sub(r'\x06', ' ', txt)
    txt = re.sub(r'\x07', ' ', txt)
    txt = re.sub(r'\x08', ' ', txt)
    txt = re.sub(r'\x09', ' ', txt)
    txt = re.sub(r'\x10', ' ', txt)
    txt = re.sub(r'\x0c', ' ', txt)
    txt = re.sub(r'\x1a', ' ', txt)
    txt = re.sub(r'\x1c', ' ', txt)
    txt = re.sub(r'\x0f', ' ', txt)
    txt = re.sub(r'\x13', ' ', txt)
    txt = re.sub(r'\x14', ' ', txt)
    txt = re.sub(r'\x15', ' ', txt)
    txt = re.sub(r'\x16', ' ', txt)
    txt = re.sub(r'\x1b', ' ', txt)
    txt = re.sub(r'\x1f', ' ', txt)
    return txt

    
def remove_special_char(txt):
    """
    removing special characters except '
    
    """
    char_regex = r'([,\—\-\_\(\)\[\]\{\}!?:;.#\“\”\"\/\\%$`&=*+^~|><@\…\']+)+'
    
    txt = re.sub(char_regex , ' ', txt)
    
    return txt


def replace_url(txt):
    """
    replacing the urls from the text file
    
    """
    url_regex = r'(https?:\/\/(?:www\.|(?!www))[a-zA-Z0-9][a-zA-Z0-9-]+[a-zA-Z0-9]\.[^\s]{2,}|www\.[a-zA-Z0-9][a-zA-Z0-9-]+[a-zA-Z0-9]\.[^\s]{2,}|https?:\/\/(?:www\.|(?!www))[a-zA-Z0-9]+\.[^\s]{2,}|www\.[a-zA-Z0-9]+\.[^\s]{2,})'
    
    txt = re.sub(url_regex, "<URL>", txt)
    
    return txt

def remove_non_ascii_char(txt):
    
    return re.sub(r'[^\x00-\x7F]+',' ', txt)

def replace_email(txt):
    """
    replcing the email addresses from the text file
    
    """
    email_regex = r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'
    
    txt = re.sub(email_regex,"<EMAIL>", txt)
    
    return txt

def remove_line_separator_chars(text):
    corrected = str(text)
    corrected = re.sub(r"([\n\r\t//t]+)"," ", corrected)
    return corrected

def normalize_whitespace(text):
    """
    This function normalizes whitespaces, removing duplicates.
    """
    corrected = str(text)
    corrected = re.sub(r"( ){2,}",r" ", corrected)
    return corrected.strip(" ")

def reduce_exaggerations(text):
    """
    Auxiliary function to help with exxagerated words.
    Examples:
        woooooords -> words
        yaaaaaaaaaaaaaaay -> yay
    """
    correction = str(text)
    
    return re.sub(r'([A-Za-z])\1+', r'\1', correction)

def add_space_between_num_char(txt):
    """
    add a space between number and characters:
    e.g. 12minutes -> 23 minutes
    
    """
    corrected = str(txt)
    corrected = re.sub(r"([0-9]+(\.[0-9]+)?)",r" \1 ", corrected).strip()
    return corrected

def remove_all_numeric(txt):
    """
    remove numeric items
    
    """
    corrected = str(txt)
    corrected = re.sub(r"\b([0-9]+)\b"," ", corrected)
    return corrected

def strip_accents(text):
    """
    strip accents from the text
    """
    # try:
    #     text = unicode(text, 'utf-8')
    # except NameError: # unicode is a default on python 3 
    #     pass

    text = ''.join((c for c in unicodedata.normalize('NFD', string) if unicodedata.category(c) != 'Mn'))

    return str(text)

def splitComplicatedWords(text):
    """
    strip special characters that connect words to each other
    e.g. auth.password.valid -> auth password valid
    """    
    corrected = re.sub(r'[!?,;."\']+', r' ', text)
    corrected = re.sub(r'([A-Z][a-z]+)', r' \1', corrected)
    return corrected


def isLower(string):
    for character in string:
        if not character.islower():
            return False
    return True

def isUpper(string):
    for character in string:
        if not character.isupper():
            return False
    return True


def numDigits(string):
    numDigits = 0
    for char in string:
        if char.isdigit():
            numDigits += 1
    digitFraction = numDigits / float(len(string))
    return digitFraction

def getCharachters(word, charachterLookup):
    charIdx = []
    for x in word:
        try:
            charIdx.append(charachterLookup[x])
        except:
            charIdx.append(charachterLookup['UNKNOWN'])
    return charIdx

def getStopWordsRatio(sentence):
    numbers = 0
    for word in sentence.split():
        try:
            if word.lower() in stop_words:
                numbers += 1
        except:
            continue
    return (numbers + 0.001)/len(sentence.split())


def getNumberOfNumbers(sentence):
    numbers = 0
    for word in sentence.split():
        try:
            if word.isdigit(): numbers +=1 
        except:
            continue
    return numbers


def getNumberOfWords(sentence):
    return len(sentence.split())


def getSpecialCharchterRatio(sentence):
    numbers = 0
    for word in sentence.split():
        try:
            if not word.isalpha() and not word.isdigit():
                numbers += 1
        except:
            continue
    return (numbers + 0.001)/len(sentence.split())

def getSizeBytes(sentence):
    return sys.getsizeof(sentence)



# def customStandardizationTF(input_data):
#     data = tf.strings.lower(input_data)
#     data = tf.strings.strip(data)
#     data = tf.strings.regex_replace(data, r'\b(' + r'|'.join(english_stopwords) + r')\b\s?', ' ') #Remove Stop Words
#     data = tf.strings.regex_replace(data, "<[^>]+>", " ") #Replace HTML tags with "<URL>"
#     data = tf.strings.regex_replace(data, r'https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)', "<URL>")
#     data = tf.strings.regex_replace(data, r'[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)', "<URL>") #Replace HTML tags with "<URL>"
#     data = tf.strings.regex_replace(data, r'[\w.+-]+@[\w-]+\.[\w.-]+', "<EMAIL>") # Replace Email addresses with "<EMAIL>"
#     data = tf.strings.regex_replace(data, "([\n\r\t]+)", " ") #Remove line separator characters
#     # data = tf.strings.regex_replace(data, "[^A-Za-z0-9 ]+", " ") #Remove Special Characters and keep numbers
#     data = tf.strings.regex_replace(data, "[^A-Za-z ]+", " ") #Remove Special Characters and numbers
#     data = tf.strings.regex_replace(data, "[^\x00-\x7F]+", "") #Remove non_ASCII Characters
#     data = tf.strings.regex_replace(data, r'[!?,;."\']+', r' ') #splitComplicatedWords e.g. auth.password.valid -> auth password valid
#     data = tf.strings.regex_replace(data, r'([A-Z][a-z]+)', r' \1') #splitComplicatedWords e.g. auth.password.valid -> auth password valid
#     data = tf.strings.regex_replace(data, r'([0-9]+(\.[0-9]+)?)', r' \1') #separate digits and numbers
#     data = tf.strings.regex_replace(data, r"\b[a-zA-Z]\b", "") #drop all single characters
#     data = tf.strings.regex_replace(data, " +", " ") #normalize White Spaces
#     return data




def customStandardizationTF(input_data):
    data = tf.strings.lower(input_data)
    data = tf.strings.strip(data)
    data = tf.strings.regex_replace(data, r'\b(' + r'|'.join(english_stopwords) + r')\b\s?', ' ') #Remove Stop Words
    data = tf.strings.regex_replace(data, r"<.*?>", " ") #Replace HTML tags with "<URL>"
    data = tf.strings.regex_replace(data, r'https?:\/\/(www\.)?[-a-zA-Z0-9@:%._\+~#=]{1,256}\.[a-zA-Z0-9()]{1,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)', "<URL>")
    data = tf.strings.regex_replace(data, r"(https?://[^\s]+)|(www\.[^\s]+)", "<URL>") #Replace HTML tags with "<URL>"
    data = tf.strings.regex_replace(data, r"\b[\w.-]+?@\w+?\.\w+?\b", "<EMAIL>") # Replace Email addresses with "<EMAIL>"
    data = tf.strings.regex_replace(data, "([\n\r\t]+)", " ") #Remove line separator characters
    # data = tf.strings.regex_replace(data, "[^A-Za-z0-9 ]+", " ") #Remove Special Characters and keep numbers
    data = tf.strings.regex_replace(data, "[^A-Za-z ]+", " ") #Remove Special Characters and numbers
    data = tf.strings.regex_replace(data, "[^\x00-\x7F]+", "") #Remove non_ASCII Characters
    data = tf.strings.regex_replace(data, r'[!?,;."\']+', r' ') #splitComplicatedWords e.g. auth.password.valid -> auth password valid
    data = tf.strings.regex_replace(data, r'([A-Z][a-z]+)', r' \1') #splitComplicatedWords e.g. auth.password.valid -> auth password valid
    data = tf.strings.regex_replace(data, r"(\d+|\D+)", r'\1 ') #separate digits and numbers
    data = tf.strings.regex_replace(data, r"\b[a-zA-Z]\b", "") #drop all single characters
    data = tf.strings.regex_replace(data, "\s+", " ") #normalize White Spaces
    return data
