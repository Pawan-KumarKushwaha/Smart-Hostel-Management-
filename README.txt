SMART HOSTEL MANAGEMENT & COMPLAINT ANALYZER
Course: Computational Thinking and Programming (2026CSAE100)

CONTENTS
- smart_hostel.py: beginner-friendly menu-driven Python program
- run_project.bat: Windows launcher that keeps the console open after the program ends
- students.csv: illustrative student records for the demonstration
- complaints.csv: illustrative complaint records for the demonstration
- test_smart_hostel.py: automated unit tests
- Project_Report.docx: full report including sections 1-12 and EL Activities 3-7
- Project_Presentation.pptx: presentation for project demonstration / viva
- sample_output_screenshot.png: illustrative prototype output
- sample_category_chart.png: category count chart from the sample records
- project_workflow.png: overall program workflow
- priority_decision_tree.png: automatic priority decision tree
- object_model.png: class / object model
- complaint_analysis_report.txt: generated example summary

HOW TO RUN
1. Install Python 3. No third-party Python package is needed to run the application.
2. Open a terminal in this folder.
3. Run: python smart_hostel.py (or double-click run_project.bat on Windows).
4. Select one of the seven main-menu options.
5. To add a student: choose 1 on the main menu, choose 1 again in Student Management, enter the ID, name and room. After a successful save, the program automatically returns to the main menu.
6. The program always reads/writes students.csv and complaints.csv in the same folder as smart_hostel.py, even when launched from another working directory.

RUN AUTOMATED TESTS
python -m unittest -v test_smart_hostel.py

SEVEN MENU OPTIONS
1. Add Student
2. Register Complaint
3. View Complaints
4. Search Complaint
5. Update Complaint Status
6. Analyze Complaints
7. Exit

IMPORTANT DESIGN NOTES
- No database is used. Data is stored in CSV files.
- While registering a complaint, the user enters student ID, room number, category and description.
- The student does NOT choose a severity or priority. Priority is automatically calculated from category and description.
- Demonstration examples: Electricity + "Fan is not working" -> Medium; Water + "Water leakage" -> High; Cleanliness + "Minor cleaning" -> Low.
- Complaint IDs use C001, C002, C003, ... format.
- Initial complaint status is Pending. Valid statuses: Pending, In Progress, Resolved.
- Priority keyword rules are simplified academic examples, not emergency guidance or an approved hostel service policy.
- Demo CSV records and charts are fictional / illustrative, not actual university hostel data.

TEAM AND RESPONSIBILITIES
Nayan Bhushan Reddy Sagili (S26CSEU2908): Student & Room Management
Pawan Kumar Kushwaha (S26CSEU2834): Complaint Registration & Automatic Priority
Ashwani Kumar (S26CSEU2919): Complaint Status & Tracking
Abhimanyu (S26CSEU2868): Complaint Search & Record Management
Mohak Sachdeva (S26CSEU2914): Complaint Analysis & Reporting

If the demonstration records are not needed, back up and clear the CSV rows while keeping their header lines.
