"""Smart Hostel Management & Complaint Analyzer
Course: Computational Thinking and Programming (2026CSAE100)s
"""

import csv
import os
from datetime import datetime
from collections import Counter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
COMPLAINTS_FILE = os.path.join(BASE_DIR, "complaints.csv")
ANALYSIS_REPORT_FILE = os.path.join(BASE_DIR, "complaint_analysis_report.txt")
CATEGORIES = ("Electricity", "Water", "Cleanliness", "Internet", "Maintenance")
STATUSES = ("Pending", "In Progress", "Resolved")


class Student:
    """A student record containing student ID, name and room number."""
    def __init__(self, student_id, name, room):
        self.student_id = student_id.strip().upper()
        self.name = name.strip()
        self.room = room.strip().upper()

    def to_row(self):
        return {"student_id": self.student_id, "name": self.name, "room": self.room}


class Complaint:
    """A complaint and its automatically assigned priority and status."""
    def __init__(self, complaint_id, student_id, room, category, description,
                 priority, status, created_at, updated_at):
        self.complaint_id = complaint_id
        self.student_id = student_id
        self.room = room
        self.category = category
        self.description = description
        self.priority = priority
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at

    def to_row(self):
        return {
            "complaint_id": self.complaint_id,
            "student_id": self.student_id,
            "room": self.room,
            "category": self.category,
            "description": self.description,
            "priority": self.priority,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


class HostelManager:
    """Manages student records, complaints, CSV storage and simple analysis."""
    def __init__(self):
        self.students = []
        self.complaints = []
        self.load_data()

    def load_data(self):
        """Load records from CSV. Missing files are treated as empty records."""
        self.students = []
        self.complaints = []
        if os.path.exists(STUDENTS_FILE):
            with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    self.students.append(Student(row["student_id"], row["name"], row["room"]))
        if os.path.exists(COMPLAINTS_FILE):
            with open(COMPLAINTS_FILE, "r", newline="", encoding="utf-8") as file:
                for row in csv.DictReader(file):
                    self.complaints.append(Complaint(
                        row["complaint_id"], row["student_id"], row["room"],
                        row["category"], row["description"], row["priority"],
                        row["status"], row["created_at"], row["updated_at"]
                    ))

    def save_students(self):
        fields = ["student_id", "name", "room"]
        with open(STUDENTS_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            for student in self.students:
                writer.writerow(student.to_row())

    def save_complaints(self):
        fields = ["complaint_id", "student_id", "room", "category", "description",
                  "priority", "status", "created_at", "updated_at"]
        with open(COMPLAINTS_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            for complaint in self.complaints:
                writer.writerow(complaint.to_row())

    def find_student(self, student_id):
        student_id = student_id.strip().upper()
        for student in self.students:
            if student.student_id == student_id:
                return student
        return None

    def search_students(self, field, value):
        """Search student records by ID, name or room."""
        fields = {"id": "student_id", "name": "name", "room": "room"}
        field = field.strip().lower()
        if field not in fields:
            return []
        attribute = fields[field]
        value = value.strip().lower()
        return [student for student in self.students
                if value in str(getattr(student, attribute)).lower()]

    def add_student(self, student_id, name, room):
        student_id = student_id.strip().upper()
        if not student_id or not name.strip() or not room.strip():
            return False, "Student ID, name and room number are required."
        if self.find_student(student_id):
            return False, "A student with this ID already exists."
        self.students.append(Student(student_id, name, room))
        self.save_students()
        return True, "Student added successfully."

    def generate_complaint_id(self):
        """Generate C001, C002, ... based on the highest saved complaint number."""
        largest = 0
        for complaint in self.complaints:
            try:
                largest = max(largest, int(complaint.complaint_id[1:]))
            except (ValueError, IndexError):
                continue
        return "C" + str(largest + 1).zfill(3)

    @staticmethod
    def calculate_priority(category, description):
        """Automatically assign priority from category and description keywords.

        High examples: water leakage, sparking, fire or exposed wiring.
        Low example: minor cleaning. A fan not working is Medium.
        These are simple demonstration rules, not a substitute for emergency
        procedures or a policy approved by hostel management.
        """
        category = category.strip().title()
        words = description.lower()
        high_words = ("leak", "leakage", "sparking", "short circuit", "fire",
                      "smoke", "exposed wire", "electric shock", "sewage", "flood")
        low_words = ("minor", "dust", "small stain", "routine cleaning", "minor cleaning")
        if any(word in words for word in high_words):
            return "High"
        if any(word in words for word in low_words):
            return "Low"
        if category == "Water":
            return "Medium"
        if category == "Cleanliness":
            return "Low"
        return "Medium"

    def register_complaint(self, student_id, room, category, description):
        student = self.find_student(student_id)
        if student is None:
            return False, "Student ID not found. Add the student first."
        room = room.strip().upper()
        if not room:
            return False, "Room number is required."
        if room != student.room:
            return False, "Room number does not match the student's saved room."
        category_lookup = {item.lower(): item for item in CATEGORIES}
        category = category_lookup.get(category.strip().lower())
        if category is None:
            return False, "Invalid category. Choose one of the listed categories."
        if not description.strip():
            return False, "Complaint description cannot be empty."
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        priority = self.calculate_priority(category, description)
        complaint = Complaint(
            self.generate_complaint_id(), student.student_id, room, category,
            description.strip(), priority, "Pending", now, now
        )
        self.complaints.append(complaint)
        self.save_complaints()
        return True, complaint

    def update_status(self, complaint_id, new_status):
        status_lookup = {item.lower(): item for item in STATUSES}
        new_status = status_lookup.get(new_status.strip().lower())
        if new_status is None:
            return False, "Invalid status. Use Pending, In Progress or Resolved."
        for complaint in self.complaints:
            if complaint.complaint_id.lower() == complaint_id.strip().lower():
                complaint.status = new_status
                complaint.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
                self.save_complaints()
                return True, complaint
        return False, "Complaint ID not found."

    def search_complaints(self, field, value):
        fields = {"id": "complaint_id", "student": "student_id", "room": "room",
                  "category": "category", "status": "status"}
        field = field.strip().lower()
        if field not in fields:
            return []
        attribute = fields[field]
        value = value.strip().lower()
        return [item for item in self.complaints
                if value in str(getattr(item, attribute)).lower()]

    def analysis(self):
        status_counts = Counter(item.status for item in self.complaints)
        category_counts = Counter(item.category for item in self.complaints)
        room_counts = Counter(item.room for item in self.complaints)
        open_high = sum(1 for item in self.complaints
                        if item.priority == "High" and item.status != "Resolved")
        max_category = max(category_counts.values()) if category_counts else 0
        max_room = max(room_counts.values()) if room_counts else 0
        most_categories = [key for key, value in category_counts.items() if value == max_category]
        most_rooms = [key for key, value in room_counts.items() if value == max_room]
        return {
            "total": len(self.complaints),
            "pending": status_counts.get("Pending", 0),
            "in_progress": status_counts.get("In Progress", 0),
            "resolved": status_counts.get("Resolved", 0),
            "high_open": open_high,
            "categories": category_counts,
            "rooms": room_counts,
            "most_common_categories": most_categories,
            "most_affected_rooms": most_rooms,
        }

    def export_analysis_report(self):
        result = self.analysis()
        lines = [
            "SMART HOSTEL MANAGEMENT - COMPLAINT ANALYSIS",
            "=" * 49,
            "Generated: " + datetime.now().strftime("%Y-%m-%d %H:%M"),
            "Note: counts are based on records currently stored in complaints.csv.",
            "",
            "Total complaints: " + str(result["total"]),
            "Pending: " + str(result["pending"]),
            "In Progress: " + str(result["in_progress"]),
            "Resolved: " + str(result["resolved"]),
            "High-priority unresolved: " + str(result["high_open"]),
            "Most common category: " + (", ".join(result["most_common_categories"]) or "None"),
            "Most affected room: " + (", ".join(result["most_affected_rooms"]) or "None"),
            "", "CATEGORY-WISE COUNT"
        ]
        for category in CATEGORIES:
            lines.append(category + ": " + str(result["categories"].get(category, 0)))
        lines += ["", "ROOM-WISE COUNT"]
        for room, count in sorted(result["rooms"].items()):
            lines.append(room + ": " + str(count))
        with open(ANALYSIS_REPORT_FILE, "w", encoding="utf-8") as file:
            file.write("\n".join(lines) + "\n")
        return ANALYSIS_REPORT_FILE


def show_complaint(complaint):
    print("\nComplaint ID :", complaint.complaint_id)
    print("Student ID   :", complaint.student_id)
    print("Room         :", complaint.room)
    print("Category     :", complaint.category)
    print("Description  :", complaint.description)
    print("Priority     :", complaint.priority)
    print("Status       :", complaint.status)
    print("Created      :", complaint.created_at)
    print("Last Updated :", complaint.updated_at)


def add_student_menu(manager):
    """Student Management submenu under main-menu option 1.

    After a student is saved successfully, return to the main menu. This keeps
    the main application running and avoids making the user choose an extra
    submenu option after entering the student details.
    """
    while True:
        print("\n--- STUDENT MANAGEMENT ---")
        print("1. Add Student")
        print("2. View Students")
        print("3. Search Student / Room")
        print("4. Return to Main Menu")
        choice = input("Enter your choice (1-4): ").strip()
        if choice == "1":
            student_id = input("Student ID: ")
            name = input("Student name: ")
            room = input("Room number: ")
            success, message = manager.add_student(student_id, name, room)
            print(message)
            if success:
                print("Student details saved in students.csv.")
                print("Returning to the main menu...")
                return
        elif choice == "2":
            if not manager.students:
                print("No student records found.")
            else:
                print("\n--- STUDENT RECORDS ---")
                for student in manager.students:
                    print("ID:", student.student_id, "| Name:", student.name, "| Room:", student.room)
        elif choice == "3":
            field = input("Search by ID, name or room: ").strip().lower()
            value = input("Search value: ")
            results = manager.search_students(field, value)
            if not results:
                print("No matching student records found.")
            else:
                for student in results:
                    print("ID:", student.student_id, "| Name:", student.name, "| Room:", student.room)
        elif choice == "4":
            return
        else:
            print("Invalid choice. Please enter a number from 1 to 4.")


def register_complaint_menu(manager):
    print("\n--- REGISTER COMPLAINT ---")
    student_id = input("Student ID: ")
    room = input("Room number: ")
    print("Categories:")
    for number, category in enumerate(CATEGORIES, start=1):
        print(str(number) + ". " + category)
    try:
        choice = int(input("Select category (1-5): "))
        if choice < 1 or choice > len(CATEGORIES):
            print("Invalid category selection.")
            return
    except ValueError:
        print("Please enter a number from 1 to 5.")
        return
    category = CATEGORIES[choice - 1]
    description = input("Complaint description: ")
    success, result = manager.register_complaint(student_id, room, category, description)
    if success:
        print("\nComplaint registered successfully!")
        show_complaint(result)
    else:
        print(result)


def view_complaints_menu(manager):
    print("\n--- ALL COMPLAINTS ---")
    if not manager.complaints:
        print("No complaints found.")
        return
    for complaint in manager.complaints:
        show_complaint(complaint)
        print("-" * 35)


def search_complaint_menu(manager):
    print("\nSearch by: id / student / room / category / status")
    field = input("Search field: ").strip().lower()
    value = input("Search value: ")
    results = manager.search_complaints(field, value)
    if not results:
        print("No matching complaints found.")
    else:
        print("Matches found:", len(results))
        for complaint in results:
            show_complaint(complaint)


def update_status_menu(manager):
    print("\nAllowed statuses: Pending, In Progress, Resolved")
    complaint_id = input("Complaint ID: ")
    status = input("New status: ")
    success, result = manager.update_status(complaint_id, status)
    if success:
        print("Complaint status updated successfully.")
        show_complaint(result)
    else:
        print(result)


def analyze_menu(manager):
    result = manager.analysis()
    print("\n--- COMPLAINT ANALYSIS ---")
    print("Total complaints:", result["total"])
    print("Pending:", result["pending"])
    print("In Progress:", result["in_progress"])
    print("Resolved:", result["resolved"])
    print("High-priority unresolved:", result["high_open"])
    print("Most common category:", ", ".join(result["most_common_categories"]) or "None")
    print("Most affected room:", ", ".join(result["most_affected_rooms"]) or "None")
    print("\nCategory-wise count:")
    for category in CATEGORIES:
        print(category + ":", result["categories"].get(category, 0))
    print("\nRoom-wise count:")
    for room, count in sorted(result["rooms"].items()):
        print(room + ":", count)
    print("\nReport saved to:", manager.export_analysis_report())


def main():
    manager = HostelManager()
    while True:
        print("\n============================================")
        print(" SMART HOSTEL MANAGEMENT & COMPLAINT ANALYZER")
        print("============================================")
        print("1. Add Student")
        print("2. Register Complaint")
        print("3. View Complaints")
        print("4. Search Complaint")
        print("5. Update Complaint Status")
        print("6. Analyze Complaints")
        print("7. Exit")
        choice = input("Enter your choice (1-7): ").strip()
        if choice == "1":
            add_student_menu(manager)
        elif choice == "2":
            register_complaint_menu(manager)
        elif choice == "3":
            view_complaints_menu(manager)
        elif choice == "4":
            search_complaint_menu(manager)
        elif choice == "5":
            update_status_menu(manager)
        elif choice == "6":
            analyze_menu(manager)
        elif choice == "7":
            print("Thank you for using Smart Hostel Management!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 7.")


if __name__ == "__main__":
    main()
