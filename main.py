import sys
# Видаляємо поточну директорію зі шляху пошуку ТІЛЬКИ для імпорту вбудованого csv
current_dir = sys.path.pop(0) if sys.path and sys.path[0] == '' or sys.path[0] == '.' or 'програмування 7' in sys.path[0] else None

import csv # Тепер Python стовідсотково завантажить вбудовану бібліотеку!

# Повертаємо шлях назад, щоб інші імпорти не зламалися
if current_dir: sys.path.insert(0, current_dir)

import pickle 
from enum import Enum 
from dataclasses import dataclass 
from typing import List, Union

# === Етап 1: Перелічуваний тип (Enum) та Моделювання даних (Dataclass) ===    

class TechStack(Enum):    
    PYTHON = "Python"    
    JAVASCRIPT = "JavaScript"    
    C_SHARP = "C#"    
    C_PLUS_PLUS = "C++"    


@dataclass    
class SystemConfig:    
    """Моделювання даних (dataclass) для зберігання конфігурації системи."""    
    currency: str = "UAH"    
    tax_rate: float = 0.05  # 5% податку для ФОП    
    version: str = "1.2"    


# === Етап 2: Ієрархія класів, Інкапсуляція та Магічні методи ===    

class Project:    
    """Базовий клас фріланс-проєкту з інкапсуляцією та валідацією."""    
    def __init__(self, name: str, tech_stack: TechStack):    
        self.name = name  # Автоматично викликає сетер для валідації    
        self.tech_stack = tech_stack    

    @property    
    def name(self) -> str:    
        return self._name    

    @name.setter    
    def name(self, value: str):    
        if not value or not value.strip():    
            raise ValueError("Назва проєкту не може бути порожньою!")    
        self._name = value.strip()    

    def get_revenue(self) -> float:    
        """Повертає прибутковість проєкту (поліморфний метод)."""    
        return 0.0    

    # Магічні методи порівняння (за прибутковістю для автоматичного СОРТУВАННЯ)    
    def __lt__(self, other):    
        if not isinstance(other, Project):    
            return NotImplemented    
        return self.get_revenue() < other.get_revenue()    

    def __gt__(self, other):    
        if not isinstance(other, Project):    
            return NotImplemented    
        return self.get_revenue() > other.get_revenue()    

    def __eq__(self, other):    
        if not isinstance(other, Project):    
            return NotImplemented    
        return (self._name == other._name and    
                self.tech_stack == other.tech_stack and    
                self.get_revenue() == other.get_revenue())    

    def __str__(self) -> str:    
        return f"Проєкт: '{self._name}' | Стек: {self.tech_stack.value} | Прибуток: {self.get_revenue()}"    

    def __repr__(self) -> str:    
        return f"{self.__class__.__name__}(name={self._name!r}, tech_stack={self.tech_stack})"    


class HourlyProject(Project):    
    """Проєкт з погодинною оплатою (Наслідування та Інкапсуляція)."""    
    def __init__(self, name: str, tech_stack: TechStack, hourly_rate: float, hours_worked: float):    
        super().__init__(name, tech_stack)    
        self.hourly_rate = hourly_rate  # Виклик сетера    
        self.hours_worked = hours_worked  # Виклик сетера    

    @property    
    def hourly_rate(self) -> float:    
        return self._hourly_rate    

    @hourly_rate.setter    
    def hourly_rate(self, value: float):    
        if value <= 0:    
            raise ValueError("Рейт (погодинна ставка) має бути більшим за 0!")    
        self._hourly_rate = value    

    @property    
    def hours_worked(self) -> float:    
        return self._hours_worked    

    @hours_worked.setter    
    def hours_worked(self, value: float):    
        if value < 0:    
            raise ValueError("Кількість відпрацьованих годин не може бути від'ємною!")    
        self._hours_worked = value    

    def get_revenue(self) -> float:    
        """Перевизначення методу розрахунку фінансів (Поліморфізм)."""    
        rate = getattr(self, '_hourly_rate', getattr(self, 'hourly_rate', 0.0))    
        hours = getattr(self, '_hours_worked', getattr(self, 'hours_worked', 0.0))    
        return round(rate * hours, 2)    

    def __str__(self) -> str:    
        rate = getattr(self, '_hourly_rate', getattr(self, 'hourly_rate', 0.0))    
        hours = getattr(self, '_hours_worked', getattr(self, 'hours_worked', 0.0))    
        return super().__str__() + f" (Погодинний: {rate}/год, відпрацьовано {hours} год)"    


class FixedPriceProject(Project):    
    """Проєкт з фіксованою ціною (Наслідування та Інкапсуляція)."""    
    def __init__(self, name: str, tech_stack: TechStack, budget: float):    
        super().__init__(name, tech_stack)    
        self.budget = budget  # Виклик сетера    

    @property    
    def budget(self) -> float:    
        return self._budget    

    @budget.setter    
    def budget(self, value: float):    
        if value <= 0:    
            raise ValueError("Бюджет проєкту має бути більшим за 0!")    
        self._budget = value    

    def get_revenue(self) -> float:    
        """Перевизначення методу розрахунку фінансів (Поліморфізм)."""    
        return round(getattr(self, '_budget', getattr(self, 'budget', 0.0)), 2)    

    def __str__(self) -> str:    
        return super().__str__() + " (Фіксований бюджет)"    


# === Етап 3: Кастомний Ітератор та Контекстный Менеджер ===    

class ActiveProjectsIterator:    
    """Кастомний ітератор для ФІЛЬТРАЦІЇ (обхід лише активних проєктів з прибутком > 0)."""    
    def __init__(self, projects: List[Project]):    
        self._filtered_projects = [p for p in projects if p.get_revenue() > 0]    
        self._index = 0    

    def __iter__(self):    
        return self    

    def __next__(self):    
        if self._index < len(self._filtered_projects):    
            project = self._filtered_projects[self._index]    
            self._index += 1    
            return project    
        raise StopIteration    


class ProjectBudgetTransaction:    
    """    
    Контекстний менеджер для транзакційного РЕДАГУВАННЯ фінансів проєкту.    
    Якщо під час зміни даних стається помилка, виконується автоматичний відкат (rollback).    
    """    
    def __init__(self, project: Project):    
        self.project = project    

    def __enter__(self):    
        # Зберігаємо резервну копію стану перед модифікацією    
        if isinstance(self.project, HourlyProject):    
            self.old_state = (self.project.hourly_rate, self.project.hours_worked)    
        elif isinstance(self.project, FixedPriceProject):    
            self.old_state = self.project.budget    
        return self.project    

    def __exit__(self, exc_type, exc_val, exc_tb):    
        if exc_type is not None:    
            # Сетер згенерував помилку -> скасовуємо зміни    
            print(f"\n [Transaction Rollback] Редагування скасовано через помилку: {exc_val}")    
            if isinstance(self.project, HourlyProject):    
                self.project.hourly_rate, self.project.hours_worked = self.old_state    
            elif isinstance(self.project, FixedPriceProject):    
                self.project.budget = self.old_state    
            return True  # Перехоплюємо виняток, щоб CLI продовжив роботу    
        print(" [Transaction Success] Зміни до проєкту успішно застосовані в межах контексту 'with'!")    
        return False    


# === Етап 4: Клас-Менеджер (Композиція, Агрегація, Пошук, Сортування) ===    

class FreelanceDashboard:    
    """Клас-менеджер для управління колекцією проєктів."""    
    def __init__(self, config: SystemConfig):    
        self._projects: List[Project] = []  # Композиція    
        self.config = config  # Агрегація конфігурації    

    def add_project(self, project: Project):    
        self._projects.append(project)    
        print(f" [Success] Проєкт '{project.name}' успішно додано до системи!")    

    # Магичний метод __getitem__ для ПОШУКУ за індексом або назвою    
    def __getitem__(self, item: Union[int, str]) -> Project:    
        if isinstance(item, int):    
            if 0 <= item < len(self._projects):    
                return self._projects[item]    
            raise IndexError("Проєкту з таким ID не існує в системі!")    
        elif isinstance(item, str):    
            for project in self._projects:    
                if project.name.lower() == item.lower():    
                    return project    
            raise KeyError(f"Проєкт з назвою '{item}' не знайдено.")    
        raise TypeError("Критерій пошуку має бути цілим числом або назвою!")    

    def __len__(self):    
        return len(self._projects)    

    def display_all_projects(self):    
        if not self._projects:    
            print(" [Info] Дашборд порожній. Немає зареєстрованих проєктів.")    
            return    
        print("\n--- Список усіх фріланс-проєктів ---")    
        for idx, project in enumerate(self._projects):    
            clean_revenue = project.get_revenue() * (1 - self.config.tax_rate)    
            print(f" ID {idx}: {project} (Чистими мінус податок {self.config.tax_rate*100}%: "    
                  f"{round(clean_revenue, 2)} {self.config.currency})")    

    def display_only_profitable_projects(self):    
        """Вимога ТЗ: ФІЛЬТРАЦІЯ (через власну реалізацію кастомного ітератора)."""    
        print("\n--- ФІЛЬТРАЦІЯ: Лише комерційно успішні проєкти (Прибуток > 0) ---")    
        iterator = ActiveProjectsIterator(self._projects)    
        count = 0    
        for project in iterator:    
            count += 1    
            print(f" {count}. {project.name} -> {project.get_revenue()} {self.config.currency}")    
        if count == 0:    
            print(" Фільтр порожній. Немає проєктів з позитивним балансом.")    

    def display_sorted_projects(self):    
        """Вимога ТЗ: СОРТУВАННЯ (завдяки магічним методам об'єктів __lt__ та __gt__)."""    
        if not self._projects:    
            print(" [Info] Немає даних для сортування.")    
            return    
        # Автоматично сортує об'єкти на основі перевизначеного методу __lt__    
        sorted_list = sorted(self._projects, reverse=True)    
        print("\n--- СОРТУВАННЯ: Проєкти за спаданням рівня прибутку ---")    
        for idx, project in enumerate(sorted_list, start=1):    
            print(f" {idx}. '{project.name}' -> Прибуток: {project.get_revenue()} {self.config.currency}")    

    def search_project_by_name(self, name: str):    
        """Вимога ТЗ: ПОШУК (через використання магічного методу __getitem__)."""    
        try:    
            project = self[name]  # Виклик магічного методу пошуку за назвою    
            print(f"\n [Результат пошуку]: Знайдено об'єкт: {project}")    
            print(f" Технічна інспекція (repr): {repr(project)}")    
        except KeyError as e:    
            print(f"\n [Помилка пошуку]: {e}")    

    def compare_top_projects(self):    
        if len(self._projects) < 2:    
            print(" [Info] Для порівняння необхідно мати принаймні 2 проєкти.")    
            return    
        print("\n--- Порівняння перших двох проєктів ---")    
        p1 = self._projects[0]    
        p2 = self._projects[1]    
        if p1 > p2:    
            print(f"Результат: '{p1.name}' прибутковіший за '{p2.name}'")    
        elif p1 < p2:    
            print(f"Результат: '{p2.name}' прибутковіший за '{p1.name}'")    
        else:    
            print("Результат: Обидва проєкти приносять ідентичний дохід.")    

    def save_to_pickle(self, filename="dashboard_state.pkl"):    
        with open(filename, "wb") as f:    
            pickle.dump(self._projects, f)    
        print(f" [System] Стан системи успішно збережено у бінарний файл '{filename}'.")    

    def load_from_pickle(self, filename="dashboard_state.pkl"):    
        try:    
            with open(filename, "rb") as f:    
                self._projects = pickle.load(f)    
            print(f" [System] Попередній стан системи успішно відновлено з '{filename}'.")    
        except FileNotFoundError:    
            print(" [System] Файл збереження не знайдено. Ініційовано порожній дашборд.")    
        except Exception:    
            print(" [System] Файл збереження пошкоджено або застарів. Ініційовано порожній дашборд.")    
            self._projects = []    

    def export_invoices_to_csv(self, filename="invoices_report.csv"):    
        if not self._projects:    
            print(" [Warning] Немає даних для генерації звіту.")    
            return    
        with open(filename, mode="w", encoding="utf-8", newline="") as f:    
            writer = csv.writer(f)    
            writer.writerow(["Назва проєкту", "Технологічний стек", "Фінальний прибуток", "Валюта"])    
            for project in self._projects:    
                writer.writerow([project.name, project.tech_stack.value, project.get_revenue(), self.config.currency])    
        print(f" [System] Експорт завершено! Фінансовий звіт збережено у '{filename}'.")    


# === Етап 5: Головне меню та Життєвий цикл CLI ===    

def show_menu():    
    print("\n" + "=" * 55)    
    print(" ГОЛОВНЕ МЕНЮ FREELANCE DASHBOARD v1.2")    
    print("=" * 55)    
    print("1. Показати всі проєкти")    
    print("2. ФІЛЬТРАЦІЯ: Показати лише активні проєкти")    
    print("3. СОРТУВАННЯ: Проєкти за спаданням прибутку")    
    print("4. ПОШУК: Знайти конкретний проєкт за назвою")    
    print("5. РЕДАГУВАННЯ: Змінити фінанси проєкту (через 'with')")    
    print("6. Додати новий проєкт у систему")    
    print("7. Порівняти перші два проєкти між собою")    
    print("8. Зберегти стан системи вручну (Pickle)")    
    print("9. Експортувати аналітичний звіт у CSV")    
    print("0. Безпечний вихід із програми (з автозбереженням)")    
    print("=" * 55)    


if __name__ == "__main__":    
    # Створюємо агреговану конфігурацію (вказано гривню)    
    config = SystemConfig(currency="UAH", tax_rate=0.05)    
    dashboard = FreelanceDashboard(config)    
    dashboard.load_from_pickle()    
    print(f"\nЛаскаво просимо до Freelance Project Manager! Поточна версія: {config.version}")    
    while True:    
        show_menu()    
        try:    
            choice = input("Оберіть номер дії: ").strip()    
            match choice:    
                case "1":    
                    dashboard.display_all_projects()    
                case "2":    
                    dashboard.display_only_profitable_projects()    
                case "3":    
                    dashboard.display_sorted_projects()    
                case "4":    
                    name_to_search = input("Введіть точну назву проєкту для пошуку: ").strip()    
                    dashboard.search_project_by_name(name_to_search)    
                case "5":    
                    if len(dashboard) == 0:    
                        print(" [Info] На дашборді немає об'єктів для модифікації.")    
                        continue    
                    dashboard.display_all_projects()    
                    proj_id = int(input("\nВведіть числовий ID (індекс) проєкту для редагування: "))    
                    # Пошук об'єкта перед редагуванням за допомогою магічного методу    
                    selected_project = dashboard[proj_id]    
                    print(f" Обрано для безпечного редагування: {repr(selected_project)}")    
                    # Редагування даних за допомогою менеджера контексту `with`    
                    with ProjectBudgetTransaction(selected_project) as proj:    
                        if isinstance(proj, HourlyProject):    
                            print(f"Поточний стан -> Ставка: {proj.hourly_rate}, Години: {proj.hours_worked}")    
                            proj.hourly_rate = float(input("Введіть нову ставку (введіть <= 0 для тестування відкату): "))    
                            proj.hours_worked = float(input("Введіть нову кількість годин: "))    
                        elif isinstance(proj, FixedPriceProject):    
                            print(f"Поточний стан -> Бюджет: {proj.budget}")    
                            proj.budget = float(input("Введіть новий фіксований бюджет (введіть <= 0 для тестування відкату): "))    
                case "6":    
                    print("\n--- Створення нової бізнес-сутності ---")    
                    name = input("Введіть назву проєкту: ")    
                    print("Оберіть доступний технологічний стек:")    
                    for idx, tech in enumerate(TechStack, start=1):    
                        print(f" {idx}. {tech.value}")    
                    tech_choice = int(input("Ваш вибір (номер рядка): "))    
                    selected_tech = list(TechStack)[tech_choice - 1]    
                    print("Оберіть комерційну модель оплати:\n 1. Погодинний рейт (Hourly)\n 2. Фіксована сума (Fixed Price)")    
                    type_choice = input("Ваш вибір: ").strip()    
                    if type_choice == "1":    
                        rate = float(input("Введіть годинну ставку (грн/год): "))    
                        hours = float(input("Введіть кількість відпрацьованих годин: "))    
                        project = HourlyProject(name, selected_tech, rate, hours)    
                    elif type_choice == "2":    
                        budget = float(input("Введіть фіксований кошторис проєкту (грн): "))    
                        project = FixedPriceProject(name, selected_tech, budget)    
                    else:    
                        raise ValueError("Обрано неіснуючий тип комерційної моделі!")    
                    dashboard.add_project(project)    
                case "7":    
                    dashboard.compare_top_projects()    
                case "8":    
                    dashboard.save_to_pickle()    
                case "9":    
                    dashboard.export_invoices_to_csv()    
                case "0":    
                    print("\nІніційовано закриття програми. Виконується фінальне автозбереження...")    
                    dashboard.save_to_pickle()    
                    print("Всі зміни записано. Дякуємо за використання системи! Бувай!")    
                    sys.exit(0)    
                case _:    
                    print(" [Warning] Помилкова команда! Будь ласка, вкажіть число від 0 до 9.")    
        except (ValueError, IndexError, KeyError, TypeError) as e:    
            print(f"\n [Помилка бізнес-логіки / введення]: {e}")    
            print("Стан системи збережено. Спробуйте виконати операцію з коректними даними.")    
        except Exception as e:    
            print(f"\n [Глобальний критичний збій інтерфейсу]: {e}")