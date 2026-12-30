"""Optional: add 12 made-up students so the screens have something to show.

Run:  python seed_demo_data.py
It does nothing if the database already contains students.
"""

from datetime import date, timedelta

from database import StudentDatabase
from student import Student
from utils.constants import DATABASE_PATH

# name, department, course, semester, marks (out of 500)
DEMO_STUDENTS = [
    ("Aarav Sharma", "Artificial Intelligence & ML", "B.Tech", 5, 462),
    ("Diya Patel", "Computer Science", "B.Tech", 3, 418),
    ("Kabir Khan", "Information Technology", "BCA", 2, 355),
    ("Ananya Iyer", "Artificial Intelligence & ML", "B.Tech", 5, 389),
    ("Rohan Das", "Mechanical Engineering", "B.Tech", 7, 241),
    ("Sneha Reddy", "Electronics", "B.Tech", 4, 327),
    ("Vivaan Gupta", "Computer Science", "MCA", 1, 478),
    ("Ishita Nair", "Business Administration", "BBA", 6, 298),
    ("Arjun Mehta", "Civil Engineering", "B.Tech", 8, 176),
    ("Meera Joshi", "Information Technology", "B.Sc", 3, 401),
    ("Aditya Verma", "Electrical Engineering", "M.Tech", 2, 372),
    ("Zoya Siddiqui", "Artificial Intelligence & ML", "B.Tech", 5, 444),
]


def seed(database):
    if database.get_all_students():
        return 0

    for number, (name, department, course, semester, marks) in enumerate(DEMO_STUDENTS, 1):
        database.add_student(Student(
            full_name=name,
            roll_number=f"DEMO{number:03d}",
            email=f"{name.split()[0].lower()}@example.com",
            phone=f"90000000{number:02d}",
            department=department,
            course=course,
            semester=semester,
            marks=marks,
            registration_date=(date.today() - timedelta(days=13 - number)).isoformat(),
        ))
    return len(DEMO_STUDENTS)


if __name__ == "__main__":
    added = seed(StudentDatabase(DATABASE_PATH))
    print(f"Added {added} demo students." if added else
          "The database already has students, so nothing was added.")
