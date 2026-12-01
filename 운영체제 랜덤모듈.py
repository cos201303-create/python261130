# 운영체제_랜덤모듈.py

import os.path
import random
import glob



print(random.random())
print(random.random())
print(random.randint(1, 10))
print(random.choice(['가위', '바위', '보']))

# 로또번호 생성하기
print(random.sample(range(1, 46), 5)) 

fName = "C:\\Python313\\python.exe"
if os.path.exists(fName):
    print(f"{fName} 파일이 존재합니다.")
    print(os.path.getsize(fName))
else:
    print(f"{fName} 파일이 존재하지 않습니다.")


result = glob.glob(r"C:\Python313\*.exe")
print(result)