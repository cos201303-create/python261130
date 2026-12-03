import base64
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


load_dotenv(Path(__file__).resolve().with_name(".env"))

IMAGE_MIME_TYPES = {
    ".gif": "image/gif",
    ".jpeg": "image/jpeg",
    ".jpg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}


class AnalysisWorker(QThread):
    completed = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, image_path: Path, api_key: str):
        super().__init__()
        self.image_path = image_path
        self.api_key = api_key

    def run(self):
        try:
            mime_type = IMAGE_MIME_TYPES.get(self.image_path.suffix.lower())
            if mime_type is None:
                raise ValueError("지원하는 이미지 형식은 JPEG, PNG, GIF, WEBP입니다.")

            image_data = base64.b64encode(self.image_path.read_bytes()).decode("ascii")
            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "이 사진의 내용을 한국어로 자세히 설명해 주세요.",
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{mime_type};base64,{image_data}"
                                },
                            },
                        ],
                    }
                ],
            )
            description = response.choices[0].message.content
            if not description:
                raise RuntimeError("API에서 분석 결과를 반환하지 않았습니다.")
            self.completed.emit(description)
        except Exception as exc:
            self.failed.emit(str(exc))


class Form(QMainWindow):
    def __init__(self):
        super().__init__()
        self.image_path = None
        self.worker = None
        self.setWindowTitle("사진 내용 분석")
        self.resize(760, 700)

        self.preview = QLabel("분석할 사진을 선택하세요.")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setMinimumHeight(300)
        self.preview.setStyleSheet(
            "QLabel { border: 1px solid #cccccc; background: #f7f7f7; }"
        )

        self.file_label = QLabel("선택된 파일 없음")
        self.select_button = QPushButton("사진 선택")
        self.analyze_button = QPushButton("사진 분석")
        self.analyze_button.setEnabled(False)
        self.result = QTextEdit()
        self.result.setReadOnly(True)
        self.result.setPlaceholderText("사진 분석 결과가 여기에 표시됩니다.")

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.select_button)
        button_layout.addWidget(self.analyze_button)

        layout = QVBoxLayout()
        layout.addWidget(self.preview, 2)
        layout.addWidget(self.file_label)
        layout.addLayout(button_layout)
        layout.addWidget(self.result, 1)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        self.select_button.clicked.connect(self.select_image)
        self.analyze_button.clicked.connect(self.analyze_image)

    def select_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "사진 선택",
            "",
            "이미지 파일 (*.jpg *.jpeg *.png *.gif *.webp)",
        )
        if not file_path:
            return

        image_path = Path(file_path)
        if image_path.suffix.lower() not in IMAGE_MIME_TYPES:
            QMessageBox.warning(self, "지원하지 않는 형식", "JPEG, PNG, GIF, WEBP 파일을 선택하세요.")
            return

        pixmap = QPixmap(str(image_path))
        if pixmap.isNull():
            QMessageBox.warning(self, "이미지 오류", "선택한 파일을 이미지로 읽을 수 없습니다.")
            return

        self.image_path = image_path
        self.file_label.setText(image_path.name)
        self.preview.setPixmap(
            pixmap.scaled(
                self.preview.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        self.analyze_button.setEnabled(True)
        self.result.clear()

    def analyze_image(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            QMessageBox.critical(
                self,
                "API 키 없음",
                ".env 파일에 OPENAI_API_KEY=발급받은_API_키 형식으로 설정하세요.",
            )
            return
        if self.image_path is None:
            QMessageBox.warning(self, "사진 없음", "먼저 분석할 사진을 선택하세요.")
            return

        self.select_button.setEnabled(False)
        self.analyze_button.setEnabled(False)
        self.result.setPlainText("사진을 분석하고 있습니다...")

        self.worker = AnalysisWorker(self.image_path, api_key)
        self.worker.completed.connect(self.show_result)
        self.worker.failed.connect(self.show_error)
        self.worker.finished.connect(self.analysis_finished)
        self.worker.start()

    def show_result(self, description: str):
        self.result.setPlainText(description)

    def show_error(self, message: str):
        self.result.setPlainText(f"분석 중 오류가 발생했습니다:\n{message}")
        QMessageBox.critical(self, "분석 실패", message)

    def analysis_finished(self):
        self.select_button.setEnabled(True)
        self.analyze_button.setEnabled(self.image_path is not None)
        self.worker = None


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Form()
    window.show()
    sys.exit(app.exec())
