import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
import json
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
import os


class KnowledgeBase:
    """Подсистема управления знаниями с проверкой непротиворечивости"""

    def __init__(self):
        self.rules = []
        self.risk_factors = {}
        self.health_categories = {}
        self.explanations = {}
        self.detailed_recommendations = {}
        self._initialize_default_knowledge()

    def _initialize_default_knowledge(self):
        """Инициализация базовых знаний"""
        self.risk_factors = {
            'smoking': {
                'never': 0,
                'rarely': 1,
                'sometimes': 3,
                'often': 6,
                'daily': 10
            },
            'alcohol': {
                'never': 0,
                'rarely': 1,
                'sometimes': 2,
                'often': 4,
                'daily': 8
            },
            'physical_activity': {
                'none': 4,
                'light': 1,
                'moderate': 0,
                'intensive': -2
            },
            'nutrition': {
                'poor': 4,
                'average': 1,
                'good': 0,
                'excellent': -2
            },
            'sleep': {
                'poor': 3,
                'average': 1,
                'good': 0,
                'excellent': -1
            },
            'stress': {
                'high': 4,
                'medium': 2,
                'low': 0,
                'none': -1
            }
        }

        self.health_categories = {
            (0, 5): "Отличное здоровье",
            (6, 12): "Хорошее здоровье",
            (13, 20): "Среднее здоровье",
            (21, 30): "Плохое здоровье",
            (31, 100): "Критическое здоровье - требуется консультация врача!"
        }

        self._initialize_detailed_recommendations()
        self._initialize_rules()
        self._initialize_explanations()

    def _initialize_detailed_recommendations(self):
        """Инициализация детальных рекомендаций с медицинскими обоснованиями"""
        self.detailed_recommendations = {
            'smoking': {
                'rarely': {
                    'risk_level': 'низкий',
                    'health_risks': [
                        "Повышение артериального давления",
                        "Раздражение дыхательных путей",
                        "Временное снижение иммунитета"
                    ],
                    'recommendations': [
                        "Полностью отказаться от курения для исключения рисков",
                        "Избегать пассивного курения",
                        "Увеличить потребление витамина C для поддержки иммунитета"
                    ],
                    'long_term_effects': "Эпизодическое курение может перерасти в привычку"
                },
                'sometimes': {
                    'risk_level': 'умеренный',
                    'health_risks': [
                        "Развитие хронического бронхита",
                        "Повышение риска сердечно-сосудистых заболеваний на 30%",
                        "Ухудшение состояния кожи и зубов",
                        "Снижение физической выносливости"
                    ],
                    'recommendations': [
                        "Сократить частоту курения до минимума",
                        "Пройти обследование у пульмонолога",
                        "Начать программу по отказу от курения",
                        "Увеличить кардионагрузки для укрепления сердца"
                    ],
                    'long_term_effects': "Риск развития ХОБЛ и рака легких увеличивается в 2 раза"
                },
                'often': {
                    'risk_level': 'высокий',
                    'health_risks': [
                        "Высокий риск развития рака легких, гортани и ротовой полости",
                        "Хроническая обструктивная болезнь легких (ХОБЛ)",
                        "Ишемическая болезнь сердца, риск инфаркта повышен на 50%",
                        "Инсульты и атеросклероз",
                        "Импотенция и бесплодие",
                        "Преждевременное старение кожи"
                    ],
                    'recommendations': [
                        "Немедленно начать программу полного отказа от курения",
                        "Обратиться к наркологу для медикаментозной поддержки",
                        "Пройти полное медицинское обследование",
                        "Использовать никотинозаместительную терапию",
                        "Присоединиться к группе поддержки"
                    ],
                    'long_term_effects': "Сокращение продолжительности жизни на 10-15 лет"
                },
                'daily': {
                    'risk_level': 'очень высокий',
                    'health_risks': [
                        "Критический риск онкологических заболеваний (рак легких - в 25 раз выше)",
                        "Тяжелая форма ХОБЛ с дыхательной недостаточностью",
                        "Высокий риск инфаркта миокарда и инсульта",
                        "Язвенная болезнь желудка и 12-перстной кишки",
                        "Остеопороз и переломы костей",
                        "Катаракта и macular degeneration"
                    ],
                    'recommendations': [
                        "СРОЧНО обратиться за медицинской помощью",
                        "Пройти стационарное лечение от табачной зависимости",
                        "Ежегодно проходить флюорографию и спирографию",
                        "Контроль артериального давления и холестерина",
                        "Полное изменение образа жизни"
                    ],
                    'long_term_effects': "Высокая вероятность инвалидности и сокращения жизни на 15-20 лет"
                }
            },
            'alcohol': {
                'rarely': {
                    'risk_level': 'минимальный',
                    'health_risks': [
                        "Временное повышение артериального давления",
                        "Нарушение качества сна"
                    ],
                    'recommendations': [
                        "Соблюдать умеренность в употреблении",
                        "Не употреблять алкоголь перед управлением транспортным средством"
                    ],
                    'long_term_effects': "При контроле рисков минимальны"
                },
                'sometimes': {
                    'risk_level': 'низкий',
                    'health_risks': [
                        "Нагрузка на печень",
                        "Риск развития гастрита",
                        "Нарушение метаболизма"
                    ],
                    'recommendations': [
                        "Соблюдать безалкогольные дни (минимум 3-4 в неделю)",
                        "Не превышать рекомендуемые дозы",
                        "Регулярно проверять печеночные пробы"
                    ],
                    'long_term_effects': "При соблюдении мер риск заболеваний печени низкий"
                },
                'often': {
                    'risk_level': 'умеренный',
                    'health_risks': [
                        "Развитие алкогольной болезни печени",
                        "Панкреатит",
                        "Артериальная гипертензия",
                        "Нарушения памяти и когнитивных функций",
                        "Депрессия и тревожность"
                    ],
                    'recommendations': [
                        "Сократить употребление до 1-2 раз в неделю",
                        "Пройти обследование у гастроэнтеролога",
                        "Консультация психолога",
                        "Ввести регулярные физические нагрузки"
                    ],
                    'long_term_effects': "Риск цирроза печени и панкреатита"
                },
                'daily': {
                    'risk_level': 'очень высокий',
                    'health_risks': [
                        "Цирроз печени и печеночная недостаточность",
                        "Острый и хронический панкреатит",
                        "Кардиомиопатия и аритмии",
                        "Полинейропатия",
                        "Энцефалопатия и деменция",
                        "Высокий риск несчастных случаев"
                    ],
                    'recommendations': [
                        "Немедленное обращение к наркологу",
                        "Стационарное лечение алкогольной зависимости",
                        "Полный отказ от алкоголя",
                        "Реабилитационная программа",
                        "Поддержка семьи и групп взаимопомощи"
                    ],
                    'long_term_effects': "Высокий риск инвалидности и летального исхода"
                }
            }
        }

    def _initialize_rules(self):
        """Инициализация продукционных правил"""
        self.rules = [
            {
                'id': 1,
                'condition': "smoking == 'never'",
                'action': "points = 0",
                'description': "Если человек никогда не курит"
            },
            {
                'id': 2,
                'condition': "smoking == 'rarely'",
                'action': "points = 1",
                'description': "Если человек курит редко"
            },
            {
                'id': 3,
                'condition': "smoking == 'sometimes'",
                'action': "points = 3",
                'description': "Если человек курит иногда"
            },
            {
                'id': 4,
                'condition': "smoking == 'often'",
                'action': "points = 6",
                'description': "Если человек курит часто"
            },
            {
                'id': 5,
                'condition': "smoking == 'daily'",
                'action': "points = 10",
                'description': "Если человек курит ежедневно"
            },
            {
                'id': 6,
                'condition': "alcohol == 'never'",
                'action': "points = 0",
                'description': "Если человек никогда не пьет алкоголь"
            },
            {
                'id': 7,
                'condition': "alcohol == 'daily'",
                'action': "points = 8",
                'description': "Если человек пьет алкоголь ежедневно"
            }
        ]

    def _initialize_explanations(self):
        """Инициализация системы объяснений"""
        self.explanations = {
            'smoking_risk': "Курение является одним из основных факторов риска развития заболеваний дыхательной системы, сердечно-сосудистых заболеваний и онкологии. Содержит более 70 канцерогенных веществ.",
            'alcohol_risk': "Чрезмерное употребление алкоголя негативно влияет на печень, нервную систему и может привести к развитию зависимостей. Этиловый спирт - клеточный яд.",
            'physical_activity_benefit': "Регулярная физическая активность укрепляет сердечно-сосудистую систему, улучшает метаболизм и способствует поддержанию здорового веса.",
            'nutrition_importance': "Сбалансированное питание обеспечивает организм необходимыми питательными веществами, витаминами и минералами для оптимального функционирования.",
            'sleep_impact': "Качественный сон необходим для восстановления организма, укрепления иммунной системы и поддержания когнитивных функций.",
            'stress_management': "Хронический стресс может привести к различным заболеваниям, включая сердечно-сосудистые проблемы и психические расстройства."
        }

    def get_detailed_smoking_recommendations(self, frequency: str) -> List[str]:
        """Получение детальных рекомендаций по курению"""
        if frequency in self.detailed_recommendations['smoking']:
            data = self.detailed_recommendations['smoking'][frequency]
            recommendations = []

            recommendations.append(f"🚭 КУРЕНИЕ ({frequency.upper()}) - Уровень риска: {data['risk_level'].upper()}")
            recommendations.append("📋 ОСНОВНЫЕ РИСКИ:")
            for risk in data['health_risks']:
                recommendations.append(f"   • {risk}")

            recommendations.append("💡 РЕКОМЕНДАЦИИ:")
            for rec in data['recommendations']:
                recommendations.append(f"   • {rec}")

            recommendations.append(f"⏳ ДОЛГОСРОЧНЫЕ ПОСЛЕДСТВИЯ: {data['long_term_effects']}")

            return recommendations
        return []

    def get_detailed_alcohol_recommendations(self, frequency: str) -> List[str]:
        """Получение детальных рекомендаций по алкоголю"""
        if frequency in self.detailed_recommendations['alcohol']:
            data = self.detailed_recommendations['alcohol'][frequency]
            recommendations = []

            recommendations.append(f"🍷 АЛКОГОЛЬ ({frequency.upper()}) - Уровень риска: {data['risk_level'].upper()}")
            recommendations.append("📋 ОСНОВНЫЕ РИСКИ:")
            for risk in data['health_risks']:
                recommendations.append(f"   • {risk}")

            recommendations.append("💡 РЕКОМЕНДАЦИИ:")
            for rec in data['recommendations']:
                recommendations.append(f"   • {rec}")

            recommendations.append(f"⏳ ДОЛГОСРОЧНЫЕ ПОСЛЕДСТВИЯ: {data['long_term_effects']}")

            return recommendations
        return []

    def add_rule(self, condition: str, action: str, description: str) -> Tuple[bool, str]:
        """Добавление нового правила с проверкой непротиворечивости"""
        new_rule = {
            'id': len(self.rules) + 1,
            'condition': condition,
            'action': action,
            'description': description
        }

        # Проверка на противоречия
        conflict, message = self._check_rule_conflict(new_rule)
        if conflict:
            return False, message

        self.rules.append(new_rule)
        return True, "Правило успешно добавлено"

    def _check_rule_conflict(self, new_rule: Dict) -> Tuple[bool, str]:
        """Проверка нового правила на противоречия с существующими"""
        for rule in self.rules:
            # Проверка на дубликаты
            if (rule['condition'] == new_rule['condition'] and
                    rule['action'] == new_rule['action']):
                return True, "Такое правило уже существует"

            # Проверка на противоположные действия при одинаковых условиях
            if (rule['condition'] == new_rule['condition'] and
                    rule['action'] != new_rule['action']):
                return True, f"Противоречие с правилом {rule['id']}: одинаковые условия, но разные действия"

        return False, ""

    def add_risk_factor(self, factor: str, levels: Dict) -> Tuple[bool, str]:
        """Добавление нового фактора риска"""
        if factor in self.risk_factors:
            return False, "Такой фактор риска уже существует"

        self.risk_factors[factor] = levels
        return True, f"Фактор риска '{factor}' успешно добавлен"

    def get_explanation(self, key: str) -> str:
        """Получение объяснения по ключу"""
        return self.explanations.get(key, "Объяснение не найдено")

    def save_knowledge(self, filename: str):
        """Сохранение базы знаний в файл"""
        knowledge = {
            'risk_factors': self.risk_factors,
            'health_categories': self.health_categories,
            'rules': self.rules,
            'explanations': self.explanations,
            'detailed_recommendations': self.detailed_recommendations
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(knowledge, f, ensure_ascii=False, indent=2)

    def load_knowledge(self, filename: str) -> Tuple[bool, str]:
        """Загрузка базы знаний из файла"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                knowledge = json.load(f)

            self.risk_factors = knowledge.get('risk_factors', {})
            self.health_categories = knowledge.get('health_categories', {})
            self.rules = knowledge.get('rules', [])
            self.explanations = knowledge.get('explanations', {})
            self.detailed_recommendations = knowledge.get('detailed_recommendations', {})

            return True, "База знаний успешно загружена"
        except Exception as e:
            return False, f"Ошибка загрузки: {str(e)}"


class HealthExpertSystem:
    def __init__(self):
        self.knowledge_base = KnowledgeBase()
        self.analysis_history = []
        self.current_dataframe = None

    def calculate_health_score(self, person_data: Dict) -> Tuple[int, str, List[str], List[str]]:
        """Рассчитывает баллы здоровья с использованием продукционных правил"""
        total_score = 0
        recommendations = []
        explanation_steps = []

        # Применяем правила для расчета баллов
        for factor, value in person_data.items():
            if factor in self.knowledge_base.risk_factors:
                factor_levels = self.knowledge_base.risk_factors[factor]
                if value in factor_levels:
                    points = factor_levels[value]
                    total_score += points
                    explanation_steps.append(f"{factor}: {value} → {points} баллов")

        # Применяем детальные правила для рекомендаций
        smoking_freq = person_data.get('smoking', 'never')
        alcohol_freq = person_data.get('alcohol', 'never')

        # Рекомендации по курению
        if smoking_freq != 'never':
            smoking_recs = self.knowledge_base.get_detailed_smoking_recommendations(smoking_freq)
            recommendations.extend(smoking_recs)

        # Рекомендации по алкоголю
        if alcohol_freq != 'never':
            alcohol_recs = self.knowledge_base.get_detailed_alcohol_recommendations(alcohol_freq)
            recommendations.extend(alcohol_recs)

        # Добавляем общие рекомендации для других факторов
        if person_data.get('physical_activity') in ['none', 'light']:
            recommendations.append("🏃‍♂️ ФИЗИЧЕСКАЯ АКТИВНОСТЬ: Увеличьте регулярные нагрузки до 150 минут в неделю")

        if person_data.get('nutrition') in ['poor', 'average']:
            recommendations.append("🥗 ПИТАНИЕ: Увеличьте потребление овощей, фруктов и цельнозерновых продуктов")

        if person_data.get('sleep') == 'poor':
            recommendations.append("😴 СОН: Старайтесь спать 7-9 часов ежедневно, соблюдайте гигиену сна")

        if person_data.get('stress') in ['high', 'medium']:
            recommendations.append("🧘‍♂️ СТРЕСС: Практикуйте техники релаксации, медитацию, регулярные перерывы")

        # Если нет специальных рекомендаций, добавляем общую
        if not recommendations:
            recommendations.append("✅ Отличные привычки! Продолжайте в том же духе.")

        # Определяем категорию здоровья
        health_category = self._get_health_category(total_score)

        return total_score, health_category, recommendations, explanation_steps

    def _get_health_category(self, score: int) -> str:
        """Определяет категорию здоровья по баллам"""
        for (min_score, max_score), category in self.knowledge_base.health_categories.items():
            if min_score <= score <= max_score:
                return category
        return "Отличное здоровье"

    def analyze_csv_file(self, file_path: str) -> pd.DataFrame:
        """Анализирует CSV файл с данными о людях"""
        try:
            df = pd.read_csv(file_path)
            self.current_dataframe = df

            required_columns = ['name', 'smoking', 'alcohol']
            missing_columns = [col for col in required_columns if col not in df.columns]

            if missing_columns:
                raise ValueError(f"Отсутствуют обязательные колонки: {missing_columns}")

            df['health_score'] = 0
            df['health_category'] = ''
            df['recommendations'] = ''
            df['explanation'] = ''

            for index, row in df.iterrows():
                person_data = {
                    'smoking': row.get('smoking', 'never'),
                    'alcohol': row.get('alcohol', 'never'),
                    'physical_activity': row.get('physical_activity', 'none'),
                    'nutrition': row.get('nutrition', 'average'),
                    'sleep': row.get('sleep', 'average'),
                    'stress': row.get('stress', 'medium')
                }

                score, category, recommendations, explanation_steps = self.calculate_health_score(person_data)
                rec_text = "\n".join(
                    recommendations) if recommendations else "✅ Отличные привычки! Продолжайте в том же духе."
                expl_text = " | ".join(explanation_steps)

                df.at[index, 'health_score'] = score
                df.at[index, 'health_category'] = category
                df.at[index, 'recommendations'] = rec_text
                df.at[index, 'explanation'] = expl_text

                # Сохраняем в историю
                self.analysis_history.append({
                    'name': row['name'],
                    'score': score,
                    'category': category,
                    'explanation': explanation_steps
                })

            return df

        except Exception as e:
            print(f"❌ Ошибка при анализе файла: {e}")
            return None

    def add_new_person(self, person_data: Dict) -> Tuple[bool, str]:
        """Добавляет нового пользователя и анализирует его данные"""
        try:
            # Анализируем данные нового пользователя
            score, category, recommendations, explanation_steps = self.calculate_health_score(person_data)
            rec_text = "\n".join(
                recommendations) if recommendations else "✅ Отличные привычки! Продолжайте в том же духе."
            expl_text = " | ".join(explanation_steps)

            # Создаем новую строку для DataFrame
            new_row = {
                'name': person_data['name'],
                'smoking': person_data.get('smoking', 'never'),
                'alcohol': person_data.get('alcohol', 'never'),
                'physical_activity': person_data.get('physical_activity', 'none'),
                'nutrition': person_data.get('nutrition', 'average'),
                'sleep': person_data.get('sleep', 'average'),
                'stress': person_data.get('stress', 'medium'),
                'health_score': score,
                'health_category': category,
                'recommendations': rec_text,
                'explanation': expl_text
            }

            # Добавляем в текущий DataFrame
            if self.current_dataframe is None:
                # Создаем новый DataFrame если его нет
                self.current_dataframe = pd.DataFrame([new_row])
            else:
                self.current_dataframe = pd.concat([self.current_dataframe, pd.DataFrame([new_row])], ignore_index=True)

            # Добавляем в историю анализа
            self.analysis_history.append({
                'name': person_data['name'],
                'score': score,
                'category': category,
                'explanation': explanation_steps
            })

            return True, f"Пользователь {person_data['name']} успешно добавлен!\nБаллы здоровья: {score}\nКатегория: {category}"

        except Exception as e:
            return False, f"Ошибка при добавлении пользователя: {str(e)}"

    def get_detailed_explanation(self, person_name: str) -> List[str]:
        """Получает детальное объяснение для конкретного человека"""
        for analysis in self.analysis_history:
            if analysis['name'] == person_name:
                return analysis['explanation']
        return []

    def get_current_dataframe(self) -> pd.DataFrame:
        """Возвращает текущий DataFrame"""
        return self.current_dataframe


class AddPersonDialog(simpledialog.Dialog):
    """Диалоговое окно для добавления нового пользователя"""

    def __init__(self, parent, knowledge_base):
        self.knowledge_base = knowledge_base
        self.result_data = None
        super().__init__(parent)

    def body(self, master):
        self.title("Добавить нового пользователя")
        self.geometry("400x500")

        ttk.Label(master, text="Данные нового пользователя", font=('Arial', 12, 'bold')).grid(row=0, column=0,
                                                                                              columnspan=2, pady=10)

        # Имя
        ttk.Label(master, text="ФИО:").grid(row=1, column=0, sticky='w', pady=5)
        self.name_entry = ttk.Entry(master, width=30)
        self.name_entry.grid(row=1, column=1, padx=5, pady=5)

        # Курение
        ttk.Label(master, text="Курение:").grid(row=2, column=0, sticky='w', pady=5)
        self.smoking_combo = ttk.Combobox(master, values=list(self.knowledge_base.risk_factors['smoking'].keys()),
                                          state="readonly")
        self.smoking_combo.grid(row=2, column=1, padx=5, pady=5)
        self.smoking_combo.set('never')

        # Алкоголь
        ttk.Label(master, text="Алкоголь:").grid(row=3, column=0, sticky='w', pady=5)
        self.alcohol_combo = ttk.Combobox(master, values=list(self.knowledge_base.risk_factors['alcohol'].keys()),
                                          state="readonly")
        self.alcohol_combo.grid(row=3, column=1, padx=5, pady=5)
        self.alcohol_combo.set('never')

        # Физическая активность
        ttk.Label(master, text="Физ. активность:").grid(row=4, column=0, sticky='w', pady=5)
        self.activity_combo = ttk.Combobox(master,
                                           values=list(self.knowledge_base.risk_factors['physical_activity'].keys()),
                                           state="readonly")
        self.activity_combo.grid(row=4, column=1, padx=5, pady=5)
        self.activity_combo.set('none')

        # Питание
        ttk.Label(master, text="Питание:").grid(row=5, column=0, sticky='w', pady=5)
        self.nutrition_combo = ttk.Combobox(master, values=list(self.knowledge_base.risk_factors['nutrition'].keys()),
                                            state="readonly")
        self.nutrition_combo.grid(row=5, column=1, padx=5, pady=5)
        self.nutrition_combo.set('average')

        # Сон
        ttk.Label(master, text="Сон:").grid(row=6, column=0, sticky='w', pady=5)
        self.sleep_combo = ttk.Combobox(master, values=list(self.knowledge_base.risk_factors['sleep'].keys()),
                                        state="readonly")
        self.sleep_combo.grid(row=6, column=1, padx=5, pady=5)
        self.sleep_combo.set('average')

        # Стресс
        ttk.Label(master, text="Стресс:").grid(row=7, column=0, sticky='w', pady=5)
        self.stress_combo = ttk.Combobox(master, values=list(self.knowledge_base.risk_factors['stress'].keys()),
                                         state="readonly")
        self.stress_combo.grid(row=7, column=1, padx=5, pady=5)
        self.stress_combo.set('medium')

        return self.name_entry  # initial focus

    def validate(self):
        """Проверка введенных данных"""
        if not self.name_entry.get().strip():
            messagebox.showerror("Ошибка", "Введите ФИО пользователя")
            return False
        return True

    def apply(self):
        """Сбор данных при нажатии OK"""
        self.result_data = {
            'name': self.name_entry.get().strip(),
            'smoking': self.smoking_combo.get(),
            'alcohol': self.alcohol_combo.get(),
            'physical_activity': self.activity_combo.get(),
            'nutrition': self.nutrition_combo.get(),
            'sleep': self.sleep_combo.get(),
            'stress': self.stress_combo.get()
        }


class DetailedRecommendationsWindow(tk.Toplevel):
    """Окно с детальными рекомендациями"""

    def __init__(self, parent, person_name, recommendations):
        super().__init__(parent)
        self.title(f"Детальные рекомендации для {person_name}")
        self.geometry("800x600")

        self.recommendations = recommendations

        self._create_widgets()

    def _create_widgets(self):
        """Создание виджетов окна"""
        main_frame = ttk.Frame(self)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)

        ttk.Label(main_frame, text="Детальный анализ здоровья и рекомендации",
                  font=('Arial', 14, 'bold')).pack(pady=10)

        # Текстовая область с рекомендациями
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill='both', expand=True)

        text_area = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, width=80, height=30)
        text_area.pack(fill='both', expand=True, padx=5, pady=5)

        # Заполняем текст
        text_area.insert(tk.END, f"Пациент: {self.recommendations}\n\n")

        text_area.config(state=tk.DISABLED)

        # Кнопка закрытия
        ttk.Button(main_frame, text="Закрыть", command=self.destroy).pack(pady=10)


class HealthExpertGUI:
    """Графический интерфейс для экспертной системы"""

    def __init__(self, root):
        self.root = root
        self.root.title("🏥 Экспертная система оценки здоровья")
        self.root.geometry("1200x800")

        self.expert_system = HealthExpertSystem()

        self._create_widgets()
        self._setup_layout()

    def _create_widgets(self):
        """Создание виджетов интерфейса"""
        # Создание вкладок
        self.notebook = ttk.Notebook(self.root)

        # Вкладка анализа данных
        self.analysis_frame = ttk.Frame(self.notebook)
        self._create_analysis_tab()

        # Вкладка управления знаниями
        self.knowledge_frame = ttk.Frame(self.notebook)
        self._create_knowledge_tab()

        # Вкладка объяснений
        self.explanation_frame = ttk.Frame(self.notebook)
        self._create_explanation_tab()

        self.notebook.add(self.analysis_frame, text="📊 Анализ данных")
        self.notebook.add(self.knowledge_frame, text="🧠 Управление знаниями")
        self.notebook.add(self.explanation_frame, text="📖 Объяснения")
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)

    def _create_analysis_tab(self):
        """Создание вкладки анализа данных"""
        # Загрузка файла
        ttk.Label(self.analysis_frame, text="Загрузка CSV файла:").grid(row=0, column=0, sticky='w', pady=5)
        self.file_path_entry = ttk.Entry(self.analysis_frame, width=50)
        self.file_path_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(self.analysis_frame, text="Обзор", command=self._browse_file).grid(row=0, column=2, padx=5)
        ttk.Button(self.analysis_frame, text="Создать пример", command=self._create_sample).grid(row=0, column=3,
                                                                                                 padx=5)

        # Кнопки управления
        button_frame = ttk.Frame(self.analysis_frame)
        button_frame.grid(row=1, column=0, columnspan=4, pady=10)

        ttk.Button(button_frame, text="Запустить анализ", command=self._analyze_data).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Добавить пользователя", command=self._add_person_dialog).pack(side='left',
                                                                                                     padx=5)
        ttk.Button(button_frame, text="Детальные рекомендации", command=self._show_detailed_recommendations).pack(
            side='left', padx=5)
        ttk.Button(button_frame, text="Сохранить результаты", command=self._save_results).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Очистить таблицу", command=self._clear_table).pack(side='left', padx=5)

        # Таблица результатов
        self.results_tree = ttk.Treeview(self.analysis_frame, columns=('Name', 'Score', 'Category', 'Recommendations'),
                                         show='headings')
        self.results_tree.heading('Name', text='Имя')
        self.results_tree.heading('Score', text='Баллы')
        self.results_tree.heading('Category', text='Категория')
        self.results_tree.heading('Recommendations', text='Рекомендации')
        self.results_tree.grid(row=2, column=0, columnspan=4, sticky='nsew', pady=10)

        # Прокрутка для таблицы
        scrollbar = ttk.Scrollbar(self.analysis_frame, orient="vertical", command=self.results_tree.yview)
        scrollbar.grid(row=2, column=4, sticky='ns')
        self.results_tree.configure(yscrollcommand=scrollbar.set)

        # Область детального объяснения
        ttk.Label(self.analysis_frame, text="Детальное объяснение:").grid(row=3, column=0, sticky='w', pady=5)
        self.explanation_text = scrolledtext.ScrolledText(self.analysis_frame, width=80, height=10)
        self.explanation_text.grid(row=4, column=0, columnspan=4, sticky='nsew', pady=5)

        # Привязка события выбора в таблице
        self.results_tree.bind('<<TreeviewSelect>>', self._show_detailed_explanation)

    def _create_knowledge_tab(self):
        """Создание вкладки управления знаниями"""
        # Добавление правил
        ttk.Label(self.knowledge_frame, text="Добавить новое правило:").grid(row=0, column=0, sticky='w', pady=5)

        ttk.Label(self.knowledge_frame, text="Условие:").grid(row=1, column=0, sticky='w', pady=2)
        self.condition_entry = ttk.Entry(self.knowledge_frame, width=50)
        self.condition_entry.grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(self.knowledge_frame, text="Действие:").grid(row=2, column=0, sticky='w', pady=2)
        self.action_entry = ttk.Entry(self.knowledge_frame, width=50)
        self.action_entry.grid(row=2, column=1, padx=5, pady=2)

        ttk.Label(self.knowledge_frame, text="Описание:").grid(row=3, column=0, sticky='w', pady=2)
        self.description_entry = ttk.Entry(self.knowledge_frame, width=50)
        self.description_entry.grid(row=3, column=1, padx=5, pady=2)

        ttk.Button(self.knowledge_frame, text="Добавить правило", command=self._add_rule).grid(row=4, column=0,
                                                                                               columnspan=2, pady=10)

        # Список существующих правил
        ttk.Label(self.knowledge_frame, text="Существующие правила:").grid(row=5, column=0, sticky='w', pady=5)
        self.rules_text = scrolledtext.ScrolledText(self.knowledge_frame, width=80, height=15)
        self.rules_text.grid(row=6, column=0, columnspan=2, sticky='nsew', pady=5)

        # Кнопки управления базой знаний
        ttk.Button(self.knowledge_frame, text="Обновить список правил", command=self._refresh_rules).grid(row=7,
                                                                                                          column=0,
                                                                                                          pady=5)
        ttk.Button(self.knowledge_frame, text="Сохранить базу знаний", command=self._save_knowledge).grid(row=7,
                                                                                                          column=1,
                                                                                                          pady=5)
        ttk.Button(self.knowledge_frame, text="Загрузить базу знаний", command=self._load_knowledge).grid(row=8,
                                                                                                          column=0,
                                                                                                          pady=5)

        self._refresh_rules()

    def _create_explanation_tab(self):
        """Создание вкладки объяснений"""
        ttk.Label(self.explanation_frame, text="База знаний объяснений:").pack(anchor='w', pady=5)

        self.explanations_text = scrolledtext.ScrolledText(self.explanation_frame, width=80, height=20)
        self.explanations_text.pack(fill='both', expand=True, padx=5, pady=5)

        self._refresh_explanations()

    def _setup_layout(self):
        """Настройка layout"""
        self.analysis_frame.grid_rowconfigure(2, weight=1)
        self.analysis_frame.grid_columnconfigure(1, weight=1)

        self.knowledge_frame.grid_rowconfigure(6, weight=1)
        self.knowledge_frame.grid_columnconfigure(1, weight=1)

    def _browse_file(self):
        """Обзор файлов"""
        from tkinter import filedialog
        filename = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if filename:
            self.file_path_entry.delete(0, tk.END)
            self.file_path_entry.insert(0, filename)

    def _create_sample(self):
        """Создание примера CSV файла"""
        sample_data = {
            'name': ['Иван Петров', 'Мария Сидорова', 'Алексей Кузнецов', 'Елена Воробьева'],
            'smoking': ['never', 'daily', 'sometimes', 'rarely'],
            'alcohol': ['rarely', 'often', 'sometimes', 'never'],
            'physical_activity': ['moderate', 'none', 'light', 'intensive'],
            'nutrition': ['good', 'poor', 'average', 'excellent'],
            'sleep': ['good', 'poor', 'average', 'excellent'],
            'stress': ['medium', 'high', 'low', 'none']
        }

        df = pd.DataFrame(sample_data)
        df.to_csv('sample_health_data.csv', index=False, encoding='utf-8')
        self.file_path_entry.delete(0, tk.END)
        self.file_path_entry.insert(0, 'sample_health_data.csv')
        messagebox.showinfo("Успех", "Пример файла создан: sample_health_data.csv")

    def _analyze_data(self):
        """Анализ данных"""
        file_path = self.file_path_entry.get()
        if not file_path:
            messagebox.showerror("Ошибка", "Укажите путь к CSV файлу")
            return

        if not os.path.exists(file_path):
            messagebox.showerror("Ошибка", "Файл не существует")
            return

        # Очистка таблицы
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)

        # Выполнение анализа
        results_df = self.expert_system.analyze_csv_file(file_path)

        if results_df is not None:
            self._populate_results_table(results_df)
            messagebox.showinfo("Успех", f"Проанализировано {len(results_df)} записей")
        else:
            messagebox.showerror("Ошибка", "Не удалось проанализировать файл")

    def _populate_results_table(self, df: pd.DataFrame):
        """Заполнение таблицы результатами"""
        for _, row in df.iterrows():
            # Берем только первую строку рекомендаций для отображения в таблице
            short_rec = row['recommendations'].split('\n')[0] if row['recommendations'] else ""
            self.results_tree.insert('', 'end', values=(
                row['name'],
                row['health_score'],
                row['health_category'],
                short_rec
            ))

    def _add_person_dialog(self):
        """Диалоговое окно добавления нового пользователя"""
        dialog = AddPersonDialog(self.root, self.expert_system.knowledge_base)

        if dialog.result_data is not None:
            success, message = self.expert_system.add_new_person(dialog.result_data)

            if success:
                messagebox.showinfo("Успех", message)
                # Обновляем таблицу
                for item in self.results_tree.get_children():
                    self.results_tree.delete(item)
                self._populate_results_table(self.expert_system.get_current_dataframe())
            else:
                messagebox.showerror("Ошибка", message)

    def _show_detailed_recommendations(self):
        """Показ детальных рекомендаций для выбранного пользователя"""
        selection = self.results_tree.selection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите пользователя из таблицы")
            return

        item = self.results_tree.item(selection[0])
        person_name = item['values'][0]

        # Находим рекомендации для выбранного пользователя
        if self.expert_system.current_dataframe is not None:
            person_data = self.expert_system.current_dataframe[
                self.expert_system.current_dataframe['name'] == person_name
                ]
            if not person_data.empty:
                recommendations = person_data.iloc[0]['recommendations']
                DetailedRecommendationsWindow(self.root, person_name, recommendations)

    def _save_results(self):
        """Сохранение результатов анализа"""
        if self.expert_system.current_dataframe is None or self.expert_system.current_dataframe.empty:
            messagebox.showerror("Ошибка", "Нет данных для сохранения")
            return

        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        if filename:
            self.expert_system.current_dataframe.to_csv(filename, index=False, encoding='utf-8')
            messagebox.showinfo("Успех", f"Результаты сохранены в {filename}")

    def _clear_table(self):
        """Очистка таблицы результатов"""
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        self.explanation_text.delete(1.0, tk.END)
        self.expert_system.current_dataframe = None
        messagebox.showinfo("Успех", "Таблица очищена")

    def _show_detailed_explanation(self, event):
        """Показ детального объяснения для выбранной записи"""
        selection = self.results_tree.selection()
        if not selection:
            return

        item = self.results_tree.item(selection[0])
        person_name = item['values'][0]

        explanations = self.expert_system.get_detailed_explanation(person_name)

        self.explanation_text.delete(1.0, tk.END)
        self.explanation_text.insert(tk.END, f"Детальное объяснение для {person_name}:\n\n")

        for i, explanation in enumerate(explanations, 1):
            self.explanation_text.insert(tk.END, f"{i}. {explanation}\n")

    def _add_rule(self):
        """Добавление нового правила"""
        condition = self.condition_entry.get()
        action = self.action_entry.get()
        description = self.description_entry.get()

        if not condition or not action:
            messagebox.showerror("Ошибка", "Заполните условие и действие")
            return

        success, message = self.expert_system.knowledge_base.add_rule(condition, action, description)

        if success:
            messagebox.showinfo("Успех", message)
            self.condition_entry.delete(0, tk.END)
            self.action_entry.delete(0, tk.END)
            self.description_entry.delete(0, tk.END)
            self._refresh_rules()
        else:
            messagebox.showerror("Ошибка", message)

    def _refresh_rules(self):
        """Обновление списка правил"""
        self.rules_text.delete(1.0, tk.END)

        for rule in self.expert_system.knowledge_base.rules:
            self.rules_text.insert(tk.END, f"Правило {rule['id']}:\n")
            self.rules_text.insert(tk.END, f"  Условие: {rule['condition']}\n")
            self.rules_text.insert(tk.END, f"  Действие: {rule['action']}\n")
            self.rules_text.insert(tk.END, f"  Описание: {rule['description']}\n")
            self.rules_text.insert(tk.END, "-" * 50 + "\n")

    def _refresh_explanations(self):
        """Обновление базы объяснений"""
        self.explanations_text.delete(1.0, tk.END)

        for key, explanation in self.expert_system.knowledge_base.explanations.items():
            self.explanations_text.insert(tk.END, f"{key}:\n{explanation}\n\n")

    def _save_knowledge(self):
        """Сохранение базы знаний"""
        from tkinter import filedialog
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json")]
        )
        if filename:
            self.expert_system.knowledge_base.save_knowledge(filename)
            messagebox.showinfo("Успех", f"База знаний сохранена в {filename}")

    def _load_knowledge(self):
        """Загрузка базы знаний"""
        from tkinter import filedialog
        filename = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if filename:
            success, message = self.expert_system.knowledge_base.load_knowledge(filename)
            if success:
                messagebox.showinfo("Успех", message)
                self._refresh_rules()
                self._refresh_explanations()
            else:
                messagebox.showerror("Ошибка", message)


def main():
    """Основная функция"""
    root = tk.Tk()
    app = HealthExpertGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()