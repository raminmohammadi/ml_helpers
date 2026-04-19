import numpy as np 
import random, re, sys, os
random.seed(42)
import pyonmttok
import tensorflow as tf

from bisect import *
from collections import Counter

from ..Common_Helpers.text_features import text_feats_generator

onmt_tokenizer = pyonmttok.Tokenizer("conservative", joiner_annotate=False, segment_case = True)

parent_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))

def getMedicalDiagnosis(x):
    keys = ['count_unique_icd10_bigram_word', 'count_icd9_bigram_word',
            'count_drug_word', 'count_unique_drug_word']
    # return [x[key] for key in keys]
    return {key:x[key] for key in keys}

def getTextFeatures(x):
    keys = ['stop_word_ratio', 'unique_word_ratio', 'density_number_char',
            'median_word_length_float', 'median_sentence_length_float']

    results = {key:x[key] for key in keys}

    # Order is important
    results.update(x['NNS_CountIdentifiers'])
    results['count_medical_term'] = x['count_medical_term']
    results.update(x['NNs_PII_counts'])

    return results


def getOtherTextFeatures(x):
    keys = ['number_of_numbers', 'special_char_ratio']
    # return [x[key] for key in keys]
    return {key:x[key] for key in keys}


def generateDataWordEmbeddingModel(document, text_feature_type = 'rfe', medical_codes = True):
    
    """
    @document: str, string of text alrady loaded into RAM
    @text_features_type: str, indicating the text features type [long, short, other, new]
    @does: generate and return list of [lda  topics, character embeddingm, 
                                        text features, meta data and text with the document]
    """

    results = {}

    text_features = text_feats_generator(text = document, 
                                         type_ = text_feature_type,
                                        medical_codes = medical_codes)
 
    other_textual_features = getOtherTextFeatures(text_features)
    textual_features = getTextFeatures(text_features)
                     
    results['nns_text_features'] = textual_features
    results['other_textual_features'] = other_textual_features
    results['dm_text_features'] = text_features['DM_PII_counts']
    results['dm_count_identifiers'] = text_features['DM_CountIdentifiers']
    
    if medical_codes:
        medical_diagnosis_features = getMedicalDiagnosis(text_features)
        results['medical_diagnosis_features'] = medical_diagnosis_features
        
    text_input = tf.cast(document, tf.string)
    results['text_input'] = tf.expand_dims(text_input, axis = 0)
    return results
