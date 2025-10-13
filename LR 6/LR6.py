import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

data = pd.read_csv("E:/IT/CSaPBD/LR 6/forestfires.csv")
#точечный график
plt.scatter(data['temp'], data ['area'])
plt.xlabel("Температура (°C)")
plt.ylabel("Площадь пожара (га)")
plt.title("Зависимость площади пожара от температуры")
plt.show()

plt.hist(data["temp"], bins=15, color='orange', edgecolor='black')
plt.xlabel("Температура (°C)")
plt.ylabel("Количество наблюдений")
plt.title("Распределение температуры")
plt.show()

import seaborn as sns  # необязательно, но красиво
sns.barplot(x="month", y="area", data=data, estimator="mean")
plt.title("Средняя площадь пожаров по месяцам")
plt.show()