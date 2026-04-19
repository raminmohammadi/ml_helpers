import tensorflow as tf
import numpy as np
import os, sys, re
import pickle
import warnings
import glob

from collections import Counter
from tqdm import tqdm
from tensorflow.keras.utils import pad_sequences

from ..Common_Helpers.text_normalization import *
from ..config import TAUSIGHT_LEXICONS_DIR
from ..Common_Helpers.general import *

with open(TAUSIGHT_LEXICONS_DIR + '/stop_words.txt', 'r') as f:
    stop_words = f.read()
    
stop_words = stop_words.split(',')

long_chars = " 0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.,-_()[]{}!?:;#'\"/\\%$`&=*+@^~|><"

case2Idx = {'numeric': 1, 'allLower':2, 'allUpper':3, 'initialUpper':4,
            'mainly_numeric':5, 'contains_digit': 6, 'UNK':7, 'PAD':0}

char2Idx = {'PAD':0,
            'UNK':1}
            
char2Idx.update(
    dict(
        zip(list(long_chars), 
            list(range(2, len(long_chars) + 2)))
    )
)


def createCasingMatrices(sentence):
    # :: Hard coded case lookup ::
    caseEmbeddings = np.identity(len(case2Idx), dtype='float32')
    caseIndices = []
    for word in sentence:
        largest_word.append(word)
        casing = 'UNK'
        if word.isdigit():  # Is a digit
            casing = 'numeric'
        elif numDigits(word) > 0.5:
            casing = 'mainly_numeric'
        elif isLower(word):  # All lower case
            casing = 'allLower'
        elif isUpper(word):  # All upper case
            casing = 'allUpper'
        elif word[0].isupper():  # is a title, initial char upper, then all lower
            casing = 'initialUpper'
        elif numDigits(word) > 0:
            casing = 'contains_digit'
        caseIndices.append(case2Idx[casing])
    return caseIndices


def createCharsMatrices(sentence):
    """
    creates a matrix with an array of indices for all words within the sentence,
    an array of case indices for all word in the sentence, a multidimensional array of
    charachter indices for each word within the sentence and an array of label indices for
    all words within the sentence
    """
    charIndices = []
    for word in sentence:
        charIdx = getCharachters(word, char2Idx)
        charIndices.append(charIdx)
    return charIndices


maxLength = 64
charMaxSize = 14

idx2tag = {0: 'OTHER', 1: 'ID', 2: 'PHONE',
           3: 'ADDRESS', 4: 'DATE', 5: 'NAME',
           6: 'EMAIL', 7: 'AGE', 8: 'ORG', 9: 'PAD'}

ID2MEDICALTAG = {0:'[PAD]', 1:'OTHER', 2:'NAME', 3:'ADDRESS',
            4: 'SSN', 5:'DATE', 6:'AGE', 7:'PHONE', 8:'EMAIL',
            9:'ID', 10:'ORG', 11:'PLATE_NUMBER',
            12: 'PROFESSION', 13:'GENDER'}


def clean_text(sentence):
    txt = sentence.strip()
    txt = txt.replace('..', '')
    txt = txt.replace('flj', '')
    txt = txt.replace('jlh', '')
    txt = txt.replace('ljh', '')
    txt = txt.replace('sorrysorry', '')
    txt = re.sub(r'nbsp;', '', txt)
    txt = re.sub(r'\x00', '', txt)
    txt = re.sub(r'--', '', txt)
    txt = re.sub(r'OOOOO', '', txt)
    txt = re.sub(r'000', '', txt)
    filtered_txt = [w for w in txt.split() if not w in stop_words]
    txt = " ".join(filtered_txt)
    return txt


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


largest_word = []


def getCharachters(word, charachterLookup):
    charIdx = []
    for x in word:
        try:
            charIdx.append(charachterLookup[x])
        except:
            charIdx.append(charachterLookup['UNK'])
    return charIdx


def generatePIIFeatures(Sentence):
    X_cases = []
    X_chars = []
    Sentence = Sentence.split()
    sequences = []

    if len(Sentence) // maxLength == 0:
        X_cases.append(createCasingMatrices(Sentence))
        X_chars.append(createCharsMatrices(Sentence))

    else:
        for j in range(len(Sentence) // maxLength):
            new_seq = Sentence[j * maxLength:(j + 1) * maxLength]
            X_cases.append(createCasingMatrices(new_seq))
            X_chars.append(createCharsMatrices(new_seq))
            sequences.append(new_seq)

        if len(Sentence) % maxLength > 0:
            new_seq = Sentence[(j + 1) * maxLength:]
            X_cases.append(createCasingMatrices(new_seq))
            X_chars.append(createCharsMatrices(new_seq))
            sequences.append(new_seq)

    return X_cases, X_chars


def paddingChars(Sentences):
    for i, sentence in enumerate(Sentences):
        if len(Sentences[i]) < maxLength:
            Sentences[i] += [[char2Idx['PAD']]] * (maxLength - len(Sentences[i]))
            Sentences[i] = pad_sequences(Sentences[i], charMaxSize, padding='post', value=char2Idx['PAD'])
        else:
            Sentences[i] = Sentences[i][:maxLength]
            Sentences[i] = pad_sequences(Sentences[i], charMaxSize, padding='post', value=char2Idx['PAD'])
    return np.array(Sentences)


def paddingCasing(Sentences):
    for i, sentence in enumerate(Sentences):
        if len(Sentences[i]) < maxLength:
            Sentences[i] += [case2Idx['PAD']] * (maxLength - len(Sentences[i]))
        else:
            Sentences[i] = Sentences[i][:maxLength]
    return np.array(Sentences)


def pred2label(pred):
    out = []
    for pred_i in pred:
        out_i = []
        for p in pred_i:
            p_i = np.argmax(p)
            if len(p) == len(idx2tag):
                out_i.append(idx2tag[p_i])
            else:
                out_i.append(ID2MEDICALTAG[p_i])
        out.append(out_i)
    return out


def test2label(pred):
    out = []
    for pred_i in pred:
        out_i = []
        for p in pred_i:
            if len(p) == len(idx2tag):
                out_i.append(idx2tag[p])
            else:
                out_i.append(ID2MEDICALTAG[p])
        out.append(out_i)
    return out


def getNUmberOfTags(x, tagName):
    if x == None:
        return []
    counts = []
    for chunk in x:
        counts.append(chunk.count(tagName))
    return counts


def get_piis(model_pii, sample_text, keras=False, summary=True):
    """### Generate PII tags"""

    pii_casing, pii_chars = generatePIIFeatures(sample_text)
    
    pii_csing = paddingCasing(pii_casing)
    pii_chars = paddingChars(pii_chars)
    
    max_sentences_per_chunk = 16
    pred_pii = model_pii.predict([pii_csing, pii_chars])
    pred_labels = pred2label(pred_pii)

    if not summary:
        return pred_labels
        
    else:
        results = {}
    
        results['count_pii_name'] = sum(getNUmberOfTags(pred_labels, 'NAME'))
        results['count_pii_id'] = sum(getNUmberOfTags(pred_labels, 'ID'))
        results['count_pii_phone'] = sum(getNUmberOfTags(pred_labels, 'PHONE'))
        results['count_pii_address'] = sum(getNUmberOfTags(pred_labels, 'ADDRESS'))
        results['count_pii_age'] = sum(getNUmberOfTags(pred_labels, 'AGE'))
        results['count_pii_date'] = sum(getNUmberOfTags(pred_labels, 'DATE'))
        results['count_pii_other'] = sum(getNUmberOfTags(pred_labels, 'OTHER'))
        results['count_pii_email'] = sum(getNUmberOfTags(pred_labels, 'EMAIL'))
        results['count_pii_org'] = sum(getNUmberOfTags(pred_labels, 'ORG'))
        results['count_pii_ssn'] = sum(getNUmberOfTags(pred_labels, 'SSN'))
        results['count_pii_plate_number'] = sum(getNUmberOfTags(pred_labels, 'PLATE_NUMBER'))
        results['count_pii_profession'] = sum(getNUmberOfTags(pred_labels, 'PROFESSION'))
        results['count_pii_gender'] = sum(getNUmberOfTags(pred_labels, 'GENDER'))
        
        return results, pred_labels
