import numpy as np
import os, sys
import glob
import dask.dataframe as dd
import pandas as pd

import tensorflow as tf
from tensorflow.keras.utils import pad_sequences

from tqdm import tqdm
from dask.diagnostics import ProgressBar

import nltk
from nltk.corpus import stopwords
nltk.download('stopwords')

from .text_normalization import clean_text

long_chars = " 0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.,-_()[]{}!?:;#'\"/\\%$`&=*+@^~|><"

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

def createCasingMatrices(sentence):
    # :: Hard coded case lookup ::
    case2Idx = {'numeric': 0, 'allLower':1, 'allUpper':2, 'initialUpper':3,
                'other':4, 'mainly_numeric':5, 'contains_digit': 6, 'PADDING_TOKEN':7}
    
    caseEmbeddings = np.identity(len(case2Idx), dtype='float32')
    caseIndices = []
    for word in sentence:  
        largest_word.append(word)
        casing = 'other'

        if word.isdigit(): #Is a digit
            casing = 'numeric'
        elif numDigits(word) > 0.5:
            casing = 'mainly_numeric'
        elif isLower(word): #All lower case
            casing = 'allLower'
        elif isUpper(word): #All upper case
            casing = 'allUpper'
        elif word[0].isupper(): #is a title, initial char upper, then all lower
            casing = 'initialUpper'
        elif numDigits(word) > 0:
            casing = 'contains_digit'
        caseIndices.append(case2Idx[casing])            
    return caseIndices

case2Idx = {'numeric': 0, 'allLower':1, 'allUpper':2, 'initialUpper':3,
            'other':4, 'mainly_numeric':5, 'contains_digit': 6, 'PADDING_TOKEN':7}
caseEmbeddings = np.identity(len(case2Idx), dtype='float32')


def getCharachters(word, charachterLookup):
    charIdx = []
    for x in word:
        try:
            charIdx.append(charachterLookup[x])
        except:
            charIdx.append(charachterLookup['UNKNOWN'])
    return charIdx


def createCharsMatrices(sentence):
    """
    creates a matrix with an array of indices for all words within the sentence, 
    an array of case indices for all word in the sentence, a multidimensional array of  
    charachter indices for each word within the sentence and an array of label indices for
    all words within the sentence
    """        
    char2Idx = {"PADDING":1, "UNKNOWN":0}
    for c in long_chars:
        char2Idx[c] = len(char2Idx)
    charIndices = []
    for word in sentence:  
        charIdx = getCharachters(word, char2Idx)
        charIndices.append(charIdx)
    return charIndices


char2Idx = {"PADDING":1, "UNKNOWN":0}
for c in long_chars:
    char2Idx[c] = len(char2Idx)
    
charsEmbeddings = np.identity(len(char2Idx), dtype='float32')

def generatePIIFeatures(document, _Slength, splitSize = 32, text = False):
    if not text:
        document = open(document, 'r').read()
    document = document[:_Slength]
    
    X_cases = []
    X_chars = []
    Sentence = document.split()
    
    for i in range(0, len(Sentence), splitSize):      
        new_seq = Sentence[i:i + splitSize]
        X_cases.append(createCasingMatrices(new_seq))
        X_chars.append(createCharsMatrices(new_seq))
        
    return [X_cases, X_chars]

def mapFunction(partition, _Slength, text = False):
    return partition.apply(lambda x: generatePIIFeatures(x, _Slength, text = text))


def _get_data(data, _Slength, text = False):
    
    features = {'casing_embedding':[], 'characters_embedding':[], 'File':[]}
    
    if text:
        ddf = dd.from_pandas(data['snippet'], npartitions=60)
    else:
        ddf = dd.from_pandas(data['File'], npartitions=60)
    dds_out = ddf.map_partitions(mapFunction, _Slength, text = text,
                                 meta=('result', object))

    with ProgressBar():
        dds_out.compute(scheduler = 'processes')
    
    features['casing_embedding'] = [x[0] for x in dds_out]
    features['characters_embedding'] = [x[1] for x in dds_out]
    features['File'] = data['File'].values.tolist()
    
    return features



def paddingChars(Sentences, value, _Slength, _Clength):
    for i, sentence in enumerate(Sentences):
        if len(Sentences[i]) < _Slength:
            Sentences[i] = Sentences[i] + [[1]] * (_Slength - len(Sentences[i]))
            Sentences[i] = pad_sequences(Sentences[i], _Clength, padding='post', value=value)
        else:
            Sentences[i] = Sentences[i][:_Slength]    
            Sentences[i] = pad_sequences(Sentences[i], _Clength, padding='post', value=value)
    return np.array(Sentences)

def paddingCasing(Sentences, _Slength):
    for i, sentence in enumerate(Sentences):
        if len(Sentences[i]) < _Slength:
            Sentences[i] = Sentences[i] + [7] * (_Slength - len(Sentences[i]))
        else:
            Sentences[i] = Sentences[i][:_Slength]            
    return np.array(Sentences)


idx2tag = {0: 'OTHER', 1:'ID', 2:'PHONE', 
           3:'ADDRESS', 4:'DATE', 5:'NAME', 
           6:'EMAIL', 7:'AGE', 8:'ORG', 9:'PAD'}

ID2MEDICALTAG = {0:'[PAD]', 1:'OTHER', 2:'NAME', 3:'ADDRESS', 
            4: 'SSN', 5:'DATE', 6:'AGE', 7:'PHONE', 8:'EMAIL',
            9:'ID', 10:'ORG', 11:'PLATE_NUMBER', 
            12: 'PROFESSION', 13:'GENDER'}

def pred2label(pred):
    out = []
    for pred_i in pred:
        out_i = []
        for p in pred_i:
            p_i = np.argmax(p)
            out_i.append(ID2MEDICALTAG[p_i])
        out.append(out_i)
    return out

def test2label(pred):
    out = []
    for pred_i in pred:
        out_i = []
        for p in pred_i:
            out_i.append(ID2MEDICALTAG[p])
        out.append(out_i)
        
    return out
    
    
def getPIICounts(x):
    for chunk in x:
        np.unique(x,return_counts=True)
        
def getNUmberOfTags(x, tagName):
    if x == None:
        return []
    counts = []
    for chunk in x:
        counts.append(chunk.count(tagName))
    return counts

def getTotalNUmberOfTags(x):
    if x == None:
        return {}
    counts = []
    tags = ['OTHER', 'ID', 'PHONE', 'ADDRESS', 'DATE', 'NAME', 'EMAIL', 'AGE', 'ORG', 'PAD']
    for chunk in x:
        chunk_counts = {}
        for tagName in tags:
            chunk_counts[tagName] = chunk.count(tagName)
        counts.append(chunk_counts)
    return counts


def pickFirstValues(x):
    if pd.isna(x):
        return None
    if x == '[-nan(ind)]':
        return None
    x = x.split(',')
    x = [y.replace('[', "").replace(']', "").strip('"').replace(" ", "").replace("'", "").replace("''", "").split(',')[0] for y in x]
    x = float(x[0])
    return x

def pickFirstTags(x):
    if len(x) != 0:
        return int(x[0])
    else:
        return 0
def getColumnNmaes(model_keys, model_index):
    return {key:key.replace(' [' + str(model_index) + ']', '_model_' + str(model_index)) for key in model_keys}
