"""
Automated unit and integration test suite for Multi-Source Candidate Data Transformer.
"""

import os
import sys
import unittest

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.normalizers.phone import normalize_phone
from src.normalizers.date import normalize_date
from src.normalizers.country import normalize_country
from src.normalizers.skills import normalize_skill
from src.parsers.csv_parser import RecruiterCSVParser
from src.parsers.ats_json_parser import ATSJSONParser
from src.parsers.github_parser import GitHubParser
from src.merger import CandidateMerger
from src.projection import ProjectionEngine

class TestNormalizers(unittest.TestCase):
    def test_phone_normalization(self):
        self.assertEqual(normalize_phone("(415) 555-2671"), "+14155552671")
        self.assertEqual(normalize_phone("+44 20 7946 0958"), "+442079460958")
        self.assertIsNone(normalize_phone("invalid_phone"))

    def test_date_normalization(self):
        self.assertEqual(normalize_date("Jan 2020"), "2020-01")
        self.assertEqual(normalize_date("2021/05/15"), "2021-05")
        self.assertEqual(normalize_date("Present"), "Present")

    def test_country_normalization(self):
        self.assertEqual(normalize_country("United States"), "US")
        self.assertEqual(normalize_country("USA"), "US")
        self.assertEqual(normalize_country("India"), "IN")

    def test_skill_normalization(self):
        self.assertEqual(normalize_skill("ReactJS"), "React")
        self.assertEqual(normalize_skill("py"), "Python")
        self.assertEqual(normalize_skill("TS"), "TypeScript")

class TestParsersAndMerger(unittest.TestCase):
    def test_csv_parser(self):
        content = "name,email\nJane Doe,jane@example.com"
        parser = RecruiterCSVParser()
        records = parser.parse(content, "test_csv")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].extracted_fields["full_name"], "Jane Doe")

    def test_ats_parser(self):
        content = '{"usr_first_name": "John", "usr_last_name": "Smith", "contact_email": "john@test.com"}'
        parser = ATSJSONParser()
        records = parser.parse(content, "test_ats")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].extracted_fields["full_name"], "John Smith")

    def test_merger_edge_case(self):
        parser = ATSJSONParser()
        records = parser.parse('{"usr_first_name": "Greeshma", "usr_last_name": "Sathvika", "contact_email": "mgs.2005@gmail.com"}', "ats")
        merger = CandidateMerger()
        candidate = merger.merge(records)
        self.assertEqual(candidate.full_name, "Greeshma Sathvika")
        self.assertIn("mgs.2005@gmail.com", candidate.emails)
        self.assertGreater(candidate.overall_confidence, 0.0)

class TestProjectionEngine(unittest.TestCase):
    def test_projection(self):
        parser = ATSJSONParser()
        records = parser.parse('{"usr_first_name": "Greeshma", "usr_last_name": "Sathvika", "contact_email": "mgs.2005@gmail.com", "technical_skills": ["ReactJS"]}', "ats")
        merger = CandidateMerger()
        candidate = merger.merge(records)
        
        config = {
            "fields": [
                { "path": "full_name", "type": "string", "required": True },
                { "path": "primary_email", "from": "emails[0]", "type": "string" }
            ]
        }
        engine = ProjectionEngine()
        projected = engine.project(candidate, config)
        self.assertEqual(projected["full_name"], "Greeshma Sathvika")
        self.assertEqual(projected["primary_email"], "mgs.2005@gmail.com")

if __name__ == "__main__":
    unittest.main()
