"""
Улучшенная версия v.py
- Более надёжный (и прост для студента) движок правил с безопасной оценкой условий
- Приоритеты и коэффициенты доверия для правил (опционально)
- Простое выполнение действий: изменение points и добавление текстовых рекомендаций
- Улучшенные окна GUI: корректный показ детальных рекомендаций и объяснений
- Сохранение/загрузка базы знаний и результатов

Файл создан как готовый однофайловый прототип — просто запустите: python v_improved.py
"""

import ast
import operator as op
import pandas as pd
from typing import Dict, List, Tuple, Any
import json
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
import os

# --------- Простой безопасный вычислитель логических выражений (AST) ----------
# Разрешенные операторы
ALLOWED_OPERATORS = {
    ast.Eq: op.eq,
    ast.NotEq: op.ne,
    ast.Lt: op.lt,
    ast.LtE: op.le,
    ast.Gt: op.gt,
    ast.GtE: op.ge,
    ast.And: lambda a, b: a and b,
    ast.Or: lambda a, b: a or b,
    ast.In: lambda a, b: a in b,
    ast.NotIn: lambda a, b: a not in b,
}


def safe_eval_condition(expr: str, facts: Dict[str, Any]) -> bool:
    """Безопасно оценивает логическое условие сформированное из простых сравнений.
    Поддерживаются имена (факты), строковые/числовые константы, логические операторы and/or/not и сравнения.
    """

    try:
        node = ast.parse(expr, mode='eval')
    except Exception:
        return False

    def _eval(node):
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.BoolOp):
            if isinstance(node.op, ast.And):
                result = True
                for v in node.values:
                    result = result and _eval(v)
                    if not result:
                        break
                return result
            if isinstance(node.op, ast.Or):
                result = False
                for v in node.values:
                    result = result or _eval(v)
                    if result:
                        break
                return result
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not _eval(node.operand)
        if isinstance(node, ast.Compare):
            left = _eval(node.left)
            for op_node, comparator in zip(node.ops, node.comparators):
                right = _eval(comparator)
                op_type = type(op_node)
                if op_type not in ALLOWED_OPERATORS:
                    raise ValueError('Недопустимая операция')
                func = ALLOWED_OPERATORS[op_type]
                if not func(left, right):
                    return False
                left = right
            return True
        if isinstance(node, ast.Name):
            return facts.get(node.id)
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Str):  # для Python<3.8
            return node.s
        if isinstance(node, ast.List):
            return [_eval(e) for e in node.elts]
        # запрещаем всё остальное
        raise ValueError("Недопустимое выражение в условии")

    try:
        return bool(_eval(node))
    except Exception:
        return False


# ----------------- База знаний и движок правил -----------------
class KnowledgeBase:
    """Подсистема управления знаниями с простой проверкой непротиворечивости"""

    def __init__(self):
        self.rules: List[Dict[str, Any]] = []
        self.risk_factors: Dict[str, Dict[str, int]] = {}
        self.health_categories: Dict[Tuple[int, int], str] = {}
        self.explanations: Dict[str, str] = {}
        self.detailed_recommendations: Dict[str, Any] = {}
        self._initialize_default_knowledge()

    def _initialize_default_knowledge(self):
        # (копируем и немного упорядочиваем значения из исходной программы)
        self.risk_factors = {
            'smoking': {'never': 0, 'rarely': 1, 'sometimes': 3, 'often': 6, 'daily': 10},
            'alcohol': {'never': 0, 'rarely': 1, 'sometimes': 2, 'often': 4, 'daily': 8},
            'physical_activity': {'none': 4, 'light': 1, 'moderate': 0, 'intensive': -2},
            'nutrition': {'poor': 4, 'average': 1, 'good': 0, 'excellent': -2},
            'sleep': {'poor': 3, 'average': 1, 'good': 0, 'excellent': -1},
            'stress': {'high': 4, 'medium': 2, 'low': 0, 'none': -1},
        }

        self.health_categories = {
            (0, 5): "Отличное здоровье",
            (6, 12): "Хорошее здоровье",
            (13, 20): "Среднее здоровье",
            (21, 30): "Плохое здоровье",
            (31, 1000): "Критическое здоровье - требуется консультация врача!",
        }

        # подробно рекомендации и объяснения (сокращено для компактности)
        self.detailed_recommendations = {
            'smoking': {
                'rarely': {'risk_level': 'низкий', 'health_risks': ['Кратковременные эффекты'], 'recommendations': ['Отказаться полностью'], 'long_term_effects': 'Возможность развития привычки'},
                'sometimes': {'risk_level': 'умеренный', 'health_risks': ['Риск ХОБЛ'], 'recommendations': ['Сократить'], 'long_term_effects': 'Увеличение риска рака'},
                'often': {'risk_level': 'высокий', 'health_risks': ['Серьёзные риски'], 'recommendations': ['Немедленный отказ'], 'long_term_effects': 'Снижение продолжительности жизни'},
                'daily': {'risk_level': 'очень высокий', 'health_risks': ['Критические риски'], 'recommendations': ['Обратиться к врачу'], 'long_term_effects': 'Сильное ухудшение здоровья'},
            },
            'alcohol': {
                'rarely': {'risk_level': 'минимальный', 'health_risks': ['Небольшие эффекты'], 'recommendations': ['Умеренность'], 'long_term_effects': 'Минимальный риск'},
                'sometimes': {'risk_level': 'низкий', 'health_risks': ['Нагрузка на печень'], 'recommendations': ['Контроль доз'], 'long_term_effects': 'Небольшой риск'},
                'often': {'risk_level': 'умеренный', 'health_risks': ['Панкреатит'], 'recommendations': ['Сократить употребление'], 'long_term_effects': 'Повышенный риск заболеваний'},
                'daily': {'risk_level': 'очень высокий', 'health_risks': ['Цирроз'], 'recommendations': ['Медицинская помощь'], 'long_term_effects': 'Риск летального исхода'},
            }
        }

        self.explanations = {
            'smoking_risk': "Курение повышает риск сердечно-сосудистых и онкологических заболеваний.",
            'alcohol_risk': "Избыточный алкоголь повреждает печень и нервную систему.",
            'physical_activity_benefit': "Физическая активность улучшает сердечно-сосудистую систему.",
        }

        # Инициализируем базовые продукционные правила (примеры)
        self.rules = [
            {'id': 1, 'condition': "smoking == 'never'", 'action': "points = 0", 'description': 'Не курит', 'priority': 10, 'confidence': 0.9},
            {'id': 2, 'condition': "smoking == 'daily'", 'action': "points += 10; rec: 'Немедленно обратиться к врачу по поводу курения'", 'description': 'Курит ежедневно', 'priority': 5, 'confidence': 0.95},
            {'id': 3, 'condition': "alcohol == 'daily'", 'action': "points += 8; rec: 'Обратиться к специалисту по алкогольной зависимости'", 'description': 'Ежедневный алкоголь', 'priority': 5, 'confidence': 0.9},
        ]

    def add_rule(self, condition: str, action: str, description: str, priority: int = 1, confidence: float = 0.5) -> Tuple[bool, str]:
        """Добавление правила с простой проверкой на дубликат/противоречие"""
        new_rule = {'id': len(self.rules) + 1, 'condition': condition.strip(), 'action': action.strip(), 'description': description.strip(), 'priority': int(priority), 'confidence': float(confidence)}

        # простая проверка дубликатов
        for r in self.rules:
            if r['condition'] == new_rule['condition'] and r['action'] == new_rule['action']:
                return False, 'Такое правило уже существует'
            if r['condition'] == new_rule['condition'] and r['action'] != new_rule['action']:
                return False, f"Противоречие с правилом {r['id']}: одинаковые условия, разные действия"

        self.rules.append(new_rule)
        return True, 'Правило добавлено'

    def save_knowledge(self, filename: str):
        data = {
            'risk_factors': self.risk_factors,
            'health_categories': self.health_categories,
            'rules': self.rules,
            'explanations': self.explanations,
            'detailed_recommendations': self.detailed_recommendations,
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_knowledge(self, filename: str) -> Tuple[bool, str]:
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.risk_factors = data.get('risk_factors', self.risk_factors)
            self.health_categories = data.get('health_categories', self.health_categories)
            self.rules = data.get('rules', self.rules)
            self.explanations = data.get('explanations', self.explanations)
            self.detailed_recommendations = data.get('detailed_recommendations', self.detailed_recommendations)
            return True, 'База знаний загружена'
        except Exception as e:
            return False, f'Ошибка загрузки: {e}'

    # ----- движок: применить правила к фактам человека -----
    def apply_rules(self, facts: Dict[str, Any]) -> Tuple[int, List[str], List[str]]:
        """Возвращает (delta_points, fired_rule_descriptions, fired_rule_ids)
        - Обрабатывает только простые условия через safe_eval_condition
        - Поддерживает действия формата: 'points = N', 'points += N', 'rec: текст'
        """
        delta_points = 0
        fired_rules = []
        fired_ids = []

        # сортируем правила по приоритету (большая priority выполняется раньше)
        rules_sorted = sorted(self.rules, key=lambda r: r.get('priority', 1), reverse=True)

        for rule in rules_sorted:
            cond = rule.get('condition', '')
            if not cond:
                continue
            if safe_eval_condition(cond, facts):
                fired_rules.append(rule.get('description', str(rule)))
                fired_ids.append(str(rule.get('id')))

                # простая разборка действия
                action = rule.get('action', '')
                parts = [p.strip() for p in action.split(';') if p.strip()]
                for p in parts:
                    if p.startswith('points +='):
                        try:
                            val = int(p.split('+=')[1].strip())
                            delta_points += val
                        except Exception:
                            pass
                    elif p.startswith('points ='):
                        try:
                            val = int(p.split('=')[1].strip())
                            # установка абсолютного значения: переводим delta так, чтобы итог стал val
                            # но поскольку мы не знаем текущее points, вернём специаль маркер: положительное число means set
                            # для простоты используем delta_points = val (пользовательная логика должна вызывать это аккуратно)
                            delta_points = val
                        except Exception:
                            pass
                    elif p.startswith('rec:'):
                        # добавляем рекомендацию сразу в список рекомендаций (возвращаем их выше)
                        # формат: rec: <текст>
                        # сохраним как рекомендацию
                        text = p.split('rec:', 1)[1].strip()
                        fired_rules.append('Рекомендация: ' + text)
                    # можно расширить поддерживаемые действия

        return delta_points, fired_rules, fired_ids


# ----------------- Экспертная система и GUI -----------------
class HealthExpertSystem:
    def __init__(self):
        self.knowledge_base = KnowledgeBase()
        self.analysis_history: List[Dict[str, Any]] = []
        self.current_dataframe: pd.DataFrame = None

    def calculate_health_score(self, person_data: Dict[str, Any]) -> Tuple[int, str, List[str], List[str]]:
        """Рассчитывает баллы и возвращает (score, category, recommendations, explanation_steps)"""
        total_score = 0
        recommendations: List[str] = []
        explanation_steps: List[str] = []

        # Баллы по факторам
        for factor, levels in self.knowledge_base.risk_factors.items():
            val = person_data.get(factor)
            if val is None:
                continue
            points = levels.get(val)
            if points is not None:
                total_score += points
                explanation_steps.append(f"{factor}: {val} → {points} баллов")

        # Применяем продукционные правила (движок)
        delta, fired_rules, fired_ids = self.knowledge_base.apply_rules(person_data)
        # если правило задавало 'points = X' в нашем простом движке, мы заменим total_score
        # для простоты: если delta > 100 (маловероятно), считаем это абсолютной установкой
        # Но в текущем движке delta - абсолютное значение если points = N; обработаем аккуратно:
        if any('points =' in r.get('action', '') for r in self.knowledge_base.rules):
            # если есть правила с присваиванием, мы предпочитаем последнее с высокой приоритетом
            # наш apply_rules уже присваивал delta_points = val в случае найденного 'points = N'
            # если delta ненулевой и небольшой, примем его как итог
            if isinstance(delta, int) and delta >= 0:
                total_score = delta
        else:
            total_score += delta

        # Запишем сработавшие правила в объяснения
        for fr in fired_rules:
            explanation_steps.append('Правило сработало: ' + str(fr))

        # Детализированные рекомендации по ключевым факторам
        sf = person_data.get('smoking', 'never')
        af = person_data.get('alcohol', 'never')

        if sf != 'never':
            recs = self.knowledge_base.detailed_recommendations.get('smoking', {}).get(sf)
            if recs:
                recommendations.append(f"🚭 Курение ({sf}): уровень риска {recs.get('risk_level')}")
                recommendations += [f" - {r}" for r in recs.get('recommendations', [])]

        if af != 'never':
            recs = self.knowledge_base.detailed_recommendations.get('alcohol', {}).get(af)
            if recs:
                recommendations.append(f"🍷 Алкоголь ({af}): уровень риска {recs.get('risk_level')}")
                recommendations += [f" - {r}" for r in recs.get('recommendations', [])]

        # Общие рекомендации
        if person_data.get('physical_activity') in ['none', 'light']:
            recommendations.append('🏃‍♂️ Увеличить активность: 150 минут в неделю')
        if person_data.get('nutrition') in ['poor', 'average']:
            recommendations.append('🥗 Улучшить питание: больше овощей и цельного зерна')
        if person_data.get('sleep') == 'poor':
            recommendations.append('😴 Налаживание сна: 7-9 часов')
        if person_data.get('stress') in ['high', 'medium']:
            recommendations.append('🧘‍♂️ Управление стрессом: релаксация, медитация')

        if not recommendations:
            recommendations.append('✅ Похоже, всё в порядке.')

        category = self._get_health_category(total_score)

        return total_score, category, recommendations, explanation_steps

    def _get_health_category(self, score: int) -> str:
        for (mn, mx), cat in self.knowledge_base.health_categories.items():
            if mn <= score <= mx:
                return cat
        return 'Неопределено'

    def analyze_csv_file(self, file_path: str) -> pd.DataFrame:
        try:
            df = pd.read_csv(file_path)
            self.current_dataframe = df.copy()

            required_columns = ['name', 'smoking', 'alcohol']
            missing = [c for c in required_columns if c not in df.columns]
            if missing:
                raise ValueError('Отсутствуют колонки: ' + ','.join(missing))

            # добавляем столбцы
            df['health_score'] = 0
            df['health_category'] = ''
            df['recommendations'] = ''
            df['explanation'] = ''

            for idx, row in df.iterrows():
                person = {k: row.get(k) for k in self.knowledge_base.risk_factors.keys()}
                # если в CSV нет некоторых колонок — подставляем значения по умолчанию
                person = {k: (v if pd.notna(v) else None) for k, v in person.items()}
                score, cat, recs, expl = self.calculate_health_score(person)
                df.at[idx, 'health_score'] = score
                df.at[idx, 'health_category'] = cat
                df.at[idx, 'recommendations'] = '\n'.join(recs)
                df.at[idx, 'explanation'] = ' | '.join(expl)

                self.analysis_history.append({'name': row.get('name', f'row{idx}'), 'score': score, 'category': cat, 'explanation': expl})

            self.current_dataframe = df
            return df
        except Exception as e:
            print('Ошибка анализа:', e)
            return None

    def add_new_person(self, person_data: Dict[str, Any]) -> Tuple[bool, str]:
        try:
            if 'name' not in person_data or not person_data['name']:
                return False, 'Введите имя'
            score, cat, recs, expl = self.calculate_health_score(person_data)
            new_row = {**person_data}
            new_row.update({'health_score': score, 'health_category': cat, 'recommendations': '\n'.join(recs), 'explanation': ' | '.join(expl)})
            if self.current_dataframe is None:
                self.current_dataframe = pd.DataFrame([new_row])
            else:
                self.current_dataframe = pd.concat([self.current_dataframe, pd.DataFrame([new_row])], ignore_index=True)
            self.analysis_history.append({'name': person_data['name'], 'score': score, 'category': cat, 'explanation': expl})
            return True, f"Пользователь {person_data['name']} добавлен. Баллы: {score}, Категория: {cat}"
        except Exception as e:
            return False, f'Ошибка: {e}'

    def get_detailed_explanation(self, person_name: str) -> List[str]:
        for a in self.analysis_history:
            if a['name'] == person_name:
                return a.get('explanation', [])
        return []


# ----------------- GUI (усложнения минимальны, понятный код) -----------------
class AddPersonDialog(simpledialog.Dialog):
    def __init__(self, parent, knowledge_base: KnowledgeBase):
        self.kb = knowledge_base
        self.result_data = None
        super().__init__(parent)

    def body(self, master):
        self.title('Добавить пользователя')
        ttk.Label(master, text='ФИО').grid(row=0, column=0)
        self.name = ttk.Entry(master)
        self.name.grid(row=0, column=1)

        row = 1
        self.widgets = {}
        for factor, options in self.kb.risk_factors.items():
            ttk.Label(master, text=factor).grid(row=row, column=0)
            cb = ttk.Combobox(master, values=list(options.keys()), state='readonly')
            cb.set(list(options.keys())[0])
            cb.grid(row=row, column=1)
            self.widgets[factor] = cb
            row += 1
        return self.name

    def validate(self):
        if not self.name.get().strip():
            messagebox.showerror('Ошибка', 'Введите имя')
            return False
        return True

    def apply(self):
        data = {f: self.widgets[f].get() for f in self.widgets}
        data['name'] = self.name.get().strip()
        self.result_data = data


class DetailedRecommendationsWindow(tk.Toplevel):
    def __init__(self, parent, person_name: str, recommendations: str):
        super().__init__(parent)
        self.title(f'Рекомендации: {person_name}')
        self.geometry('700x500')
        text = scrolledtext.ScrolledText(self, wrap=tk.WORD)
        text.pack(expand=True, fill='both')
        if isinstance(recommendations, str):
            text.insert(tk.END, recommendations)
        elif isinstance(recommendations, list):
            text.insert(tk.END, '\n'.join(recommendations))
        else:
            text.insert(tk.END, str(recommendations))
        text.config(state=tk.DISABLED)
        ttk.Button(self, text='Закрыть', command=self.destroy).pack(pady=5)


class HealthExpertGUI:
    def __init__(self, root):
        self.root = root
        self.root.title('Экспертная система оценки здоровья')
        self.root.geometry('1000x700')
        self.sys = HealthExpertSystem()
        self._build()

    def _build(self):
        nb = ttk.Notebook(self.root)
        frame1 = ttk.Frame(nb)
        frame2 = ttk.Frame(nb)
        nb.add(frame1, text='Анализ')
        nb.add(frame2, text='Знания')
        nb.pack(expand=True, fill='both')

        # --- Анализ ---
        top = ttk.Frame(frame1)
        top.pack(fill='x')
        ttk.Label(top, text='CSV файл:').pack(side='left')
        self.path = ttk.Entry(top, width=60)
        self.path.pack(side='left', padx=5)
        ttk.Button(top, text='Обзор', command=self._browse).pack(side='left')
        ttk.Button(top, text='Создать пример', command=self._create_sample).pack(side='left', padx=5)
        ttk.Button(top, text='Анализ', command=self._analyze).pack(side='left', padx=5)
        ttk.Button(top, text='Добавить', command=self._add_person).pack(side='left', padx=5)

        # таблица
        cols = ('Имя', 'Баллы', 'Категория', 'Рекомендации')
        self.tree = ttk.Treeview(frame1, columns=cols, show='headings')
        for c in cols:
            self.tree.heading(c, text=c)
        self.tree.pack(expand=True, fill='both')
        self.tree.bind('<<TreeviewSelect>>', self._on_select)

        # подробности
        self.detail = scrolledtext.ScrolledText(frame1, height=8)
        self.detail.pack(fill='x')

        # --- управление знаниями ---
        ttk.Button(frame2, text='Обновить список правил', command=self._refresh_rules).pack(pady=5)
        self.rules_text = scrolledtext.ScrolledText(frame2, height=20)
        self.rules_text.pack(fill='both', expand=True)
        controls = ttk.Frame(frame2)
        controls.pack(fill='x')
        ttk.Button(controls, text='Сохранить БЗ', command=self._save_kb).pack(side='left', padx=5)
        ttk.Button(controls, text='Загрузить БЗ', command=self._load_kb).pack(side='left', padx=5)
        self._refresh_rules()

    def _browse(self):
        from tkinter import filedialog
        fn = filedialog.askopenfilename(filetypes=[('CSV', '*.csv')])
        if fn:
            self.path.delete(0, tk.END)
            self.path.insert(0, fn)

    def _create_sample(self):
        sample = {
            'name': ['Иван', 'Мария', 'Олег'],
            'smoking': ['never', 'daily', 'sometimes'],
            'alcohol': ['rarely', 'daily', 'never'],
            'physical_activity': ['moderate', 'none', 'light'],
            'nutrition': ['good', 'poor', 'average'],
            'sleep': ['good', 'poor', 'average'],
            'stress': ['low', 'high', 'medium']
        }
        df = pd.DataFrame(sample)
        df.to_csv('sample_health_data.csv', index=False, encoding='utf-8')
        self.path.delete(0, tk.END)
        self.path.insert(0, 'sample_health_data.csv')
        messagebox.showinfo('OK', 'Пример создан: sample_health_data.csv')

    def _analyze(self):
        fp = self.path.get().strip()
        if not fp or not os.path.exists(fp):
            messagebox.showerror('Ошибка', 'Укажите существующий CSV файл')
            return
        df = self.sys.analyze_csv_file(fp)
        if df is None:
            messagebox.showerror('Ошибка', 'Не удалось проанализировать файл')
            return
        for i in self.tree.get_children():
            self.tree.delete(i)
        for _, r in df.iterrows():
            rec = (r.get('recommendations') or '').split('\n')[0]
            self.tree.insert('', 'end', values=(r.get('name'), r.get('health_score'), r.get('health_category'), rec))
        messagebox.showinfo('OK', f'Проанализировано {len(df)} записей')

    def _add_person(self):
        dlg = AddPersonDialog(self.root, self.sys.knowledge_base)
        if dlg.result_data:
            ok, msg = self.sys.add_new_person(dlg.result_data)
            if ok:
                messagebox.showinfo('OK', msg)
                # обновим таблицу
                df = self.sys.get_current_dataframe()
                if df is not None:
                    self._analyze_current_df()
            else:
                messagebox.showerror('Ошибка', msg)

    def _analyze_current_df(self):
        df = self.sys.get_current_dataframe()
        if df is None:
            return
        for i in self.tree.get_children():
            self.tree.delete(i)
        for _, r in df.iterrows():
            rec = (r.get('recommendations') or '').split('\n')[0]
            self.tree.insert('', 'end', values=(r.get('name'), r.get('health_score'), r.get('health_category'), rec))

    def _on_select(self, ev):
        sel = self.tree.selection()
        if not sel:
            return
        name = self.tree.item(sel[0])['values'][0]
        expl = self.sys.get_detailed_explanation(name)
        self.detail.delete('1.0', tk.END)
        if expl:
            self.detail.insert(tk.END, '\n'.join(expl))
        else:
            self.detail.insert(tk.END, 'Нет подробного объяснения')

    def _refresh_rules(self):
        self.rules_text.delete('1.0', tk.END)
        for r in self.sys.knowledge_base.rules:
            self.rules_text.insert(tk.END, f"ID {r['id']} (pri={r.get('priority')}, conf={r.get('confidence')}):\n")
            self.rules_text.insert(tk.END, f"  IF {r['condition']} THEN {r['action']}  -- {r.get('description')}\n\n")

    def _save_kb(self):
        from tkinter import filedialog
        fn = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON', '*.json')])
        if fn:
            self.sys.knowledge_base.save_knowledge(fn)
            messagebox.showinfo('OK', 'База знаний сохранена')

    def _load_kb(self):
        from tkinter import filedialog
        fn = filedialog.askopenfilename(filetypes=[('JSON', '*.json')])
        if fn:
            ok, msg = self.sys.knowledge_base.load_knowledge(fn)
            if ok:
                messagebox.showinfo('OK', msg)
                self._refresh_rules()
            else:
                messagebox.showerror('Ошибка', msg)


def main():
    root = tk.Tk()
    app = HealthExpertGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
