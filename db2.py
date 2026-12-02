# db1.py
import sqlite3

#연결객체 생성(파일에 저장)
con = sqlite3.connect(r"c:\work\sample.db")


# 커서객체 생성
cur = con.cursor()

#테이블 구조(스키마)를 생성 - Ansi SQL 99 표준안 기준
cur.execute("create table if not exists PhoneBook(name text, phone text);")

# 1건 입력
cur.execute("insert into PhoneBook (name, phone) values('Alice', '010-1234-5678');")
# 입력 파라메터 처리
cur.execute("insert into PhoneBook (name, phone) values(?, ?);", ('Bob', '010-9876-5432'))  

# 여러건 입력
datalist = [('tom', '010-1111-2222'), ('jerry', '010-3333-4444')]
cur.executemany("insert into PhoneBook (name, phone) values(?, ?);", datalist)


# 검색
cur.execute("select * from PhoneBook;")
for row in cur:
    print(row)

# 작업 완료
con.commit()
con.close()