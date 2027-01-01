import requests
import matplotlib.pyplot as plt
import sys

url = "https://gist.githubusercontent.com/0xtanmayx0/0cb22339cb5f52032c1488edde646fbb/raw/61f79af92745fb231ee69c8a992169de2f847e53/scores.json"

try:
    request = requests.get(url, timeout=10)
    request.raise_for_status()
    datas = request.json()
except requests.RequestException as e:
    print(f"Error fetching data: {e}")
    sys.exit()

names = []
avg = []

for data in datas:
    name = data.get("name")
    test1 = data.get("test_1")
    test2 = data.get("test_2")
    test3 = data.get("test_3")
    score_avg = test1 + test2 + test3
    average = score_avg/3
    avg.append(average)
    names.append(name)

plt.bar(names, avg)
plt.xlabel("Students")
plt.ylabel("Average")
plt.title("Students Average")

plt.show()

