import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os

# --- 1. Данные ---
QUOTES_DATA = [
    {"text": "Две вещи бесконечны: вселенная и человеческая глупость.", "author": "Альберт Эйнштейн",
     "theme": "Глупость"},
    {"text": "Будь собой; все остальные уже заняты.", "author": "Оскар Уайльд", "theme": "Личность"},
    {"text": "Такова жизнь. Если ты не можешь быть сахаром, будь солью.", "author": "Антуан де Сент-Экзюпери",
     "theme": "Жизнь"},
    {"text": "Зорко одно лишь сердце.", "author": "Антуан де Сент-Экзюпери", "theme": "Любовь"},
    {"text": "Единственный способ делать великие дела — любить то, что ты делаешь.", "author": "Стив Джобс",
     "theme": "Мотивация"},
]

HISTORY_FILE = "history.json"


class QuoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Генератор случайных цитат")
        self.root.geometry("700x500")
        self.root.resizable(False, False)

        # Загружаем историю
        self.history = self.load_history()

        # --- 2. Создание виджетов ---
        self.create_widgets()
        self.update_history_display()

    def create_widgets(self):
        # --- Фрейм для генерации ---
        frame_gen = tk.LabelFrame(self.root, text="Сгенерировать цитату", padx=10, pady=10)
        frame_gen.pack(pady=10, padx=10, fill="x")

        tk.Button(frame_gen, text="Сгенерировать", bg="#4CAF50", fg="white", command=self.generate_quote).pack()

        # --- Фрейм для добавления ---
        frame_add = tk.LabelFrame(self.root, text="Добавить свою цитату", padx=10, pady=10)
        frame_add.pack(pady=10, padx=10, fill="x")

        tk.Label(frame_add, text="Текст:").grid(row=0, column=0, sticky="w")
        self.new_text = tk.Entry(frame_add, width=40)
        self.new_text.grid(row=0, column=1, padx=5)

        tk.Label(frame_add, text="Автор:").grid(row=1, column=0, sticky="w")
        self.new_author = tk.Entry(frame_add, width=40)
        self.new_author.grid(row=1, column=1, padx=5)

        tk.Label(frame_add, text="Тема:").grid(row=2, column=0, sticky="w")
        self.new_theme = tk.Entry(frame_add, width=40)
        self.new_theme.grid(row=2, column=1, padx=5)

        tk.Button(frame_add, text="Добавить в базу", bg="#2196F3", fg="white", command=self.add_quote).grid(row=3,
                                                                                                            column=0,
                                                                                                            columnspan=2,
                                                                                                            pady=5)

        # --- Фрейм для истории и фильтров ---
        frame_main = tk.Frame(self.root)
        frame_main.pack(pady=10, padx=10, fill="both", expand=True)

        # Фильтры
        filter_frame = tk.Frame(frame_main)
        filter_frame.pack(fill="x")

        tk.Label(filter_frame, text="Фильтр по автору:").pack(side="left")
        self.filter_author_var = tk.StringVar()
        ttk.Combobox(filter_frame, textvariable=self.filter_author_var,
                     values=self.get_unique_values("author"),
                     state="readonly").pack(side="left", padx=5)

        tk.Label(filter_frame, text="Тема:").pack(side="left")
        self.filter_theme_var = tk.StringVar()
        ttk.Combobox(filter_frame, textvariable=self.filter_theme_var,
                     values=self.get_unique_values("theme"),
                     state="readonly").pack(side="left", padx=5)

        tk.Button(filter_frame, text="Применить фильтр", command=self.apply_filter).pack(side="right")

        # История (Listbox с полосой прокрутки)
        history_frame = tk.Frame(frame_main)
        history_frame.pack(fill="both", expand=True)

        self.history_listbox = tk.Listbox(history_frame, width=85, height=15, font=("Arial", 10))

        scrollbar = tk.Scrollbar(history_frame, command=self.history_listbox.yview)

        self.history_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.history_listbox.config(yscrollcommand=scrollbar.set)

    # --- 3. Логика приложения ---

    def generate_quote(self):
        """Генерирует случайную цитату и добавляет её в историю."""
        if not QUOTES_DATA:
            messagebox.showwarning("База пуста", "В базе нет ни одной цитаты.")
            return

        quote = random.choice(QUOTES_DATA)

        # Добавляем в историю (если ещё нет)
        if quote not in self.history:
            self.history.append(quote)
            self.save_history()
            self.update_history_display()

    def add_quote(self):
        """Добавляет новую цитату от пользователя в базу данных."""
        text = self.new_text.get().strip()
        author = self.new_author.get().strip()
        theme = self.new_theme.get().strip()

        if not text or not author or not theme:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
            return

        new_quote = {"text": text, "author": author, "theme": theme}

        # Добавляем в базу и в историю (если ещё нет)
        if new_quote not in QUOTES_DATA:
            QUOTES_DATA.append(new_quote)
            if new_quote not in self.history:
                self.history.append(new_quote)
                self.save_history()
                self.update_history_display()
                messagebox.showinfo("Успех", "Цитата добавлена!")

            # Обновляем фильтры
            self.update_filters()

            # Очищаем поля
            self.clear_add_fields()

    def clear_add_fields(self):
        """Очищает поля ввода для новой цитаты."""
        self.new_text.delete(0, tk.END)
        self.new_author.delete(0, tk.END)
        self.new_theme.delete(0, tk.END)

    def get_unique_values(self, key):
        """Возвращает отсортированный список уникальных значений (авторов или тем)."""
        values = set()
        for quote in QUOTES_DATA + self.history:
            values.add(quote[key])
        return sorted(values)

    def update_filters(self):
        """Обновляет выпадающие списки фильтров."""
        authors = self.get_unique_values("author")
        themes = self.get_unique_values("theme")

        combobox_author = self.filter_author_var.widget
        combobox_theme = self.filter_theme_var.widget

        combobox_author['values'] = authors
        combobox_theme['values'] = themes

    def apply_filter(self):
        """Применяет фильтр по автору и/или теме."""
        author_filter = self.filter_author_var.get()
        theme_filter = self.filter_theme_var.get()

        filtered_history = []

        for quote in self.history:
            match_author = (author_filter == "") or (quote["author"] == author_filter)
            match_theme = (theme_filter == "") or (quote["theme"] == theme_filter)

            if match_author and match_theme:
                filtered_history.append(quote)

        self.display_history(filtered_history)

    # --- 4. Работа с историей (JSON) ---

    def load_history(self):
        """Загружает историю из файла JSON."""
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Ошибка при загрузке истории: {e}")
                return []
        return []

    def save_history(self):
        """Сохраняет историю в файл JSON."""
        try:
            with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Ошибка при сохранении истории: {e}")
            messagebox.showerror("Ошибка", "Не удалось сохранить историю.")

    # --- 5. Отображение данных ---

    def update_history_display(self):
        """Обновляет отображение всей истории."""
        self.display_history(self.history)

    def display_history(self, history_list):
        """Отображает переданный список истории в Listbox."""
        self.history_listbox.delete(0, tk.END)

        if not history_list:
            self.history_listbox.insert(tk.END, "История пуста.")
            return

        for i, quote in enumerate(history_list):
            display_text = f"{i + 1}. \"{quote['text']}\" — {quote['author']} [Тема: {quote['theme']}]"
            self.history_listbox.insert(tk.END, display_text)


if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    root.mainloop()