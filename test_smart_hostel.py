import csv
import os
import tempfile
import unittest
from unittest.mock import patch
from io import StringIO

import smart_hostel as app


class HostelProjectTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.old_students = app.STUDENTS_FILE
        self.old_complaints = app.COMPLAINTS_FILE
        self.old_report = app.ANALYSIS_REPORT_FILE
        app.STUDENTS_FILE = os.path.join(self.temp_dir.name, "students.csv")
        app.COMPLAINTS_FILE = os.path.join(self.temp_dir.name, "complaints.csv")
        app.ANALYSIS_REPORT_FILE = os.path.join(self.temp_dir.name, "complaint_analysis_report.txt")
        self.manager = app.HostelManager()

    def tearDown(self):
        app.STUDENTS_FILE = self.old_students
        app.COMPLAINTS_FILE = self.old_complaints
        app.ANALYSIS_REPORT_FILE = self.old_report
        self.temp_dir.cleanup()

    def test_student_is_saved_to_csv(self):
        ok, message = self.manager.add_student("201", "Test Student", "A-101")
        self.assertTrue(ok, message)
        with open(app.STUDENTS_FILE, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["student_id"], "201")
        self.assertEqual(rows[0]["name"], "Test Student")
        self.assertEqual(rows[0]["room"], "A-101")

    def test_student_add_returns_to_main_menu_instead_of_exiting(self):
        # Main menu 1 -> Student Management 1 -> student details -> main menu 7.
        simulated_inputs = ["1", "1", "202", "Another Student", "B-202", "7"]
        with patch("builtins.input", side_effect=simulated_inputs), patch("sys.stdout", new=StringIO()) as output:
            app.main()
        self.assertIn("Student added successfully.", output.getvalue())
        self.assertIn("Returning to the main menu...", output.getvalue())
        self.assertIn("Thank you for using Smart Hostel Management!", output.getvalue())
        with open(app.STUDENTS_FILE, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(rows[0]["student_id"], "202")

    def test_duplicate_student_rejected(self):
        self.assertTrue(self.manager.add_student("1", "A", "A-1")[0])
        ok, message = self.manager.add_student("1", "B", "A-2")
        self.assertFalse(ok)
        self.assertIn("already exists", message)

    def test_search_student_by_room(self):
        self.manager.add_student("2", "B", "A-204")
        self.assertEqual(len(self.manager.search_students("room", "a-204")), 1)

    def test_priority_examples(self):
        self.assertEqual(app.HostelManager.calculate_priority("Electricity", "Fan is not working"), "Medium")
        self.assertEqual(app.HostelManager.calculate_priority("Water", "Water leakage"), "High")
        self.assertEqual(app.HostelManager.calculate_priority("Cleanliness", "Minor cleaning"), "Low")

    def test_register_complaint(self):
        self.manager.add_student("101", "Student", "A-204")
        ok, complaint = self.manager.register_complaint("101", "A-204", "Electricity", "Fan is not working")
        self.assertTrue(ok)
        self.assertEqual(complaint.complaint_id, "C001")
        self.assertEqual(complaint.priority, "Medium")
        self.assertEqual(complaint.status, "Pending")

    def test_reject_wrong_room_for_complaint(self):
        self.manager.add_student("101", "Student", "A-204")
        ok, message = self.manager.register_complaint("101", "B-201", "Water", "Leakage")
        self.assertFalse(ok)
        self.assertIn("does not match", message)

    def test_unknown_student_rejected(self):
        ok, message = self.manager.register_complaint("999", "A-1", "Water", "Leakage")
        self.assertFalse(ok)
        self.assertIn("not found", message)


if __name__ == "__main__":
    unittest.main(verbosity=2)
