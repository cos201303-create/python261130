import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd


ROW_COUNT = 60_000
START_DATE = date(2024, 1, 1)
END_DATE = date(2026, 12, 31)

PRODUCTS = [
    ("컴퓨터", "노트북", 1_250_000),
    ("컴퓨터", "데스크톱", 1_500_000),
    ("컴퓨터", "태블릿", 650_000),
    ("모바일", "스마트폰", 1_100_000),
    ("모바일", "스마트워치", 350_000),
    ("모바일", "무선이어폰", 220_000),
    ("영상·음향", "텔레비전", 1_800_000),
    ("영상·음향", "블루투스 스피커", 150_000),
    ("영상·음향", "헤드폰", 280_000),
    ("생활가전", "세탁기", 950_000),
    ("생활가전", "냉장고", 1_600_000),
    ("생활가전", "청소기", 420_000),
    ("주방가전", "전자레인지", 180_000),
    ("주방가전", "커피머신", 320_000),
    ("주방가전", "에어프라이어", 130_000),
]


def create_sales_data() -> pd.DataFrame:
    rng = random.Random(42)
    date_count = (END_DATE - START_DATE).days + 1
    records = []

    for _ in range(ROW_COUNT):
        category, product_name, price = rng.choice(PRODUCTS)
        sale_date = START_DATE + timedelta(days=rng.randrange(date_count))
        records.append(
            {
                "판매날짜": sale_date.isoformat(),
                "카테고리": category,
                "제품명": product_name,
                "가격": price,
                "수량": rng.randint(1, 10),
            }
        )

    return pd.DataFrame(records)


def summarize_annual_sales(sales_data: pd.DataFrame) -> pd.DataFrame:
    data = sales_data.copy()
    data["판매날짜"] = pd.to_datetime(data["판매날짜"])
    data["연도"] = data["판매날짜"].dt.year
    data["매출액"] = data["가격"] * data["수량"]

    return (
        data.groupby("연도", as_index=False)
        .agg(
            판매건수=("제품명", "size"),
            총판매수량=("수량", "sum"),
            총매출액=("매출액", "sum"),
            평균판매단가=("가격", "mean"),
        )
    )


def main() -> None:
    output_dir = Path(__file__).parent
    output_path = output_dir / "PandasSample.csv"
    summary_path = output_dir / "PandasAnnualSummary.csv"

    sales_data = create_sales_data()
    sales_data.to_csv(output_path, index=False, encoding="utf-8-sig")
    print(f"{len(sales_data):,}건의 판매 데이터를 저장했습니다: {output_path}")

    annual_summary = summarize_annual_sales(sales_data)
    annual_summary.to_csv(summary_path, index=False, encoding="utf-8-sig")
    print(annual_summary.to_string(index=False))
    print(f"연간 집계 데이터를 저장했습니다: {summary_path}")


if __name__ == "__main__":
    main()
