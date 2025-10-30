import json
import os
import re
import csv
import logging
from datetime import datetime
from tempfile import NamedTemporaryFile
from typing import List, Optional, Dict, Any
from xml.etree.ElementTree import Element, SubElement, ElementTree

from src.models.student import Student


class StudentService:
    def __init__(self, data_file: str = 'data/students.json', storage_format: str = 'json'):
        self.data_file = data_file
        self.storage_format = storage_format.lower() if storage_format else 'json'
        self.logger = logging.getLogger(__name__)
        self._ensure_data_file()

    def _ensure_data_file(self):
        os.makedirs(os.path.dirname(self.data_file) or '.', exist_ok=True)
        if not os.path.exists(self.data_file):
            if self.storage_format == 'xml' or self.data_file.endswith('.xml'):
                root = Element('students')
                ElementTree(root).write(self.data_file, encoding='utf-8', xml_declaration=True)
            else:
                with open(self.data_file, 'w', encoding='utf-8') as f:
                    json.dump([], f)

    def _load_students_json(self) -> List[Dict[str, Any]]:
        with open(self.data_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _load_students_xml(self) -> List[Dict[str, Any]]:
        from xml.etree.ElementTree import parse
        tree = parse(self.data_file)
        root = tree.getroot()
        students: List[Dict[str, Any]] = []
        for child in root.findall('student'):
            obj: Dict[str, Any] = {}
            for item in list(child):
                obj[item.tag] = item.text
            students.append(obj)
        return students

    def _load_students(self) -> List[Dict[str, Any]]:
        try:
            if self.storage_format == 'xml' or self.data_file.endswith('.xml'):
                return self._load_students_xml()
            return self._load_students_json()
        except FileNotFoundError:
            return []
        except json.JSONDecodeError as err:
            try:
                backup_path = f"{self.data_file}.{datetime.now().strftime('%Y%m%d%H%M%S')}.corrupt.bak"
                os.replace(self.data_file, backup_path)
                self.logger.error(f"Corrupt data file detected. Backed up to {backup_path}: {err}")
            except Exception as backup_err:
                self.logger.error(f"Failed to backup corrupt data file: {backup_err}")
            return []
        except Exception as err:
            self.logger.error(f"Failed to load students: {err}")
            return []

    def _save_students_json(self, students: List[Dict[str, Any]]):
        directory = os.path.dirname(self.data_file) or '.'
        os.makedirs(directory, exist_ok=True)
        temp_file = None
        try:
            if os.path.exists(self.data_file):
                backup_path = f"{self.data_file}.bak"
                try:
                    if os.path.exists(backup_path):
                        os.remove(backup_path)
                    os.replace(self.data_file, backup_path)
                except Exception as err:
                    self.logger.warning(f"Could not create backup: {err}")
            with NamedTemporaryFile('w', delete=False, dir=directory, encoding='utf-8') as tf:
                temp_file = tf.name
                json.dump(students, tf, indent=2)
            os.replace(temp_file, self.data_file)
        finally:
            if temp_file and os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except Exception:
                    pass

    def _save_students_xml(self, students: List[Dict[str, Any]]):
        root = Element('students')
        for s in students:
            node = SubElement(root, 'student')
            for k, v in s.items():
                field = SubElement(node, k)
                field.text = '' if v is None else str(v)
        ElementTree(root).write(self.data_file, encoding='utf-8', xml_declaration=True)

    def _save_students(self, students: List[Dict[str, Any]]):
        if self.storage_format == 'xml' or self.data_file.endswith('.xml'):
            return self._save_students_xml(students)
        return self._save_students_json(students)

    def _validate_student_data(self, data: Dict[str, Any], for_update: bool = False) -> Dict[str, Any]:
        errors = []

        def is_blank(value: Optional[str]) -> bool:
            return value is None or (isinstance(value, str) and value.strip() == '')

        if not for_update or 'name' in data:
            if is_blank(data.get('name')):
                errors.append('name must be a non-empty string')

        if not for_update or 'email' in data:
            email = data.get('email')
            if is_blank(email):
                errors.append('email must be provided')
            else:
                pattern = r'^[^@\s]+@[^@\s]+\.[^@\s]+$'
                if not re.match(pattern, str(email)):
                    errors.append('email format is invalid')

        if not for_update or 'course' in data:
            if is_blank(data.get('course')):
                errors.append('course must be a non-empty string')

        if not for_update or 'year_level' in data:
            year = data.get('year_level')
            try:
                year_int = int(year)
                if year_int < 1:
                    errors.append('year_level must be >= 1')
                else:
                    data['year_level'] = year_int
            except (TypeError, ValueError):
                errors.append('year_level must be an integer')

        if 'gpa' in data and data.get('gpa') is not None:
            try:
                gpa_val = float(data['gpa'])
                if gpa_val < 0.0 or gpa_val > 4.0:
                    errors.append('gpa must be between 0.0 and 4.0')
                else:
                    data['gpa'] = gpa_val
            except (TypeError, ValueError):
                errors.append('gpa must be a number')

        if errors:
            raise ValueError('; '.join(errors))
        return data

    def add_student(self, student_data: Dict[str, Any]) -> Dict[str, Any]:
        validated = self._validate_student_data(dict(student_data), for_update=False)
        students = self._load_students()
        student = Student(**validated)
        students.append(student.to_dict())
        self._save_students(students)
        return student.to_dict()

    def get_all_students(self) -> List[Dict[str, Any]]:
        return self._load_students()

    def get_student(self, student_id: str) -> Optional[Dict[str, Any]]:
        students = self._load_students()
        for student in students:
            if student['student_id'] == student_id:
                return student
        return None

    def update_student(self, student_id: str, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        students = self._load_students()
        for student in students:
            if student['student_id'] == student_id:
                self._validate_student_data(update_data, for_update=True)
                student.update(update_data)
                student['updated_at'] = datetime.now().isoformat()
                self._save_students(students)
                return student
        return None

    def delete_student(self, student_id: str) -> bool:
        students = self._load_students()
        before = len(students)
        students = [s for s in students if s['student_id'] != student_id]
        self._save_students(students)
        return len(students) < before

    def search_students(self, query: str, fields: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        if not query:
            return []
        needle = str(query).strip().lower()
        students = self._load_students()
        if not fields:
            fields = ['student_id', 'name', 'email', 'course', 'year_level', 'gpa']
        results: List[Dict[str, Any]] = []
        for s in students:
            for field in fields:
                value = s.get(field)
                if value is None:
                    continue
                if needle in str(value).lower():
                    results.append(s)
                    break
        return results

    def export_students(self, out_path: str, fmt: str = 'csv') -> str:
        students = self._load_students()
        os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
        fmt_lower = (fmt or 'csv').lower()
        if fmt_lower == 'json':
            with open(out_path, 'w', encoding='utf-8') as f:
                json.dump(students, f, indent=2)
            return out_path
        elif fmt_lower == 'csv':
            if not students:
                headers = ['student_id','name','email','course','year_level','gpa','created_at','updated_at']
            else:
                headers = list({k for s in students for k in s.keys()})
                preferred = ['student_id','name','email','course','year_level','gpa','created_at','updated_at']
                headers = preferred + [h for h in headers if h not in preferred]
            with open(out_path, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                for s in students:
                    writer.writerow({h: s.get(h, '') for h in headers})
            return out_path
        elif fmt_lower == 'xml':
            root = Element('students')
            for s in students:
                node = SubElement(root, 'student')
                for k, v in s.items():
                    field = SubElement(node, k)
                    field.text = '' if v is None else str(v)
            ElementTree(root).write(out_path, encoding='utf-8', xml_declaration=True)
            return out_path
        else:
            raise ValueError("Unsupported export format. Use 'csv', 'json', or 'xml'.")


