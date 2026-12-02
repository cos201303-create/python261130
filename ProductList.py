import sqlite3
from pathlib import Path


class ProductList:
    def __init__(self, db_path=None):
        if db_path is None:
            db_path = Path(__file__).with_name("MyProduct.db")

        self.connection = sqlite3.connect(db_path)
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS Products (
                productID INTEGER PRIMARY KEY,
                productName TEXT NOT NULL,
                productPrice INTEGER NOT NULL
            );
            """
        )
        self.connection.commit()

    def insert_product(self, product_id, product_name, product_price):
        self.connection.execute(
            """
            INSERT INTO Products (productID, productName, productPrice)
            VALUES (?, ?, ?);
            """,
            (product_id, product_name, product_price),
        )
        self.connection.commit()

    def update_product(self, product_id, product_name, product_price):
        cursor = self.connection.execute(
            """
            UPDATE Products
            SET productName = ?, productPrice = ?
            WHERE productID = ?;
            """,
            (product_name, product_price, product_id),
        )
        self.connection.commit()
        return cursor.rowcount

    def delete_product(self, product_id):
        cursor = self.connection.execute(
            "DELETE FROM Products WHERE productID = ?;",
            (product_id,),
        )
        self.connection.commit()
        return cursor.rowcount

    def select_products(self, product_id=None):
        if product_id is None:
            cursor = self.connection.execute(
                "SELECT productID, productName, productPrice FROM Products ORDER BY productID;"
            )
        else:
            cursor = self.connection.execute(
                """
                SELECT productID, productName, productPrice
                FROM Products
                WHERE productID = ?;
                """,
                (product_id,),
            )
        return cursor.fetchall()

    def insert_sample_data(self):
        sample_data = [
            (product_id, f"전자제품 {product_id:04d}", 10000 + product_id * 1000)
            for product_id in range(1, 1001)
        ]
        cursor = self.connection.executemany(
            """
            INSERT OR IGNORE INTO Products (productID, productName, productPrice)
            VALUES (?, ?, ?);
            """,
            sample_data,
        )
        self.connection.commit()
        return cursor.rowcount

    def close(self):
        self.connection.close()


if __name__ == "__main__":
    products = ProductList()
    try:
        inserted_count = products.insert_sample_data()
        print(f"샘플 데이터 {inserted_count}개를 입력했습니다.")
        for product in products.select_products()[:10]:
            print(product)
    finally:
        products.close()
