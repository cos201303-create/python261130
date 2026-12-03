from bs4 import BeautifulSoup 
html = '''
<html>
    <head>
    </head>
    <body>
        <h1>스마트스토어</h1>
            <div class = 'sale'>
                <p id='notebook1' class='devices'>
                    <span class = 'name'> 맥북에어m1 </span>
                    <span class = 'price'> 980000원 </span>
                    <span class = 'inventory'> 5개 </span>
                    <span class = 'store'> 스마트컴퓨터 </span>
                    <a href = 'http://www.naver.com' > 홈페이지 </a>
                </p>
            </div>
            <div class = 'after'>
                <p id='notebook2' class='devices'>
                    <span class ='name'> 맥북프로 </span>
                </p>
            </div>
    </body>
</html>
'''

soup = BeautifulSoup(html, 'html.parser') 

#id와 class로 찾기
# #뒤에 id를 입력해서 찾거나 .뒤에 class를 넣는 방법이 있다. 
ids_notebook1 = soup.select('#notebook1')
print(ids_notebook1)
class_price = soup.select('.price')
print(class_price)
#태그가 span이면서 class명이 price인 것을 모두 찾는다. 
tags_span_class_price = soup.select('span.price')
print(tags_span_class_price)

# 
