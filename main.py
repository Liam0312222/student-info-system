from student_services import StudentService
import logging
import os

# Setup logging
# Ensure logs directory exists to avoid FileHandler errors
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)

class StudentInformationSystem:
    def __init__(self):
        self.student_service = StudentService()
        self.logger = logging.getLogger(__name__)

    def display_menu(self):
        print("\n=== Student Information System ===")
        print("1. Add Student")
        print("2. View All Students")
        print("3. View Student by ID")
        print("4. Update Student")
        print("5. Delete Student")
        print("6. Search Students")
        print("7. Export Students (CSV/JSON)")
        print("8. Exit")

    def add_student(self):
        print("\n--- Add New Student ---")
        name = input("Name: ")
        email = input("Email: ")
        course = input("Course: ")
        year_level = input("Year Level: ")

        student_data = {
            'name': name,
            'email': email,
            'course': course,
            'year_level': year_level
        }

        try:
            student = self.student_service.add_student(student_data)
            self.logger.info(f"Added student: {student['student_id']}")
            print(f"Student added successfully! ID: {student['student_id']}")
        except Exception as e:
            self.logger.error(f"Error adding student: {e}")
            print("Error adding student.")

    def view_all_students(self):
        students = self.student_service.get_all_students()
        if not students:
            print("No students found.")
        else:
            print("\n--- All Students ---")
            for s in students:
                print(s)

    def search_students(self):
        print("\n--- Search Students ---")
        query = input("Enter search text: ")
        fields = input("Fields (comma-separated, blank for all): ")
        field_list = [f.strip() for f in fields.split(',')] if fields.strip() else None
        try:
            results = self.student_service.search_students(query, field_list)
            if not results:
                print("No matching students.")
            else:
                print(f"Found {len(results)} result(s):")
                for r in results:
                    print(r)
        except Exception as e:
            self.logger.error(f"Error during search: {e}")
            print("Error searching students.")

    def export_students(self):
        print("\n--- Export Students ---")
        path = input("Output path (e.g., exports/students.csv): ")
        fmt = 'csv'
        if path.lower().endswith('.json'):
            fmt = 'json'
        elif path.lower().endswith('.csv'):
            fmt = 'csv'
        else:
            pick = input("Format [csv/json]: ").strip().lower() or 'csv'
            fmt = 'json' if pick == 'json' else 'csv'
        try:
            out = self.student_service.export_students(path, fmt)
            print(f"Exported to {out}")
        except Exception as e:
            self.logger.error(f"Export failed: {e}")
            print("Export failed.")

    def run(self):
        while True:
            self.display_menu()
            choice = input("Enter your choice (1-8): ")

            if choice == '1':
                self.add_student()
            elif choice == '2':
                self.view_all_students()
            elif choice == '3':
                student_id = input("Enter Student ID: ")
                student = self.student_service.get_student(student_id)
                if student:
                    print(f"\nStudent Details: {student}")
                else:
                    print("Student not found.")
            elif choice == '4':
                student_id = input("Student ID to update: ")
                print("Leave fields blank to skip updating them.")
                name = input("New Name: ")
                email = input("New Email: ")
                course = input("New Course: ")
                year_level = input("New Year Level: ")
                gpa = input("New GPA: ")
                update = {}
                if name.strip(): update['name'] = name
                if email.strip(): update['email'] = email
                if course.strip(): update['course'] = course
                if year_level.strip(): update['year_level'] = year_level
                if gpa.strip(): update['gpa'] = gpa
                try:
                    updated = self.student_service.update_student(student_id, update)
                    if updated:
                        print("Student updated.")
                    else:
                        print("Student not found.")
                except Exception as e:
                    self.logger.error(f"Error updating student: {e}")
                    print("Error updating student.")
            elif choice == '5':
                student_id = input("Student ID to delete: ")
                try:
                    ok = self.student_service.delete_student(student_id)
                    print("Deleted." if ok else "Student not found.")
                except Exception as e:
                    self.logger.error(f"Error deleting student: {e}")
                    print("Error deleting student.")
            elif choice == '6':
                self.search_students()
            elif choice == '7':
                self.export_students()
            elif choice == '8':
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Please try again.")

if __name__ == "__main__":
    app = StudentInformationSystem()
    app.run()

