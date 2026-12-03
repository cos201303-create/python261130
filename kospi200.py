import csv
import sys
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from PyQt6.QtCore import QThread, Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


MARKET_URL = "https://stock.naver.com/market/stock/kr"
STOCK_LIST_API_URL = "https://m.stock.naver.com/api/stocks/marketValue/KOSPI"
PAGE_SIZE = 100
STOCK_COUNT = 200
APP_DIRECTORY = (
    Path(sys.executable).resolve().parent
    if getattr(sys, "frozen", False)
    else Path(__file__).resolve().parent
)
OUTPUT_PATH = APP_DIRECTORY / "kospi200.csv"
CSV_COLUMNS = [
    "rank",
    "name",
    "code",
    "price",
    "price_change",
    "change_percent",
    "trading_volume",
    "market_cap",
    "updated_at",
]
TABLE_HEADERS = [
    "순위",
    "종목명",
    "종목코드",
    "현재가",
    "전일 대비",
    "등락률(%)",
    "거래량",
    "시가총액(억원)",
    "기준 시각",
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Referer": MARKET_URL,
}


def get_stock_list_url(session):
    """BeautifulSoup으로 국내 주식 페이지의 실시간 종목목록 링크를 찾습니다."""
    response = session.get(MARKET_URL, timeout=20)
    response.raise_for_status()
    response.encoding = "utf-8"

    soup = BeautifulSoup(response.text, "html.parser")
    link = soup.select_one('a[href="/market/stock/kr/stocklist"]')
    if link is None:
        raise RuntimeError("네이버 증권 페이지에서 종목목록 링크를 찾지 못했습니다.")

    return urljoin(MARKET_URL, link["href"])


def get_kospi200(progress_callback=None):
    """KOSPI 시가총액 상위 200개 종목의 현재 정보를 반환합니다."""
    with requests.Session() as session:
        session.headers.update(HEADERS)
        stock_list_url = get_stock_list_url(session)
        if progress_callback is not None:
            progress_callback(0, "시세 데이터를 수집하고 있습니다...")
        headers = {"Referer": stock_list_url}

        stocks = []
        page = 1
        while len(stocks) < STOCK_COUNT:
            response = session.get(
                STOCK_LIST_API_URL,
                params={"page": page, "pageSize": PAGE_SIZE},
                headers=headers,
                timeout=20,
            )
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict):
                raise RuntimeError("네이버 증권 응답 형식이 올바르지 않습니다.")
            page_stocks = payload.get("stocks")
            if not isinstance(page_stocks, list) or not page_stocks:
                raise RuntimeError(
                    f"네이버 증권에서 {page}페이지 종목 정보를 가져오지 못했습니다."
                )

            for stock in page_stocks:
                if len(stocks) == STOCK_COUNT:
                    break
                if not isinstance(stock, dict):
                    raise RuntimeError("네이버 증권 종목 정보 형식이 올바르지 않습니다.")
                if not stock.get("itemCode") or not stock.get("stockName"):
                    raise RuntimeError("종목 정보에 종목명 또는 종목코드가 없습니다.")

                stocks.append(
                    {
                        "rank": len(stocks) + 1,
                        "name": stock["stockName"],
                        "code": stock["itemCode"],
                        "price": stock.get("closePrice", ""),
                        "price_change": stock.get(
                            "compareToPreviousClosePrice", ""
                        ),
                        "change_percent": stock.get("fluctuationsRatio", ""),
                        "trading_volume": stock.get("accumulatedTradingVolume", ""),
                        "market_cap": stock.get("marketValue", ""),
                        "updated_at": stock.get("localTradedAt", ""),
                    }
                )
            if progress_callback is not None:
                progress_callback(
                    len(stocks),
                    f"종목 정보 수집 중... ({len(stocks)} / {STOCK_COUNT})",
                )
            page += 1

    return stocks


def save_to_csv(stocks, output_path=OUTPUT_PATH):
    with open(output_path, "w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(stocks)


def _excel_value(column, value):
    if value in ("", None):
        return None
    try:
        if column in {"rank", "price", "price_change", "trading_volume", "market_cap"}:
            return int(str(value).replace(",", ""))
        if column == "change_percent":
            return float(value)
    except ValueError:
        return value
    return value


def save_to_excel(stocks, output_path):
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "KOSPI 상위 200"
    worksheet.append(TABLE_HEADERS)

    for stock in stocks:
        worksheet.append(
            [_excel_value(column, stock.get(column, "")) for column in CSV_COLUMNS]
        )

    for cell in worksheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(fill_type="solid", fgColor="2457C5")
        cell.alignment = Alignment(horizontal="center", vertical="center")

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.row_dimensions[1].height = 24
    for column, width in {
        "A": 8,
        "B": 22,
        "C": 14,
        "D": 14,
        "E": 14,
        "F": 12,
        "G": 16,
        "H": 20,
        "I": 28,
    }.items():
        worksheet.column_dimensions[column].width = width

    for row in worksheet.iter_rows(min_row=2):
        for column_index in (1, 4, 5, 7, 8):
            row[column_index - 1].number_format = "#,##0"
        row[5].number_format = '0.00"%"'

    workbook.save(output_path)


class CrawlWorker(QThread):
    completed = pyqtSignal(object)
    failed = pyqtSignal(str)
    progress = pyqtSignal(int, str)

    def run(self):
        try:
            self.progress.emit(-1, "네이버 증권에 연결하고 있습니다...")
            stocks = get_kospi200(progress_callback=self.progress.emit)
            self.completed.emit(stocks)
        except (requests.RequestException, RuntimeError, ValueError) as error:
            self.failed.emit(str(error))


class Kospi200Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.stocks = []
        self.setWindowTitle("KOSPI 시가총액 상위 200 종목")
        self.resize(1450, 850)
        self.setMinimumSize(980, 620)
        self.setStyleSheet(
            """
            QMainWindow, QWidget {
                background-color: #F3F6FB;
                color: #17243A;
                font-family: "Malgun Gothic";
                font-size: 10pt;
            }
            QFrame#headerCard {
                background-color: #FFFFFF;
                border: 1px solid #E1E8F2;
                border-radius: 14px;
            }
            QLabel#titleLabel {
                color: #14213D;
                font-size: 22pt;
                font-weight: 700;
            }
            QLabel#subtitleLabel, QLabel#statusLabel {
                color: #68778D;
            }
            QPushButton {
                min-height: 38px;
                padding: 0 18px;
                border: 0;
                border-radius: 8px;
                font-weight: 600;
            }
            QPushButton#crawlButton {
                color: #FFFFFF;
                background-color: #2457C5;
            }
            QPushButton#crawlButton:hover {
                background-color: #1948AC;
            }
            QPushButton#excelButton {
                color: #FFFFFF;
                background-color: #16835D;
            }
            QPushButton#excelButton:hover {
                background-color: #0F6E4D;
            }
            QPushButton:disabled {
                color: #A0A9B7;
                background-color: #DCE2EA;
            }
            QProgressBar {
                min-height: 18px;
                border: 1px solid #D9E1ED;
                border-radius: 8px;
                background-color: #E8EDF5;
                color: #17243A;
                text-align: center;
            }
            QProgressBar::chunk {
                border-radius: 7px;
                background-color: #3974E8;
            }
            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #F7F9FC;
                border: 1px solid #E1E8F2;
                border-radius: 10px;
                gridline-color: #E9EEF5;
                selection-background-color: #DCE8FF;
                selection-color: #14213D;
            }
            QHeaderView::section {
                padding: 9px 6px;
                border: 0;
                border-bottom: 1px solid #DDE5F0;
                background-color: #EDF2F9;
                color: #42536C;
                font-weight: 700;
            }
            """
        )

        central_widget = QWidget(self)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(24, 22, 24, 24)
        layout.setSpacing(14)

        header_card = QFrame()
        header_card.setObjectName("headerCard")
        header_layout = QVBoxLayout(header_card)
        header_layout.setContentsMargins(20, 16, 20, 16)
        title_label = QLabel("KOSPI MARKET WATCH")
        title_label.setObjectName("titleLabel")
        subtitle_label = QLabel(
            "시가총액 상위 200개 종목의 실시간 정보를 확인하고 저장합니다."
        )
        subtitle_label.setObjectName("subtitleLabel")
        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle_label)
        layout.addWidget(header_card)

        controls = QHBoxLayout()
        self.crawl_button = QPushButton("크롤링 시작")
        self.crawl_button.setObjectName("crawlButton")
        self.crawl_button.clicked.connect(self.start_crawling)
        controls.addWidget(self.crawl_button)

        self.excel_button = QPushButton("엑셀로 저장")
        self.excel_button.setObjectName("excelButton")
        self.excel_button.setEnabled(False)
        self.excel_button.clicked.connect(self.export_excel)
        controls.addWidget(self.excel_button)

        self.status_label = QLabel("크롤링 시작을 눌러 최신 정보를 가져오세요.")
        self.status_label.setObjectName("statusLabel")
        controls.addWidget(self.status_label, 1)
        layout.addLayout(controls)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, STOCK_COUNT)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("%p%")
        layout.addWidget(self.progress_bar)

        self.table = QTableWidget(0, len(CSV_COLUMNS))
        self.table.setHorizontalHeaderLabels(TABLE_HEADERS)
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        layout.addWidget(self.table)
        self.setCentralWidget(central_widget)

    def start_crawling(self):
        if self.worker is not None and self.worker.isRunning():
            return

        self.crawl_button.setEnabled(False)
        self.status_label.setText("네이버 증권에서 종목 정보를 가져오는 중...")

        self.worker = CrawlWorker(self)
        self.worker.completed.connect(self.show_results)
        self.worker.failed.connect(self.show_error)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.crawling_finished)
        self.worker.start()

    def show_results(self, stocks):
        self.stocks = stocks
        self.table.setRowCount(len(stocks))
        for row_index, stock in enumerate(stocks):
            for column_index, column in enumerate(CSV_COLUMNS):
                item = QTableWidgetItem(str(stock.get(column, "")))
                if column_index in {0, 3, 4, 5, 6, 7}:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignRight
                        | Qt.AlignmentFlag.AlignVCenter
                    )
                self.table.setItem(row_index, column_index, item)

        self.excel_button.setEnabled(bool(stocks))
        self.progress_bar.setRange(0, STOCK_COUNT)
        self.progress_bar.setValue(len(stocks))
        try:
            save_to_csv(stocks)
        except (OSError, csv.Error) as error:
            self.status_label.setText(
                f"{len(stocks)}개 종목을 가져왔지만 CSV 저장에 실패했습니다."
            )
            QMessageBox.critical(self, "CSV 저장 오류", str(error))
            return

        self.status_label.setText(
            f"{len(stocks)}개 종목을 가져와 {OUTPUT_PATH}에 저장했습니다."
        )

    def update_progress(self, value, message):
        if value < 0:
            self.progress_bar.setRange(0, 0)
        else:
            self.progress_bar.setRange(0, STOCK_COUNT)
            self.progress_bar.setValue(value)
        self.status_label.setText(message)

    def export_excel(self):
        if not self.stocks:
            return

        default_path = OUTPUT_PATH.with_suffix(".xlsx")
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "엑셀 파일 저장",
            str(default_path),
            "Excel 통합 문서 (*.xlsx)",
        )
        if not file_path:
            return

        output_path = Path(file_path)
        if output_path.suffix.lower() != ".xlsx":
            output_path = output_path.with_suffix(".xlsx")
        try:
            save_to_excel(self.stocks, output_path)
        except (OSError, ValueError) as error:
            QMessageBox.critical(self, "엑셀 저장 오류", str(error))
            return

        self.status_label.setText(f"엑셀 파일을 저장했습니다: {output_path}")
        QMessageBox.information(
            self, "저장 완료", f"엑셀 파일을 저장했습니다.\n{output_path}"
        )

    def show_error(self, message):
        self.status_label.setText("종목 정보를 가져오지 못했습니다.")
        QMessageBox.critical(self, "크롤링 오류", message)

    def crawling_finished(self):
        self.crawl_button.setEnabled(True)
        if self.progress_bar.maximum() == 0:
            self.progress_bar.setRange(0, STOCK_COUNT)
        if self.worker is not None:
            self.worker.deleteLater()
            self.worker = None

    def closeEvent(self, event):
        if self.worker is not None and self.worker.isRunning():
            QMessageBox.information(
                self,
                "크롤링 진행 중",
                "크롤링이 끝난 후 창을 닫을 수 있습니다.",
            )
            event.ignore()
            return
        event.accept()


def main():
    app = QApplication(sys.argv)
    window = Kospi200Window()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
