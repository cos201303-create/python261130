"""사람, 관리자, 직원의 정보를 담고 화면에 보여 주는 클래스들입니다.

Person은 모든 사람에게 공통으로 필요한 번호와 이름을 보관합니다.
Manager와 Employee는 Person에서 물려받아 공통 정보에 각자의 정보를 더합니다.
"""


class Person:
    """번호와 이름을 가진 사람 한 명을 나타냅니다."""

    def __init__(self, id, name):
        """새 사람을 만들고 번호와 이름을 넣습니다.

        Args:
            id: 이 사람을 구별하는 번호입니다.
            name: 이 사람의 이름입니다.
        """
        self.id = id
        self.name = name

    def printInfo(self):
        """이 사람의 번호와 이름을 화면에 출력합니다.

        self는 지금 정보를 보여 주려는 바로 그 사람을 가리킵니다.
        """
        print(f"ID: {self.id}, Name: {self.name}")


class Manager(Person):
    """Person의 번호와 이름에 직책을 더한 관리자입니다."""

    def __init__(self, id, name, title):
        """새 관리자를 만들고 공통 정보와 직책을 넣습니다.

        Args:
            id: 관리자를 구별하는 번호입니다.
            name: 관리자의 이름입니다.
            title: 관리자의 직책입니다. 예: 팀장

        super()는 부모 Person의 준비 작업을 불러 번호와 이름을 저장합니다.
        """
        super().__init__(id, name)
        self.title = title

    def printInfo(self):
        """관리자의 번호, 이름, 직책을 화면에 출력합니다."""
        print(f"ID: {self.id}, Name: {self.name}, Title: {self.title}")


class Employee(Person):
    """Person의 번호와 이름에 기술을 더한 직원입니다."""

    def __init__(self, id, name, skill):
        """새 직원을 만들고 공통 정보와 기술을 넣습니다.

        Args:
            id: 직원을 구별하는 번호입니다.
            name: 직원의 이름입니다.
            skill: 직원이 가진 기술입니다. 예: 파이썬

        super()는 부모 Person의 준비 작업을 불러 번호와 이름을 저장합니다.
        """
        super().__init__(id, name)
        self.skill = skill

    def printInfo(self):
        """직원의 번호, 이름, 기술을 화면에 출력합니다."""
        print(f"ID: {self.id}, Name: {self.name}, Skill: {self.skill}")
