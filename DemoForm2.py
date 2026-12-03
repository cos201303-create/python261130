# DemoForm.py
# DemoForm.ui(화면) + DemoForm.py(로직)
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6 import uic  

# 크롤링하는 라이브러리
from bs4 import BeautifulSoup
# 웹서버에 요청
import urllib.request

# 검색
import re

# 미리 준비한 화면을 로딩

form_class = uic.loadUiType("DemoForm2.ui")[0]

class DemoForm(QMainWindow, form_class):
    # 초기화 메서드 정의
    def __init__(self):
        super().__init__()
        self.setupUi(self)
    #슬롯메서드 추가
    def firstClick(self):
        # 파일에 저장(wt : write text)
        f = open("clien.txt", "wt", encoding="utf-8")

        #웹브라우저의 헤더
        hdr = {"User-Agent": "Mozilla/5.0"} 

        # 페이징처리
        for i in range(1, 11):
            url = "https://www.clien.net/service/board/sold?&od=T31&category=0&po=" + str(i)
            print(url)

            # 요청 객체 생성
            req = urllib.request.Request(url, headers=hdr)
            page = urllib.request.urlopen(req).read()

            # 검색이 용이한 객체
            soup = BeautifulSoup(page, "html.parser")
            items = soup.find_all("span", attrs={"data-role":"list-title-text"})
            for item in items:
                title = item.text.strip()
                if re.search("아이폰", title):
                    print(title)
                    f.write(title + "\n")

        # 파일 닫고 완료
        f.close
        self.label.setText("클리앙 중고 장터를 수집함!.")
    def secondClick(self):
        self.label.setText("두번째 버튼이 클릭되었습니다.")
    def thirdClick(self):
        self.label.setText("세번째 버튼이 클릭되었습니다.")


# 직접 모듈을 실행한
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DemoForm()
    window.show()
    sys.exit(app.exec())

