import io
import unittest
from contextlib import redirect_stdout

from 상속01 import Employee, Manager, Person


class PersonHierarchyTests(unittest.TestCase):
    def capture_info(self, person):
        output = io.StringIO()
        with redirect_stdout(output):
            person.printInfo()
        return output.getvalue()

    def test_person_stores_id(self):
        self.assertEqual(Person(101, "Mina").id, 101)

    def test_person_stores_name(self):
        self.assertEqual(Person(101, "Mina").name, "Mina")

    def test_person_prints_id_and_name(self):
        self.assertEqual(
            self.capture_info(Person(101, "Mina")),
            "ID: 101, Name: Mina\n",
        )

    def test_manager_inherits_person(self):
        self.assertIsInstance(Manager(201, "Joon", "Director"), Person)

    def test_manager_stores_person_fields(self):
        manager = Manager(201, "Joon", "Director")
        self.assertEqual((manager.id, manager.name), (201, "Joon"))

    def test_manager_stores_title(self):
        self.assertEqual(Manager(201, "Joon", "Director").title, "Director")

    def test_manager_prints_all_fields(self):
        self.assertEqual(
            self.capture_info(Manager(201, "Joon", "Director")),
            "ID: 201, Name: Joon, Title: Director\n",
        )

    def test_employee_inherits_person(self):
        self.assertIsInstance(Employee(301, "Ara", "Python"), Person)

    def test_employee_stores_skill(self):
        self.assertEqual(Employee(301, "Ara", "Python").skill, "Python")

    def test_employee_prints_all_fields(self):
        self.assertEqual(
            self.capture_info(Employee(301, "Ara", "Python")),
            "ID: 301, Name: Ara, Skill: Python\n",
        )


if __name__ == "__main__":
    unittest.main()
