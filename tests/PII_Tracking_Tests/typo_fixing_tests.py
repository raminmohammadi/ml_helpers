import unittest
from ML_Helpers.PII_Tracking_Helpers.typo_fixing import *

class Typo_Fixing_Tests(unittest.TestCase):

    def test_most_frequent_char_correct_answer(self) -> None:
        s = "aaaabhgfddhf"
        self.assertEqual(most_frequent_char(s), "a")

        s = "aaa"
        self.assertEqual(most_frequent_char(s), "a")

        s = "bbbbaaaa"
        self.assertEqual(most_frequent_char(s), "b")

        s = ""
        self.assertEqual(most_frequent_char(s), None)

    def test_typo_correct_answer(self) -> None:
        term = "abbbbbbc"
        self.assertEqual(typo(term), True)

        term = "bbbbb"
        self.assertEqual(typo(term), True)
    
    def test_typo_wrong_answer(self) -> None:
        term = "aabbccdd"
        self.assertEqual(typo(term), False)

        term = "apple"
        self.assertEqual(typo(term), False)

    def test_insert_char_correct_answer(self) -> None:
        original_string = "aple"
        char_to_insert = "p"
        position = 2
        self.assertEqual(insert_char(original_string, char_to_insert, position), "apple")

        original_string = "healt"
        char_to_insert = "h"
        position = 5
        self.assertEqual(insert_char(original_string, char_to_insert, position), "health")

        original_string = "ame"
        char_to_insert = "n"
        position = 0
        self.assertEqual(insert_char(original_string, char_to_insert, position), "name")

    def test_insert_char_raise_exception(self) -> None:
        with self.assertRaises(ValueError):
            original_string = ""
            char_to_insert = "a"
            position = "5d"
            insert_char(original_string, char_to_insert, position)

    def test_is_one_or_two_char_away_correct_answer (self) -> None:
        word1 = "airport"
        word2 = "airppry"
        self.assertEqual(is_one_or_two_char_away(word1, word2), True)

        word1 = "hospital"
        word2 = "hospiral"
        self.assertEqual(is_one_or_two_char_away(word1, word2), True)

        word1 = "search"
        word2 = "saarch"
        self.assertEqual(is_one_or_two_char_away(word1, word2), True)

    def test_is_one_or_two_char_away_wrong_answer (self) -> None:
        word1 = "air"
        word2 = "airport"
        self.assertEqual(is_one_or_two_char_away(word1, word2), False)

        word1 = "psychology"
        word2 = "psucologi"
        self.assertEqual(is_one_or_two_char_away(word1, word2), False)

        word1 = "camera"
        word2 = "search"
        self.assertEqual(is_one_or_two_char_away(word1, word2), False)

    def test_is_one_or_two_char_away_raise_exception (self) -> None:
        with self.assertRaises(ValueError):
            word1 = ""
            word2 = ""
            is_one_or_two_char_away(word1, word2)

        with self.assertRaises(TypeError):
            word1 = 123
            word2 = 456
            is_one_or_two_char_away(word1, word2)

    def test_fix_word_correct_answer(self) -> None:
        target = "elepjant"
        words_dict = {"e":["eel", "elephant", "egg"]}
        self.assertEqual(fix_word(target, words_dict), "elephant")

        target = "psucologi"
        words_dict: dict[str, list[str]] = {"p":["psycho", "psychology", "parrot"]}
        self.assertNotEqual(fix_word(target, words_dict), "psychology")

    def test_fix_word_wrong_answer(self) -> None:
        target = "appke"
        words_dict = {"a":["accent", "arm", "asterisk"]}
        self.assertNotEqual(fix_word(target, words_dict), "apple")

        target = "fragilr"
        words_dict = {"f":["fan", "face", "france"]}
        self.assertNotEqual(fix_word(target, words_dict), "fragile")

    def test_fix_word_raise_exception (self) -> None:
        with self.assertRaises(ValueError):
            target = "carrit"
            words_dict = {}
            fix_word(target, words_dict)

            target = ""
            words_dict = {"a":["accent", "arm", "asterisk"]}
            fix_word(target, words_dict)

        with self.assertRaises(TypeError):
            target = 123
            words_dict = 456
            fix_word(target, words_dict)


if __name__ == '__main__':
    unittest.main()
