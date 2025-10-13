import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Загружаем данные
data = pd.read_csv("E:/IT/CSaPBD/LR 6/forestfires.csv")

# Быстрый просмотр структуры
print(data.info())
print(data.head())

# Сколько пропусков в каждом столбце
print(data.isnull().sum())

# Визуализация пропусков
plt.figure(figsize=(10,4))
sns.heatmap(data.isnull(), cbar=False, cmap='coolwarm')
plt.title("Пропущенные значения в датасете")
plt.show()

plt.figure(figsize=(12,6))
sns.boxplot(data=data[['temp','RH','wind','rain','area']])
plt.title("Выбросы в числовых признаках")
plt.show()

plt.figure(figsize=(10,8))
sns.heatmap(
    data.select_dtypes(include=['number']).corr(),
    annot=True, fmt=".2f", cmap="coolwarm"
)
plt.title("Корреляционная матрица числовых признаков")
plt.show()


sns.pairplot(data[['temp','RH','wind','rain','area']])
plt.suptitle("Парные зависимости признаков", y=1.02)
plt.show()

# Частоты месяцев
plt.figure(figsize=(10,4))
sns.countplot(x='month', data=data, order=['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'])
plt.title("Частота пожаров по месяцам")
plt.show()

# Частоты дней недели
plt.figure(figsize=(8,4))
sns.countplot(x='day', data=data, order=['mon','tue','wed','thu','fri','sat','sun'])
plt.title("Частота пожаров по дням недели")
plt.show()

plt.figure(figsize=(8,4))
sns.histplot(data['area'], bins=50, kde=True)
plt.title("Распределение целевой переменной (площадь пожара)")
plt.xlabel("Площадь (га)")
plt.show()
