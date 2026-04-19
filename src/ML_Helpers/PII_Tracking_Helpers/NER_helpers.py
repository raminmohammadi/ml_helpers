import random
import re
import numpy as np
from typing import List, Dict, Tuple
from .entity_validator import valid_entity, isClinicians, isPatient

def has_numbers(inputString):
    if not isinstance(inputString, str):
        raise TypeError(f"Input must be a string, but got {type(inputString).__name__} instead.") 
    
    return any(char.isdigit() for char in inputString)


def getIndicies(matchs, entity):
    """
    Extracts entities from the given matches for a provided regex pattern.

    Parameters:
    matchs (match): A match object from RE library.
    entity (str): The type of entity.

    Returns:
    list: A list of tuples, each containing the start index, end index, entity type and macthed word.
    """
    if not isinstance(matchs, re.Match):
        raise TypeError(f"Expected matchs object, but got {type(matchs).__name__} instead.")

    if not isinstance(entity, str):
        raise TypeError(f"Input must be a string, but got {type(entity).__name__} instead.")

    results = []
    if len(matchs.groups()) >= 1:
        for i in range(len(matchs.groups())):
            if matchs.start(i + 1) == -1:
                continue
            results.append((matchs.start(i + 1), matchs.end(i + 1), entity.upper(), matchs.groups()[i].lower()))
    else:
        results.append((matchs.start(), matchs.end(), entity.upper(), matchs[0].lower()))
    return results


def get_regex_entities(pii_regex: Dict[str, re.Pattern], text: str) -> List[Tuple[int, int, str]]:
    """
    Extracts entities from the given text based on provided regex patterns.

    Parameters:
    pii_regex (dict): A dictionary where keys are entity types and values are compiled regex patterns.
    text (str): The input text to search for entities.

    Returns:
    list: A list of tuples, each containing the start index, end index, and entity type.
    """
    if not isinstance(pii_regex, Dict):
        raise TypeError(f"Expected Dict, but got {type(pii_regex).__name__} instead.")

    if not isinstance(text, str):
        raise TypeError(f"Input must be a string, but got {type(text).__name__} instead.")

    counts = []

    # Iterate over each regex pattern in the dictionary
    for key, regex in pii_regex.items():
        # Find all matches of the regex in the text and add their positions and types to the list
        # counts.extend([(m.start(0), m.end(0), key.upper()) for m in re.finditer(regex, text)])
        groups = [getIndicies(x, key) for x in re.finditer(regex, text)]
        if len(groups) > 0:
            counts.extend(groups)
        else:
            continue
    counts = [x for y in counts for x in y]
    regex_entities = sorted(counts, key=lambda x: x[0])

    return regex_entities, counts


# Function to find the word indices
def find_word_indices(test_str): 
    """
    Find the start and end indices of each word in a given string along with the word itself.

    Parameters:
    test_str (str): The input string from which to find word indices.

    Returns:
    list: A list of tuples where each tuple contains the start index, end index, and the word itself.
    """
    if not isinstance(test_str, str):
        raise TypeError(f"Input must be a string, but got {type(test_str).__name__} instead.")

    word_indices = []
    start_index = 0
    
    for i in range(len(test_str)):
        if test_str[i] == " ":
            if start_index != i:
                word_indices.append((start_index, i, test_str[start_index:i]))
            start_index = i + 1

    if start_index != len(test_str):
        word_indices.append((start_index, len(test_str), test_str[start_index:]))
        
    return word_indices


# Function to create HTML with highlighted entities in filled boxes with random colors
def highlight_entities_with_filled_boxes_html(text, entities):
    """
    Highlight entities in a given text by enclosing them in filled boxes with random colors.

    Parameters:
    text (str): The input text containing the entities to be highlighted.
    entities (list): A list of tuples, where each tuple contains the start index, end index, and label of an entity.

    Returns:
    str: The HTML string with entities highlighted in filled boxes with random colors.
    """
    if not isinstance(text, str):
        raise TypeError(f"Input must be a string, but got {type(text).__name__} instead.")
    
    if not isinstance(entities, list):
        raise TypeError(f"Input must be a list, but got {type(entities).__name__} instead.")

    entities = sorted(entities, key=lambda x: x[0])

    highlighted_text = ""
    prev_end = 0

    # List of colors for the filled boxes
    box_colors = [
        'lightgreen', 'lightcoral', 'lightskyblue', 'lightsalmon',
        'lightpink', 'lightseagreen', 'lightsteelblue', 'lightyellow'
    ]

    for start, end, label in entities:
        # Add text before the entity
        highlighted_text += text[prev_end:start]

        # Choose a random color for the filled box
        color = random.choice(box_colors)

        # Enclose the entity in a box with a random color as background
        highlighted_text += (
            f"<div style='display:inline-block; background-color:{color}; "
            f"border:1px solid black; padding:2px;'>{text[start:end]} ({label})</div>"
        )
        prev_end = end

    # Add the remaining text
    highlighted_text += text[prev_end:]

    return highlighted_text


def _regex_value(regex_entities, word, start_index):
    """
    Find the regex value that matches the word based on its length and end index.

    Parameters:
    regex_entities (list): List of tuples containing regex entities.
    word (str): The current word.
    start_index (int): Start index of the current word.

    Returns:
    str or None: The matched regex value if found, otherwise None.
    """
    if not isinstance(word, str):
        raise TypeError(f"Input must be a string, but got {type(word).__name__} instead.")
    
    if not isinstance(start_index, int):
        raise TypeError(f"Input must be a int, but got {type(start_index).__name__} instead.")
    
    if not isinstance(regex_entities, list):
        raise TypeError(f"Input must be a list, but got {type(regex_entities).__name__} instead.")
    
    # Find regex entities where the end index of the word is within the range of the regex entity
    regex_ = [val_[2] for val_ in regex_entities if (start_index) in range(val_[0], val_[1]) or word.lower() in val_]
        
    # Return the first matched regex value if any, otherwise None
    if len(regex_) > 0:
        if all([x in regex_ for x in ['NAME', 'FIRST_NAME']]):
                return 'FIRST_NAME'
        elif all([x in regex_ for x in ['NAME', 'LAST_NAME']]):
                return 'LAST_NAME'
        return regex_[0]
    else:
        return None


def combine_regex_NER(text: str, NER_entities: list, regex_entities: list, word_indices: list):
    """
    Combine NER and regex-based entity recognition for text.

    Parameters:
    text (str): The input text to process.
    NER_entities (list): List of NER entity labels for each word in the text.
    regex_entities (list): List of regex entity tuples (start, end, label).
    word_indices (list): List of tuples indicating the start and end indices of each word in the text.

    Returns:
    tuple: A tuple containing:
        - visualization_entities (list): List of tuples with start index, end index, and entity label.
        - pred_labels_ (list): List of predicted labels for each word.
    """
    if not isinstance(text, str):
        raise TypeError(f"Input must be a string, but got {type(text).__name__} instead.")

    if not isinstance(regex_entities, list):
        raise TypeError(f"Input must be a list, but got {type(regex_entities).__name__} instead.")
    
    if not isinstance(NER_entities, list):
        raise TypeError(f"Input must be a list, but got {type(NER_entities).__name__} instead.")
    
    if not isinstance(word_indices, list):
        raise TypeError(f"Input must be a list, but got {type(word_indices).__name__} instead.")

    visualization_entities = []
    pred_labels_ = []

    # Iterate over each word and its corresponding indices
    for i, word in enumerate(text.split()):
        # Ensure the word length matches the length derived from word indices
        if len(word) == (word_indices[i][1] - word_indices[i][0]):
            # Get the regex entity value if it matches the word length and end index
            regex_ = _regex_value(regex_entities, word, word_indices[i][0])
            # Append NER entity if it is not 'OTHER' or '[PAD]' and no matching regex entity found
            if NER_entities[i] not in ['OTHER', '[PAD]'] and regex_ is None: 
                visualization_entities.append((word_indices[i][0], word_indices[i][1], NER_entities[i].upper()))
                pred_labels_.append(NER_entities[i].upper())
            # Append regex entity if a matching regex entity is found
            elif regex_ is not None:
                visualization_entities.append((word_indices[i][0], word_indices[i][1], regex_))
                pred_labels_.append(regex_.upper())
            else:
                pred_labels_.append('OTHER')

    return visualization_entities, pred_labels_


def form_knowledge(entity_type):
    """
    Returns a formatted string based on the given entity type.

    Parameters:
    entity_type (str): The type of entity to format (e.g., 'ADDRESS', 'NAME', 'ID').

    Returns:
    str: The formatted string corresponding to the entity type.
    """
    if not isinstance(entity_type, str):
        raise TypeError(f"Input must be a string, but got {type(entity_type).__name__} instead.")
    
    # Dictionary to map entity types to their corresponding formatted strings
    entity_map = {
        'ADDRESS': 'address is: ',
        'NAME': 'Name is: ',
        'PATIENT': 'Patient name is: ',
        'ID': 'ID is: ',
        'CLINICIANS': 'Clinician name is: ',
        'PHONE': 'Phone is: ',
        'GENDER': 'Gender is: ',
        'DOB': 'Date of birth is: ',
        'DATE': 'Date is: ',
        'SSN': 'Social security number is: '
    }

    # Return the corresponding formatted string or an empty string if the entity type is not found
    return entity_map.get(entity_type, '')


def updated_NER_list(text: str, NER_entities: list, word_indices: list, tausight_lexicons: dict):
    """
    Combine NER and regex-based entity recognition for text.

    Parameters:
    text (str): The input text to process.
    NER_entities (list): List of NER entity labels for each word in the text.
    regex_entities (list): List of regex entity tuples (start, end, label).
    word_indices (list): List of tuples indicating the start and end indices of each word in the text.
    tausight_lexicons (dict): Dictionary of Tausight's terminology 

    Returns:
    tuple: A tuple containing:
        - visualization_entities (list): List of tuples with start index, end index, and entity label.
        - NER_entities (list): List of predicted labels for each word.
    """

    if not isinstance(text, str):
        raise TypeError(f"Input must be a string, but got {type(text).__name__} instead.")

    if not isinstance(tausight_lexicons, dict):
        raise TypeError(f"Input must be a dict, but got {type(tausight_lexicons).__name__} instead.")
    
    if not isinstance(NER_entities, list):
        raise TypeError(f"Input must be a list, but got {type(NER_entities).__name__} instead.")
    
    if not isinstance(word_indices, list):
        raise TypeError(f"Input must be a list, but got {type(word_indices).__name__} instead.")
        
    words = text.split()
    final_entities_list = []
    words_entities = {}
    all_entities = []

    # Iterate over each word and its corresponding indices
    for i, word in enumerate(words): 
        if len(word) <= 2 and NER_entities[i] not in ['GENDER', 'AGE']:
            all_entities.append('OTHER')
            continue
        elif NER_entities[i] == 'INSURANCE':
            final_entities_list.append((word_indices[i][0], word_indices[i][1], 'INSURANCE'))
            words_entities[word.lower()] = 'INSURANCE'
            all_entities.append('INSURANCE')
        # Ensure the word length matches the length derived from word indices
        elif len(word) == (word_indices[i][1] - word_indices[i][0]):
            if NER_entities[i] not in ['OTHER', '[PAD]', 'WEIGHT']:
                min_idx = max(0, i - 4)
                max_idx = min(len(words), i + 4 + 1)
                close_neighboors = " ".join(words[min_idx:max_idx])   

                min_idx = max(0, i - 5)
                max_idx = min(len(words), i + 5 + 1)
                medium_neighboors = " ".join(words[min_idx:max_idx]) 

                min_idx = max(0, i - 10)
                max_idx = min(len(words), i + 10 + 1)
                far_neighboors = " ".join(words[min_idx:max_idx])  
                
                if i == 0:
                    temp_entities = NER_entities[0:1]
                elif i == len(words):
                    temp_entities = NER_entities[i - 1:i + 1]
                else:
                    temp_entities = NER_entities[i - 1:i + 1]

                condition, validated_entity = valid_entity(word, close_neighboors, medium_neighboors,
                                                            far_neighboors, temp_entities, tausight_lexicons)
                
                if condition: 
                    if validated_entity:
                        if validated_entity == 'NAME' and i > 0:
                            if all_entities[i - 1] == 'CLINICIANS':
                                term: Literal['CLINICIANS'] | Literal['PATIENT'] = 'CLINICIANS' if NER_entities[i] != 'PATIENT' else 'PATIENT'
                                final_entities_list.append((word_indices[i][0], word_indices[i][1], term))
                                words_entities[word.lower()] = term
                                all_entities.append(term)

                            elif all_entities[i - 1] == 'PATIENT':
                                final_entities_list.append((word_indices[i][0], word_indices[i][1], 'PATIENT'))
                                words_entities[word.lower()] = 'PATIENT'
                                all_entities.append('PATIENT')

                            elif all_entities[i - 1] == 'PATIENT_RELATIVES':
                                final_entities_list.append((word_indices[i][0], word_indices[i][1], 'PATIENT_RELATIVES'))
                                words_entities[word.lower()] = 'PATIENT_RELATIVES'
                                all_entities.append('PATIENT_RELATIVES')

                            else:
                                final_entities_list.append((word_indices[i][0], word_indices[i][1], 'NAME'))
                                words_entities[word.lower()] = 'NAME'
                                all_entities.append('NAME')

                        else:
                        # elif validated_entity:
                            if validated_entity == 'PHONE' and 'PATIENT' in all_entities[i - 20:i]:
                                validated_entity = 'PATIENT_PHONE'
    
                            final_entities_list.append((word_indices[i][0], word_indices[i][1], validated_entity))
                            words_entities[word.lower()] = validated_entity
                            all_entities.append(validated_entity)

                        # else:
                        #     all_entities.append('OTHER')                                
                    else:
                        all_entities.append('OTHER')
                else:
                    all_entities.append('OTHER')
            else:
                all_entities.append('OTHER')
        else:
            all_entities.append('OTHER')

    updated_entites = []
    for i, (word, entity) in enumerate(zip(words, all_entities)):
        if entity != 'OTHER':
            updated_entites.append(entity)
        else:
            if word.lower() in words_entities:
                if words_entities[word.lower()] in ['ADDRESS', 'NAME', 'PATIENT_NAME', 'CLINICIANS', 'HOSPITALS']:
                    if (words[i - 1].lower() in words_entities or words[i + 1].lower() in words_entities):
                        updated_entites.append(words_entities[word.lower()])
                    else:
                        updated_entites.append('OTHER')                    
                else:
                    updated_entites.append(words_entities[word.lower()])
            else:
                updated_entites.append('OTHER')

    return final_entities_list, words_entities, updated_entites
