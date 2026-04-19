import unittest
from ML_Helpers.PII_Tracking_Helpers.entity_validator import *

class Entity_Validator_Tests(unittest.TestCase):

    def test_find_closest_to_center_index_correct_answer(self) -> None:
        term_list = ["apple", "banana", "cherry", "apple", "date", "apple"]
        term = "apple"
        self.assertEqual(find_closest_to_center_index(term, term_list), 3)

    def test_find_closest_to_center_index_raise_exception(self) -> None:
        # Test for exception when term doesnt exist
        with self.assertRaises(ValueError):
            term_list = ["apple", "banana", "cherry", "apple", "date", "apple"]
            term = "car"
            find_closest_to_center_index(term, term_list)

    def test_containsState_correct_answer(self) -> None:
        term = "ma"
        self.assertEqual(containsState(term), True)

    def test_containsState_incorrect_answer(self) -> None:
        term = "mas"
        self.assertEqual(containsState(term), False)

        term = "2ma"
        self.assertEqual(containsState(term), False)

    def test_containsState_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            containsState(term)

    def test_containsCities_correct_answer(self) -> None:
        term = "boston"
        self.assertEqual(containsCities(term), True)

    def test_containsCities_wrong_answer(self) -> None:
        term = "test"
        self.assertEqual(containsCities(term), False)

        term = "2boston"
        self.assertEqual(containsCities(term), False)

    def test_containsCities_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            containsCities(term)

    def test_containsCounties_correct_answer(self) -> None:
        term = "essex"
        self.assertEqual(containsCounties(term), True)

    def test_containsCounties_wrong_answer(self) -> None:
        term = "boston"
        self.assertEqual(containsCounties(term), False)

        term = "2essex"
        self.assertEqual(containsCounties(term), False)

    def test_containsCounties_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            containsCounties(term)

    def test_containsZip_correct_answer(self) -> None:
        term = "02125"
        self.assertEqual(containsZip(term), True)

    def test_containsZip_wrong_answer(self) -> None:
        term = "2125"
        self.assertEqual(containsZip(term), False)

        term = "02125t"
        self.assertEqual(containsZip(term), False)

    def test_containsZip_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12353
            containsZip(term)

    def test_containsCountries_correct_answer(self) -> None:
        term = "canada"
        self.assertEqual(containsCountries(term), True)

    def test_containsCountries_wrong_answer(self) -> None:
        term = "canad"
        self.assertEqual(containsCountries(term), False)

        term = ".canada"
        self.assertEqual(containsCountries(term), False)
    
    def test_containsCountries_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            containsCountries(term)

    def test_isCityWithSuffix_correct_answer(self) -> None:
        term = "capetown"
        self.assertEqual(isCityWithSuffix(term), True)

    def test_isCityWithSuffix_wrong_answer(self) -> None:
        term = "town"
        self.assertEqual(isCityWithSuffix(term), False)

        term = "1town"
        self.assertEqual(isCityWithSuffix(term), False)

    def test_isCityWithSuffix_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            isCityWithSuffix(term)

    def test_isCityWithPrefix_correct_answer(self) -> None:
        term = "northend"
        self.assertEqual(isCityWithPrefix(term), True)

    def test_isCityWithPrefix_wrong_answer(self) -> None:
        term = "north"
        self.assertEqual(isCityWithPrefix(term), False)

        term = "north3"
        self.assertEqual(isCityWithPrefix(term), False)

    def test_isCityWithPrefix_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            isCityWithPrefix(term)

    def test_isAddress_correct_answer(self) -> None:
        term = 'lee'
        far_neighboors = 'the patient is living at 25 lee st, Boston, MA and visited the office today'
        self.assertEqual(isAddress(term, far_neighboors), True)     
        
        far_neighboors = 'the patient is living at 25 lee st in ma and visited the office today'
        self.assertEqual(isAddress(term, far_neighboors), True)     

        far_neighboors = 'the patient is living at 25 lee st essex and visited the office today'
        self.assertEqual(isAddress(term, far_neighboors), True)     

        term = 'north-end'
        far_neighboors = 'the patient is living at 25 lee st in boston and visited the office today'
        self.assertEqual(isAddress(term, far_neighboors), True)

    def test_isAddress_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 123
            far_neighboors = 'the patient is living at 25 lee and visited the office today'         
            isAddress(term, far_neighboors)

            term = 'lee'
            far_neighboors = 1234
            isAddress(term, far_neighboors)

    def test_is_Ethnicity_correct_answer(self) -> None:
        term = "belgian"
        self.assertEqual(is_Ethnicity(term), True)

    def test_is_Ethnicity_wrong_answer(self) -> None:
        term = "belgians"
        self.assertEqual(is_Ethnicity(term), False)

    def test_is_Ethnicity_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            is_Ethnicity(term)

            term = 'BELGIAN_'
            is_Ethnicity(term)

    def test_is_valid_email_correct_answer(self) -> None:
        term = "test@gmail.com"
        self.assertEqual(is_valid_email(term), True)

    def test_is_valid_email_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12122.12
            is_valid_email(term)

    def test_is_valid_plate_correct_answer(self) -> None:
        term = "5XRS75"
        self.assertEqual(is_valid_plate(term), True)

    def test_is_valid_plate_wrong_answer(self) -> None:
        term = "43he"
        self.assertEqual(is_valid_plate(term), False)

    def test_is_valid_plate_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12344
            is_valid_plate(term)

    def test_is_job_title_correct_answer(self) -> None:
        term = "fellow"
        self.assertEqual(is_job_title(term), True)

    def test_is_job_title_wrong_answer(self) -> None:
        term = "fellows"
        self.assertEqual(is_job_title(term), False)

    def test_is_job_title_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            is_job_title(term)

    def test_is_valid_phone_correct_answer(self) -> None:
        term = "(123)456-7890"
        self.assertEqual(is_valid_phone(term), True)

    def test_is_valid_phone_wrong_answer(self) -> None:
        term = "(12)456-7890"
        self.assertEqual(is_valid_phone(term), False)

        term = "123 4567 8901"
        self.assertEqual(is_valid_phone(term), False)

    def test_is_valid_phone_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            is_valid_phone(term)

    def test_is_patient_phone_correct_answer(self) -> None:
        text = "daughter tina 6174537642"
        self.assertEqual(is_patient_phone(text), True)

    def test_is_patient_phone_wrong_answer(self) -> None:
        text = "tina 6174537642"
        self.assertEqual(is_patient_phone(text), False)

    def test_is_patient_phone_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            text = 123232
            is_patient_phone(text)

    def test_is_clinicians_phone_correct_answer(self) -> None:
        text = "PCP 6174537642"
        self.assertEqual(is_clinicians_phone(text), True)

    def test_is_clinicians_phone_wrong_answer(self) -> None:
        text = "tina 6174537642"
        self.assertEqual(is_clinicians_phone(text), False)

    def test_is_clinicians_phone_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            text = 12
            is_clinicians_phone(text)

    def test_find_driver_license_patterns_correct_answer(self) -> None:
        term = "license number 6327328329"
        self.assertEqual(find_driver_license_patterns(term), True)

    def test_find_driver_license_patterns_wrong_answer(self) -> None:
        term = "licencee 233232"
        self.assertEqual(find_driver_license_patterns(term), False)

    def test_find_driver_license_patterns_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            find_driver_license_patterns(term)

    def test_is_driver_license_number_correct_answer(self) -> None:
        term = "6327328329"
        far_neighboors = "license number 6327328329"
        self.assertEqual(is_driver_license_number(term, far_neighboors), True)

    def test_is_driver_license_number_wrong_answer(self) -> None:
        term = "6327328329"
        far_neighboors = "liecense number 6327328329"
        self.assertEqual(is_driver_license_number(term, far_neighboors), False)

    def test_is_driver_license_number_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 6327328329
            far_neighboors = "license number 6327328329"
            is_driver_license_number(term, far_neighboors)

    def test_isDOB_correct_answer(self) -> None:
        text = "patient was born on 10/11/23"
        self.assertEqual(isDOB(text), True)

    def test_isDOB_wrong_answer(self) -> None:
        text = "patients was born druing winter"
        self.assertEqual(isDOB(text), False)

    def test_isDOB_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            text = 12
            isDOB(text)

    def test_isDate_correct_answer(self) -> None:
        term = "10/11/23"
        self.assertEqual(isDate(term), True)

        term = "10/11/2023"
        self.assertEqual(isDate(term), True)

        term = "23-10-23"
        self.assertEqual(isDate(term), True)

        term = "2023-10-23"
        self.assertEqual(isDate(term), True)

        term = "january"
        self.assertEqual(isDate(term), True)

        term = "1984"
        self.assertEqual(isDate(term), True)

    def test_isDate_wrong_answer(self) -> None:
        term = "10/11/2135"
        self.assertEqual(isDate(term), False)

        term = "10/11/1456"
        self.assertEqual(isDate(term), False)

        term = "23-10-2123"
        self.assertEqual(isDate(term), False)

        term = "2123-10-23"
        self.assertEqual(isDate(term), False)

        term = "januarys"
        self.assertEqual(isDate(term), False)

        term = "2045"
        self.assertEqual(isDate(term), False)

    def test_isDate_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 1221
            isDate(term)

    def test_isAge_correct_answer(self) -> None:
        close_neighboors = "and rey madi with age 32y he joined the office"
        self.assertEqual(isAge(close_neighboors), True)

        close_neighboors = "patient rey madi with age 32 y/o he joined the office"
        self.assertEqual(isAge(close_neighboors), True)

        close_neighboors = "patient rey madi with age 32 years old he joined the office"
        self.assertEqual(isAge(close_neighboors), True)

        close_neighboors = "and the patient is 32 year old"
        self.assertEqual(isAge(close_neighboors), True)

    def test_isAge_wrong_answer(self) -> None:
        close_neighboors = "patient rey was here 32 years later he joined the office"
        self.assertEqual(isAge(close_neighboors), False)


    def test_isAge_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            close_neighboors = 12212
            isAge(close_neighboors)

    def test_isMRN_correct_answer(self) -> None:
        close_neighboors = "patient mrn: 21424123"
        self.assertEqual(isMRN(close_neighboors), True)

    def test_isMRN_wrong_answer(self) -> None:
        close_neighboors = "patient 2124123"
        self.assertEqual(isMRN(close_neighboors), False)

    def test_isMRN_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            close_neighboors = 121321412
            isMRN(close_neighboors)

    def test_isName_correct_answer(self) -> None:
        term = "boston"
        self.assertEqual(isName(term), True)

    def test_isName_wrong_answer(self) -> None:
        term = "tes2st"
        self.assertEqual(isName(term), False)

    def test_isName_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 1223
            isName(term)

    def test_is_valid_url_correct_answer(self) -> None:
        term = "www.tausight.com"
        self.assertEqual(is_valid_url(term), True)

    def test_is_valid_url_wrong_answer(self) -> None:
        term = "www.tausight-com"
        self.assertEqual(is_valid_url(term), False)

    def test_is_valid_url_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            is_valid_url(term)

    def test_isGender_correct_answer(self) -> None:
        term = "female"
        self.assertEqual(isGender(term), True)

    def test_isGender_wrong_answer(self) -> None:
        term = "femals"
        self.assertEqual(isGender(term), False)

    def test_isGender_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 1212
            isGender(term)

    def test_is_marital_status_correct_answer(self) -> None:
        term = "widowed"
        self.assertEqual(is_marital_status(term), True)

    def test_is_marital_status_wrong_answer(self) -> None:
        term = "widows"
        self.assertEqual(is_marital_status(term), False)

    def test_is_marital_status_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 12
            is_marital_status(term)

    def test_is_valid_credit_card_correct_answer(self) -> None:
        term = "4024720001231239"
        self.assertEqual(is_valid_credit_card(term), True)

    def test_is_valid_credit_card_wrong_answer(self) -> None:
        term = "3566002020360500"
        self.assertEqual(is_valid_credit_card(term), False)

    def test_is_valid_credit_card_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 3566002020360500
            is_valid_credit_card(term)

    def test_is_creditcard_number_correct_answer(self) -> None:
        term = "4024-72000123-1239"
        self.assertEqual(is_creditcard_number(term), True)

    def test_is_creditcard_number_wrong_answer(self) -> None:
        term = "3566-00202036-0500"
        self.assertEqual(is_creditcard_number(term), False)

    def test_is_creditcard_number_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 3566002020360500
            is_creditcard_number(term)

    def test_is_organization_correct_answer(self) -> None:
        term = "orthopedics"
        sentence = "patient will be visiting orthopedics department today at 1 PM"
        self.assertEqual(is_organization(term, sentence), True)

    def test_is_organization_wrong_answer(self) -> None:
        term = "pediatrics"
        sentence = "branch of medicine dealing with children healthcare is called pediatrics"
        self.assertEqual(is_organization(term, sentence), False)

    def test_is_organization_raise_exception(self) -> None:
         # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            term = 345
            sentence = "patient will be visiting orthopedics department today at 1 PM in room 345"
            is_organization(term, sentence)

            term = "pediatrics"
            sentence = 567
            is_organization(term, sentence)

    def test_isPatient_correct_answer(self) -> None:
        close_neighboors = "and rey madi with age 32y he joined the office"
        far_neighboors = "patient mrn: 21424123"
        self.assertEqual(isPatient(close_neighboors, far_neighboors), True)

        close_neighboors = "patient rey madi with age 32y he joined the office"
        far_neighboors = "mrn: 21424123"
        self.assertEqual(isPatient(close_neighboors, far_neighboors), True)

        close_neighboors = "patient rey madi joined the office. he was born on 01/15/1988"
        far_neighboors = "mrn: 21424123"
        self.assertEqual(isPatient(close_neighboors, far_neighboors), True)

        close_neighboors = "patient rey madi with age 32 y/o he joined the office"
        far_neighboors = "patient mrn: 21424123"
        self.assertEqual(isPatient(close_neighboors, far_neighboors), True)
    
    def test_isPatient_wrong_answer(self) -> None:
        close_neighboors = "information about the hospital is as follows"
        far_neighboors = "21424123"
        self.assertEqual(isPatient(close_neighboors, far_neighboors), False)

    def test_isPatient_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            close_neighboors = 1234
            far_neighboors = "patient mrn 21424123"
            isPatient(close_neighboors, far_neighboors)

            close_neighboors = "patient rey madi with age 32 y/o he joined the office"
            far_neighboors = 21424123
            isPatient(close_neighboors, far_neighboors)

    def test_isRelatives_correct_answer(self) -> None:
        close_neighboors = "patient rey madi was visited by patient's brother today"
        self.assertEqual(isRelatives(close_neighboors), True)

        close_neighboors = "patient rey madi emergency contact is listed below"
        self.assertEqual(isRelatives(close_neighboors), True)

    def test_isRelatives_wrong_answer(self) -> None:
        close_neighboors = "patient rey madi with age 32y he joined the office"
        self.assertEqual(isRelatives(close_neighboors), False)

    def test_isRelatives_raise_exception(self) -> None:
        # Test for exception when there is a type mismatch for function parameter
        with self.assertRaises(TypeError):
            close_neighboors = 1234
            isRelatives(close_neighboors)

    def test_isClinicians_correct_answer(self) -> None:
        term = "john"
        close_neighboors = "today, the patient is observed by dr. john and sent for further assesment"
        self.assertEqual(isClinicians(term, close_neighboors), True)

        term = "Jane"
        close_neighboors = "patient record, doctor name: Dr. Jane P.M.H.N.P., patient name: rey madi"
        self.assertEqual(isClinicians(term, close_neighboors), True)

        term = "John"
        close_neighboors = "Dr. John has an appointment and will be attending few patients today at the clinic"
        self.assertEqual(isClinicians(term, close_neighboors), True)

    def test_isClinicians_wrong_answer(self) -> None:
        term = "observed"
        close_neighboors = "today, the patient was observed and sent for further assesment"
        self.assertEqual(isClinicians(term, close_neighboors), False)

        term = "assistant"
        close_neighboors = "The assistant helped with office tasks"
        self.assertEqual(isClinicians(term, close_neighboors), False)

        term = "John"
        close_neighboors = "patient name: John , patient visited the clinic today to visit Dr. Steve"
        self.assertEqual(isClinicians(term, close_neighboors), False)
    
    def test_isClinicians_raise_exception(self) -> None:
        with self.assertRaises(TypeError):
            term = "Dr. John"
            close_neighboors = 12344321
            isClinicians(term, close_neighboors)

            term = 1234
            close_neighboors = "The assistant helped with office tasks"
            isClinicians(term, close_neighboors)

    def test_valid_entity_correct_answer(self) -> None:
        term_ = "John"
        close_neighboors = "The manager quickly asked John to submit the report by noon today."
        medium_neighboors = "During the important meeting, the manager quickly asked John to submit the report by noon today so the team could review it."
        far_neighboors = "As the deadline approached, during the important meeting, the manager quickly asked John to submit the report by noon today so the team could review it thoroughly before sending it to the clients."
        entities = ["NAME"]
        self.assertEqual(valid_entity(term_, close_neighboors, medium_neighboors, far_neighboors, entities, tausight_lexicons)[0], True)

    def test_valid_entity_wrong_answer(self) -> None:
        term_ = "tausight.com"
        close_neighboors = "The manager quickly asked John to submit the report on tausight.com by noon today."
        medium_neighboors = "During the important meeting, the manager quickly asked John to submit the report on tausight.com by noon today so the team could review it."
        far_neighboors = "As the deadline approached, during the important meeting, the manager quickly asked John to submit the report on tausight.com by noon today so the team could review it thoroughly before sending it to the clients."
        entities = ["EMAIL"]
        self.assertEqual(valid_entity(term_, close_neighboors, medium_neighboors, far_neighboors, entities, tausight_lexicons)[0], False)

    def test_valid_entity_raise_exception(self) -> None:
        with self.assertRaises(TypeError):
            term_ = 1234
            close_neighboors = "The manager quickly asked John to submit the report on tausight.com by noon today."
            medium_neighboors = "During the important meeting, the manager quickly asked John to submit the report on tausight.com by noon today so the team could review it."
            far_neighboors = "As the deadline approached, during the important meeting, the manager quickly asked John to submit the report on tausight.com by noon today so the team could review it thoroughly before sending it to the clients."
            entities = ["EMAIL"]
            valid_entity(term_, close_neighboors, medium_neighboors, far_neighboors, entities, tausight_lexicons)

            term_ = "John"
            close_neighboors = 4567
            valid_entity(term_, close_neighboors, medium_neighboors, far_neighboors, entities, tausight_lexicons)

            close_neighboors = "The manager quickly asked John to submit the report on tausight.com by noon today."
            entities = [123, 456]
            valid_entity(term_, close_neighboors, medium_neighboors, far_neighboors, entities, tausight_lexicons)


if __name__ == '__main__':
    unittest.main()
