import sqlite3
import sys
from pathlib import Path

from PyQt6 import uic
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QMainWindow, QMessageBox, QTableWidgetItem


class ProductDatabase:
    def __init__(self, db_path=None):
        if db_path is None:
            db_path = Path(__file__).with_name("ProductList.db")

        self.connection = sqlite3.connect(db_path)
        try:
            self.connection.execute(
                """
                CREATE TABLE IF NOT EXISTS MyProduct (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price INTEGER NOT NULL
                );
                """
            )
            self.connection.commit()
        except sqlite3.Error:
            self.connection.close()
            raise

    def add_product(self, name, price):
        with self.connection:
            cursor = self.connection.execute(
                "INSERT INTO MyProduct (name, price) VALUES (?, ?);",
                (name, price),
            )
        return cursor.lastrowid

    def update_product(self, product_id, name, price):
        with self.connection:
            cursor = self.connection.execute(
                "UPDATE MyProduct SET name = ?, price = ? WHERE id = ?;",
                (name, price, product_id),
            )
        return cursor.rowcount

    def delete_product(self, product_id):
        with self.connection:
            cursor = self.connection.execute(
                "DELETE FROM MyProduct WHERE id = ?;",
                (product_id,),
            )
        return cursor.rowcount

    def find_products(self, product_id=None, name=""):
        if product_id is not None:
            cursor = self.connection.execute(
                "SELECT id, name, price FROM MyProduct WHERE id = ? ORDER BY id;",
                (product_id,),
            )
        elif name:
            cursor = self.connection.execute(
                """
                SELECT id, name, price FROM MyProduct
                WHERE name LIKE ? ORDER BY id;
                """,
                (f"%{name}%",),
            )
        else:
            cursor = self.connection.execute(
                "SELECT id, name, price FROM MyProduct ORDER BY id;"
            )
        return cursor.fetchall()

    def close(self):
        self.connection.close()


form_class = uic.loadUiType(str(Path(__file__).with_name("Chap10_ProductList.ui")))[0]


class DemoForm(QMainWindow, form_class):
    def __init__(self, database=None):
        super().__init__()
        self.setupUi(self)
        self.database = database or ProductDatabase()

        self.setWindowTitle("자전거 용품 관리")
        self.tableWidget.setColumnCount(3)
        self.tableWidget.setHorizontalHeaderLabels(["ID", "용품명", "가격"])
        self.tableWidget.setColumnWidth(0, 60)
        self.tableWidget.setColumnWidth(1, 200)
        self.tableWidget.setColumnWidth(2, 100)
        self.tableWidget.setRowCount(0)
        self.tableWidget.setTabKeyNavigation(False)
        self.tableWidget.doubleClicked.connect(self.doubleClick)
        self.getProduct()

    @staticmethod
    def _parse_price(text):
        try:
            price = int(text.strip())
        except ValueError as error:
            raise ValueError("가격은 정수로 입력해 주세요.") from error
        if price < 0:
            raise ValueError("가격은 0 이상이어야 합니다.")
        return price

    def _show_error(self, message):
        QMessageBox.warning(self, "확인", message)

    def _clear_inputs(self):
        self.prodID.clear()
        self.prodName.clear()
        self.prodPrice.clear()

    def _refresh_table(self, rows):
        self.tableWidget.setRowCount(len(rows))
        for row_index, (product_id, name, price) in enumerate(rows):
            id_item = QTableWidgetItem(str(product_id))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            name_item = QTableWidgetItem(name)
            price_item = QTableWidgetItem(f"{price:,}")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.tableWidget.setItem(row_index, 0, id_item)
            self.tableWidget.setItem(row_index, 1, name_item)
            self.tableWidget.setItem(row_index, 2, price_item)

    def addProduct(self):
        name = self.prodName.text().strip()
        if not name:
            self._show_error("용품명을 입력해 주세요.")
            return
        try:
            price = self._parse_price(self.prodPrice.text())
            self.database.add_product(name, price)
            self._clear_inputs()
            self.getProduct()
        except (ValueError, sqlite3.Error) as error:
            self._show_error(str(error))

    def updateProduct(self):
        try:
            product_id = int(self.prodID.text().strip())
            name = self.prodName.text().strip()
            if not name:
                raise ValueError("용품명을 입력해 주세요.")
            price = self._parse_price(self.prodPrice.text())
            if not self.database.update_product(product_id, name, price):
                self._show_error("해당 ID의 용품을 찾을 수 없습니다.")
                return
            self._clear_inputs()
            self.getProduct()
        except ValueError as error:
            self._show_error("ID와 가격을 확인해 주세요. " + str(error))
        except sqlite3.Error as error:
            self._show_error(str(error))

    def removeProduct(self):
        try:
            product_id = int(self.prodID.text().strip())
        except ValueError:
            self._show_error("삭제할 용품의 ID를 입력해 주세요.")
            return
        try:
            if not self.database.delete_product(product_id):
                self._show_error("해당 ID의 용품을 찾을 수 없습니다.")
                return
            self._clear_inputs()
            self.getProduct()
        except sqlite3.Error as error:
            self._show_error(str(error))

    def getProduct(self):
        id_text = self.prodID.text().strip()
        name = self.prodName.text().strip()
        try:
            product_id = int(id_text) if id_text else None
        except ValueError:
            self._show_error("ID는 정수로 입력해 주세요.")
            return
        try:
            self._refresh_table(self.database.find_products(product_id, name))
        except sqlite3.Error as error:
            self._show_error(str(error))

    def doubleClick(self):
        current_row = self.tableWidget.currentRow()
        id_item = self.tableWidget.item(current_row, 0)
        name_item = self.tableWidget.item(current_row, 1)
        price_item = self.tableWidget.item(current_row, 2)
        if id_item is None or name_item is None or price_item is None:
            return
        self.prodID.setText(id_item.text())
        self.prodName.setText(name_item.text())
        self.prodPrice.setText(price_item.text().replace(",", ""))

    def closeEvent(self, event):
        self.database.close()
        super().closeEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    demo_form = DemoForm()
    demo_form.show()
    sys.exit(app.exec())
