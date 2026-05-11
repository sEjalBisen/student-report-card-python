import json
import os
import itertools

class Student:
    """Handles individual student data and grading."""
    _id_counter = itertools.count(1)

    def __init__(self, name):
        self.id = next(Student._id_counter)
        self.__name = name
        self.__subjects = {}

    @property
    def name(self):
        return self.__name

    def add_subject(self, subject, marks):
        """Add or update a subject with validation."""
        if not subject.strip():
            print("Subject name cannot be empty.")
            return False
        try:
            marks = float(marks)
        except ValueError:
            print("Marks must be a number.")
            return False
        if not 0 <= marks <= 100:
            print("Marks must be between 0 and 100.")
            return False

        self.__subjects[subject] = marks
        return True

    def calculate_average(self):
        return sum(self.__subjects.values()) / len(self.__subjects) if self.__subjects else 0

    def get_grade(self):
        avg = self.calculate_average()
        if avg >= 90: return 'A'
        elif avg >= 80: return 'B'
        elif avg >= 70: return 'C'
        elif avg >= 60: return 'D'
        else: return 'Fail'

    def get_report_data(self):
        return {
            "id": self.id,
            "name": self.__name,
            "subjects": self.__subjects,
            "average": round(self.calculate_average(), 2),
            "grade": self.get_grade()
        }

    def to_dict(self):
        return {"id": self.id, "name": self.__name, "subjects": self.__subjects}

    @classmethod
    def from_dict(cls, data):
        obj = cls(data["name"])
        obj.id = data["id"]
        obj.__subjects = data["subjects"]
        return obj

class GradeManager:
    """Manages students and file operations."""
    def __init__(self, filename="grades.json"):
        self.filename = filename
        self.__students = []
        self.load_from_file()

    def add_student(self, name):
        if not name.strip():
            print("Name cannot be empty.")
            return None
        student = Student(name)
        self.__students.append(student)
        print(f"Student '{name}' added with ID {student.id}.")
        return student.id

    def update_scores(self, student_id, subject, marks):
        student = self._find_student(student_id)
        if student:
            return student.add_subject(subject, marks)
        else:
            print("Student not found")
            return False

    def view_report(self, student_id):
        student = self._find_student(student_id)
        if not student:
            print("Student not found")
            return

        data = student.get_report_data()
        print(f"\n--- Report Card for {data['name']} [ID: {data['id']}] ---")
        if not data['subjects']:
            print("No subjects added yet.")
        else:
            for sub, marks in data['subjects'].items():
                print(f"{sub:<15}: {marks}")
            print(f"{'Average':<15}: {data['average']:.2f}")
            print(f"{'Grade':<15}: {data['grade']}")

    def delete_student(self, student_id):
        student = self._find_student(student_id)
        if student:
            self.__students.remove(student)
            print("Student deleted.")
        else:
            print("Student not found")

    def save_to_file(self):
        try:
            data = [s.to_dict() for s in self.__students]
            with open(self.filename, 'w') as f:
                json.dump(data, f, indent=2)
            print("Data saved to grades.json")
        except Exception as e:
            print(f"Error saving file: {e}")

    def load_from_file(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    data = json.load(f)
                    self.__students = [Student.from_dict(d) for d in data]
                    if self.__students:
                        max_id = max(s.id for s in self.__students)
                        Student._id_counter = itertools.count(max_id + 1)
            except Exception as e:
                print(f"Error loading file: {e}")

    def _find_student(self, student_id):
        for s in self.__students:
            if s.id == student_id:
                return s
        return None

def main():
    manager = GradeManager()
    while True:
        print("\n1. Add Student\n2. Update Scores\n3. View Report")
        print("4. Delete Student\n5. Save & Exit")
        choice = input("Enter choice: ").strip()

        if choice == '1':
            name = input("Enter student name: ")
            manager.add_student(name)
        elif choice == '2':
            try:
                sid = int(input("Enter student ID: "))
                sub = input("Enter subject: ")
                marks = input("Enter marks: ")
                manager.update_scores(sid, sub, marks)
            except ValueError:
                print("Invalid ID. Please enter a number.")
        elif choice == '3':
            try:
                sid = int(input("Enter student ID: "))
                manager.view_report(sid)
            except ValueError:
                print("Invalid ID. Please enter a number.")
        elif choice == '4':
            try:
                sid = int(input("Enter student ID: "))
                manager.delete_student(sid)
            except ValueError:
                print("Invalid ID. Please enter a number.")
        elif choice == '5':
            manager.save_to_file()
            break
        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main()