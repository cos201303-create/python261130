#함수연급2.py

#가변인자
def union(*ar):
    result = []
    for item in ar:
        for x in item:
            if x not in result:
                result.append(x)
    return result

print(union(("HAM", "EGG")))
print(union("HAM", "EGG","SPAM"))

#람다함수
g = lambda x, y: x+y
print(g(3,4))

print((lambda x:x*x)(3))

print( list(map(lambda x:x*x, [1,2,3,4])))

