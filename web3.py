# web2.py
from bs4 import BeautifulSoup

# 웹서버에 요청
import urllib.request

# 검색
import re

# 파일에 저장(wt : write text)
f = open("todayhumor.txt", "wt", encoding="utf-8")

#웹브라우저의 헤더
hdr = {"User-Agent": "Mozilla/5.0"} 

# 페이징처리
for i in range(1, 11):
    url = "https://www.todayhumor.co.kr/board/list.php?table=total&page=" + str(i)
    print(url)

    # 요청 객체 생성
    req = urllib.request.Request(url, headers=hdr)
    page = urllib.request.urlopen(req).read()

    # 검색이 용이한 객체
    soup = BeautifulSoup(page, "html.parser")
    items = soup.find_all("td", attrs={"class":"subject"})
    for item in items:
        title = item.find("a").text.strip()
        print(title)
        f.write(title + "\n")

# 파일 닫고 완료
f.close


# <