# web1.py
# 웹크롤링 선언

from bs4 import BeautifulSoup

# 웹페이지를 로딩
page = open("Chap09_test.html", "rt", encoding="utf-8").read()


# 검색이 용이한 객체
soup = BeautifulSoup(page, "html.parser")


# 전체 출력
# print(soup.prettify())

#print(soup.find("P"))

for tag in soup.find_all("p"):
    title = tag.text.strip()
    title = title.replace("\n", "")
    print(title)

# 문자열 가공 처리

# 문자열로 합치기
print(":".join(["apple", "banana", "cherry"]))

# 정규표현식:문자열의 패턴 검색
import re

result = re.search(r"\d{4}", "올해는 2026년 입니다.")
print(result.group())  # 2026

result = re.search(r"\d{5}", "우리 동네는 52111입니다.")
print(result.group())  # 52111

result = re.search(r"apple", "this is apple")
print(result.group())  # apple


