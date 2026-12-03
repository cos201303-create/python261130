# DemoForm.py
# DemoForm.ui(화면) + DemoForm.py(로직)
import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from PyQt6 import uic  

# 미리 준비한 화면을 로딩

form_class = uic.loadUiType("DemoForm2.ui")[0]

class DemoForm(QMainWindow, form_class):
    # 초기화 메서드 정의
    def __init__(self):
        super().__init__()
        self.setupUi(self)
    #슬롯메서드 추가
    def firstClick(self):
        self.label.setText("첫번째 버튼이 클릭되었습니다.")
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