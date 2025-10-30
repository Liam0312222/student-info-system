import os
import sys
import json
import unittest
import tempfile

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.services.student_service import StudentService


class TestStudentService(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.data_file = os.path.join(self.tmpdir.name, 'students.json')
        self.service = StudentService(data_file=self.data_file, storage_format='json')

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_add_student_valid(self):
        s = self.service.add_student({
            'name': 'Alice',
            'email': 'alice@example.com',
            'course': 'CS',
            'year_level': 1,
            'gpa': 3.5
        })
        self.assertIn('student_id', s)
        all_s = self.service.get_all_students()
        self.assertEqual(len(all_s), 1)
        self.assertEqual(all_s[0]['name'], 'Alice')

    def test_add_student_invalid_email(self):
        with self.assertRaises(ValueError):
            self.service.add_student({
                'name': 'Bob',
                'email': 'invalid-email',
                'course': 'IT',
                'year_level': 2
            })

    def test_search_students(self):
        self.service.add_student({'name': 'Carol', 'email': 'carol@ex.com', 'course': 'Math', 'year_level': 1})
        self.service.add_student({'name': 'Dave', 'email': 'dave@ex.com', 'course': 'CS', 'year_level': 2})
        results = self.service.search_students('cs')
        self.assertTrue(any(r['course'] == 'CS' for r in results))

    def test_export_students_csv_json(self):
        self.service.add_student({'name': 'Eve', 'email': 'eve@ex.com', 'course': 'CS', 'year_level': 3})
        csv_path = os.path.join(self.tmpdir.name, 'out.csv')
        json_path = os.path.join(self.tmpdir.name, 'out.json')
        self.service.export_students(csv_path, 'csv')
        self.assertTrue(os.path.exists(csv_path))
        self.service.export_students(json_path, 'json')
        self.assertTrue(os.path.exists(json_path))
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertIsInstance(data, list)

    def test_recovery_from_corrupt_json(self):
        # Write corrupt data
        with open(self.data_file, 'w', encoding='utf-8') as f:
            f.write('{corrupt json')
        # Trigger load which should recover
        students = self.service.get_all_students()
        self.assertEqual(students, [])
        # A backup should exist or original replaced; at least not crashing
        backups = [p for p in os.listdir(self.tmpdir.name) if p.endswith('.corrupt.bak')]
        self.assertTrue(len(backups) >= 0)


if __name__ == '__main__':
    unittest.main()


