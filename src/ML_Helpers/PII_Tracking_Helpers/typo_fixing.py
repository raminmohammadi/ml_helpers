
from collections import Counter
import re, json

from .entity_validator import *

from ..config import TAUSIGHT_LEXICONS_DIR

word_dict = json.load(open(TAUSIGHT_LEXICONS_DIR + '/esplling_terms.json', 'r'))


def most_frequent_char(s):
    """
    Finds the most frequent character in a given string.

    Args:
        s (str): The input string.

    Returns:
        str: The character with the highest frequency. If the string is empty, returns None.
    """
    if not s:
        return None  # Handle empty string case
    
    # Create a Counter object to count occurrences of each character
    count = Counter(s)
    
    # Find the character with the maximum count
    most_common_char, most_common_count = count.most_common(1)[0]
    
    return most_common_char


def typo(term):
    """
    Determines if the input term has a high probability of being a typo based on character frequency.

    Args:
        term (str): The input term to check.

    Returns:
        bool: True if the most frequent character in the term constitutes more than 70% of the term, False otherwise.
    """
    character = most_frequent_char(term)
    if character and term.count(character) / len(term) > 0.7:
        return True
    return False


def insert_char(original_string, char_to_insert, position, replace = False):
    """
    Inserts a character at a specified position in a string.

    Args:
        original_string (str): The original string.
        char_to_insert (str): The character to insert.
        position (int): The position at which to insert the character.

    Returns:
        str: The modified string with the character inserted.
    """
    if isinstance(position, str):
        try:
            position = int(position)
        except:
            raise ValueError("position can not be converted to int")
    if replace:
        return original_string[:position-1] + char_to_insert + original_string[position:]
    else:
        return original_string[:position] + char_to_insert + original_string[position:]


def is_one_or_two_char_away(word1, word2):
    """
    Checks if two words are one or two character edits (insertions, deletions, or substitutions) away from each other.

    Args:
        word1 (str): The first word.
        word2 (str): The second word.

    Returns:
        bool: True if the words are one or two edits away from each other, False otherwise.
    """

    if len(word1) == 0 or len(word2) == 0 or not isinstance(word1, str) or not isinstance(word2, str):
        raise ValueError('Word can not be empty')

    word1 = word1.lower()
    word2 = word2.lower()

    if abs(len(word1) - len(word2)) > 2:
        return False

    # Ensure word1 is the shorter or equal length word
    if len(word1) >= len(word2):
        word1, word2 = word2, word1

    insertion_count = 0
    i = j = mismatches = 0
    k = p = insertion_count = 0
    while i < len(word1) and j < len(word2):
        if word1[i] != word2[j]:
            word1_copy = insert_char(word1, word2[j], i)
            insertion_count += 1
            if insertion_count <= 1:
                word1_copy = word1_copy[k:]
                word2_copy = word2[p:]
                while k < len(word1_copy) and p < len(word2_copy):
                    if word1_copy[i] != word2_copy[j]:
                        mismatches += 1
                        break
                    else:
                        p += 1
                        k += 1
            mismatches += 1
            if mismatches > 1:
                # Check for transpositions
                if (i + 1 < len(word1) and j + 1 < len(word2) and
                    word1[i - 1] == word2[j] and word1[i] == word2[j - 1]):
                    i += 1
                    mismatches -= 1  # Decrement mismatches as this is a transposition
                else:
                    if mismatches > 2:
                        return False
            else:
                if len(word1) == len(word2) or len(word1) == len(word2) - 2 or len(word1) == len(word2) - 1:
                    i += 1  # Only increment i if the words are the same length
        else:
            i += 1
        j += 1

    # Account for any remaining characters in the longer word
    if j < len(word2) - 1:
        mismatches += 1

    return mismatches <= 2


def fix_word(target, words_dict):
    """
    Attempts to fix a potentially erroneous word by suggesting the closest match from a dictionary.

    Args:
        target (str): The potentially erroneous word.
        words_dict (dict): A dictionary mapping starting letters to lists of words.

    Returns:
        str: The corrected word if a close match is found; otherwise, returns the original target.
    """

    if target=='':
        raise ValueError('String can not be empty')

    def is_valid(target):
        """
        Checks if the target is a valid term based on predefined criteria.

        Args:
            target (str): The term to validate.

        Returns:
            bool: True if the term is valid; otherwise, False.
        """
        return (is_valid_email(target) or is_valid_phone(target) or 
                is_valid_plate(target) or isDate(target) or 
                isMRN(target) or len(target) <= 3)

    if is_valid(target):
        return target
    
    if re.match(r'^[A-Za-z]', target) is not None:
        words = words_dict.get(target[0].lower(), [])
        if target.lower() in words:
            return target
        for word in words:
            if is_one_or_two_char_away(target, word):
                return word
    return target
