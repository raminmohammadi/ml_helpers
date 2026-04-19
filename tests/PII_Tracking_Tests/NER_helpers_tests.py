import unittest
import re

from ML_Helpers.PII_Tracking_Helpers.NER_helpers import *
from ML_Helpers.Common_Helpers.text_features import getPiiRegex

pii_regex = getPiiRegex(pii_tracking=True)

class NER_Helpers_Tests(unittest.TestCase):

    def test_has_numbers_correct_answer(self) -> None:
        inputString = "abc123def"
        self.assertEqual(has_numbers(inputString), True)

        inputString = "1234"
        self.assertEqual(has_numbers(inputString), True)

        inputString = "This string 123 has numbers in it"
        self.assertEqual(has_numbers(inputString), True)

    def test_has_numbers_wrong_answer(self) -> None:
        inputString = "abcdef"
        self.assertEqual(has_numbers(inputString), False)

        inputString = "Twenty Five"
        self.assertEqual(has_numbers(inputString), False)

        inputString = "This sentence has no numbers"
        self.assertEqual(has_numbers(inputString), False)

    def test_has_numbers_raise_error(self) -> None:
        with self.assertRaises(TypeError):
            inputString = 12345
            has_numbers(inputString)

    def test_get_regex_entities_correct_answer(self) -> None:
        text = 'Contact us on this email address - contact@tausight.com for further information'
        self.assertEqual(get_regex_entities(pii_regex, text)[0][0][:3], ((35,55,"EMAIL")))

    def test_get_regex_entities_raise_exception(self) -> None:
        with self.assertRaises(TypeError):
            text = 'Contact us on this email address - contact@tausight.com for further information'
            get_regex_entities(pii_regex, text)

            text = 1234
            get_regex_entities(pii_regex, text)

    def test_find_word_indices_correct_answer(self) -> None:
        test_str = "This is a test sentence"
        self.assertEqual(find_word_indices(test_str), [(0,3,"This"), (5,6, "is"), (8,8,"a"), (10,13,"test"), (15,23,"sentence")])

    def test_find_word_indices_raise_error(self) -> None:
        with self.assertRaises(TypeError):
            test_str = 12345
            find_word_indices(test_str)

    def test_form_knowledge_correct_answer(self) -> None:
        entity_type = "PHONE"
        self.assertEqual(form_knowledge(entity_type), "Phone is: ")

        entity_type = "ID"
        self.assertEqual(form_knowledge(entity_type), "ID is: ")

    def test_form_knowledge_wrong_answer(self) -> None:
        entity_type = "DOCTOR"
        self.assertEqual(form_knowledge(entity_type), "")

    def test_form_knowledge_raise_error(self) -> None:
        ## Test when wrong data type is passed to the function
        with self.assertRaises(TypeError):
            entity_type = 1234
            form_knowledge(entity_type)


if __name__ == '__main__':
    unittest.main()
