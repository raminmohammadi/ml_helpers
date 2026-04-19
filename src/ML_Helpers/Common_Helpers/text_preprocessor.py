import os, sys
import pickle
import numpy as np
import dask.dataframe as dd
import pandas as pd
import warnings
import logging

from tqdm import tqdm
from dask.diagnostics import ProgressBar
from dataclasses import dataclass

from .text_features import text_feats_generator

def mapFunction(partition, char2Idx,_Slength,
                text_feature_type, medical_codes,
                text):
    """
    Mapping function for dask partitios
    """
    
    return partition.apply(lambda x: generateData(x, char2Idx, _Slength,
                                                  text_feature_type = text_feature_type,
                                                  medical_codes = medical_codes,
                                                  text = text))


def getMedicalDiagnosis(x):
    keys = ['count_unique_icd10_bigram_word', 'count_idc9_bigram_word',
            'count_drug_word', 'count_unique_drug_word']
    return [x[key] for key in keys]

def getTextFeatures(x, text_feature_type):
    if text_feature_type not in ['rfe', 'optimized', 'long', 'short']:
        raise ValueError('Only select one of the [rfe, optimized, long, short] options')
    
    if text_feature_type == 'rfe':
        keys = ['stop_word_ratio', 'unique_word_ratio', 'density_number_char',
               'median_word_length_float', 'median_sentence_length_float',
                'NNS_CountIdentifiers', 'count_medical_term', 'NNs_PII_counts']
        
    elif text_feature_type == 'optimized':
        keys = ['stop_word_ratio', 'unique_word_ratio', 'density_number_char',
               'median_word_length_float', 'median_sentence_length_float',
                'NNS_CountIdentifiers', 'count_medical_term',
                'count_unique_icd10_bigram_word', 'NNs_PII_counts']        
    else:
        keys = ['stop_word_ratio', 'unique_word_ratio', 'density_number_char',
               'median_word_length_float', 'median_sentence_length_float',
                'NNS_CountIdentifiers', 'count_medical_term',
               'count_unique_icd10_bigram_word', 'NNs_PII_counts']
        
    return np.hstack([x[key] for key in keys])

def getOtherTextFeatures(x):
    keys = ['number_of_numbers', 'special_char_ratio']
    return [x[key] for key in keys]


def generateData(document, char2Idx, _Slength,
                 text_feature_type, medical_codes,
                 text):
    
    """
    @document: DataFrame, Dataframe with column containing data filename and path
    @char2Idx: dictionary, character to index
    @_Slength: int, maximum number of characters per document    
    @text_feature_type: str, indicating the text features type [long, short, rfe, optimized]
    @medical_codes: bool,
    @text: bool, indicating if the given data is string or filePath
    @wordEmbedding: bool, indicating if we are using word level or character level data embedding 
    @does: generate and return list of [lda  topics, character embeddingm, 
                                        text features, meta data and text with the document]
    """
                     
    if text_feature_type not in ['rfe', 'optimized', 'long', 'short']:
        raise ValueError('Only select one of the [rfe, optimized, long, short] options')

    results = {}
        
    if not text:
        if os.path.getsize(document) > 2000000:
            document = open(document, 'r').read()[:2000000]
        else:
            document = open(document, 'r').read()    
            

    text_features = text_feats_generator(text = document, 
                                         type_ = text_feature_type, 
                                         medical_codes = medical_codes)
    
        
    other_textual_features = getOtherTextFeatures(text_features)
    textual_features = getTextFeatures(text_features, text_feature_type = text_feature_type)
    
                     
    results['text_features'] = textual_features
    results['other_textual_features'] = other_textual_features
    results['dm_text_features'] = text_features['DM_PII_counts']
    results['dm_count_identifiers'] = text_features['DM_CountIdentifiers']
    
    if medical_codes:
        medical_diagnosis_features = getMedicalDiagnosis(text_features)
        results['medical_diagnosis_features'] = medical_diagnosis_features
        

    results['snippet'] = document
    return results
        

def generate_PHILs_data(phils_result, char2Idx, _Slength,
                       text_feature_type, medical_codes = False, 
                        text=True):
    
    """
    @phils_results: DataFrame, Dataframe with column containing data filename and path
    @char2Idx: dictionary, character to index
    @_Slength: int, maximum number of characters per document    
    @text_feature_type: str, indicating the text features type [long, short, rfe, optimized]
    @medical_codes: bool,
    @text: bool, indicating if the given data is string or filePath
    @wordEmbedding: bool, indicating if we are using word level or character level data embedding 
    @does: generate and return list of [lda  topics, character embeddingm, 
                                        text features, meta data and text with the document]
    """
    if text_feature_type not in ['rfe', 'optimized', 'long', 'short']:
        raise ValueError('Only select one of the [rfe, optimized, long, short] options')
        
    phils_set = {}
    
    ddf = dd.from_pandas(phils_result['snippet'], npartitions=512)
    dds_out = ddf.map_partitions(mapFunction, char2Idx, _Slength,
                                 text_feature_type,
                                 medical_codes, text,
                                 meta=('result', object)).compute(scheduler = 'processes')

    if medical_codes:
        phils_set['medical_diagnosis_features'] = [x['medical_diagnosis_features'] for x in dds_out]
        
    phils_set['text_features'] = [x['text_features'] for x in dds_out]        
    phils_set['other_textual_features'] = [x['other_textual_features'] for x in dds_out]
    
    return phils_set
                            

def generate_data(files, char2Idx, _Slength,
                  text_feature_type, medical_codes = False,
                  text=False):
    
    """
    @files: DataFrame, Dataframe with column containing data filename and path
    @char2Idx: dictionary, character to index
    @_Slength: int, maximum number of characters per document    
    @text_feature_type: str, indicating the text features type [long, short, rfe, optimized]
    @medical_codes: bool,
    @text: bool, indicating if the given data is string or filePath
    @wordEmbedding: bool, indicating if we are using word level or character level data embedding 
    @does: generate and return list of [lda  topics, character embeddingm, 
                                        text features, meta data and text with the document]
    """

    ## only ['rfe', 'optimized'] file types allowed

    if text_feature_type not in ['rfe', 'optimized']:
        raise ValueError('Only select one of the [rfe, optimized] options')
        
    data_set = {}
    

    ## Both columsn names 'FileNames' and 'File' are present in source files
    try:
        ddf = dd.from_pandas(files['FileNames'], npartitions=60)
    except:
        ddf = dd.from_pandas(files['File'], npartitions=60)

    with ProgressBar():
        dds_out = ddf.map_partitions(mapFunction, char2Idx, _Slength,
                                     text_feature_type = text_feature_type,
                                     medical_codes = medical_codes, 
                                     text = text,  
                                     meta=('result', object)).compute(scheduler = 'processes')

    if medical_codes:
        data_set['medical_diagnosis_features'] = [x['medical_diagnosis_features'] for x in dds_out]
        
    data_set['text_features'] = [x['text_features'] for x in dds_out]        
    data_set['dm_text_features'] = [x['dm_text_features'] for x in dds_out]        
    data_set['dm_count_identifiers'] = [x['dm_count_identifiers'] for x in dds_out]        
    data_set['other_textual_features'] = [x['other_textual_features'] for x in dds_out]
    data_set['snippet'] = [x['snippet'] for x in dds_out]
    try:
        data_set['FileNames'] = files['FileNames'].values.tolist()
    except:
        data_set['FileNames'] = files['File'].values.tolist()
    data_set['labels'] = [0 if 'NON_PHIS' in f else 1 for f in data_set['FileNames']]
    
    return data_set
