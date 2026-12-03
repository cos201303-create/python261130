import tempfile
import unittest
from pathlib import Path

from PyQt6.QtWidgets import QApplication

from Chap10_ProductList import DemoForm, ProductDatabase


class ProductFormTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.application = QApplication.instance() or QApplication([])

    def test_buttons_add_update_delete_and_search_products(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            database = ProductDatabase(
                Path(temporary_directory) / "products.db"
            )
            window = DemoForm(database)
            try:
                window.prodName.setText("자전거 헬멧")
                window.prodPrice.setText("35000")
                window.pushButton.click()
                self.assertEqual(window.tableWidget.rowCount(), 1)
                self.assertEqual(window.tableWidget.item(0, 0).text(), "1")

                window.prodName.setText("헬멧")
                window.pushButton_4.click()
                self.assertEqual(window.tableWidget.rowCount(), 1)

                window.prodID.setText("1")
                window.prodName.setText("산악 자전거 헬멧")
                window.prodPrice.setText("42000")
                window.pushButton_2.click()
                self.assertEqual(
                    database.find_products(),
                    [(1, "산악 자전거 헬멧", 42000)],
                )

                window.prodID.setText("1")
                window.pushButton_3.click()
                self.assertEqual(database.find_products(), [])
            finally:
                window.close()


class ProductDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database = ProductDatabase(
            Path(self.temporary_directory.name) / "products.db"
        )

    def tearDown(self):
        self.database.close()
        self.temporary_directory.cleanup()

    def test_create_and_search_products_with_automatic_ids(self):
        first_id = self.database.add_product("헬멧", 35000)
        second_id = self.database.add_product("자전거 장갑", 12000)

        self.assertEqual((first_id, second_id), (1, 2))
        self.assertEqual(
            self.database.find_products(name="장갑"),
            [(2, "자전거 장갑", 12000)],
        )
        self.assertEqual(
            self.database.find_products(product_id=1),
            [(1, "헬멧", 35000)],
        )

        columns = [
            row[1]
            for row in self.database.connection.execute(
                "PRAGMA table_info(MyProduct);"
            )
        ]
        self.assertEqual(columns, ["id", "name", "price"])

    def test_update_delete_and_id_is_not_reused(self):
        product_id = self.database.add_product("물통", 8000)

        self.assertEqual(self.database.update_product(product_id, "물통 케이지", 10000), 1)
        self.assertEqual(self.database.delete_product(product_id), 1)
        next_id = self.database.add_product("전조등", 15000)

        self.assertEqual(next_id, product_id + 1)
        self.assertEqual(
            self.database.find_products(),
            [(next_id, "전조등", 15000)],
        )


if __name__ == "__main__":
    unittest.main()
