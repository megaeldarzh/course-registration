import csv
import re
import tkinter as tk
from dataclasses import dataclass
from tkinter import messagebox, ttk


COURSES = (
    "Основы Python",
    "Разработка приложений в Tkinter",
    "Веб-разработка",
    "Работа с базами данных",
    "Компьютерная графика",
)

STUDY_FORMATS = ("Очное обучение", "Дистанционное обучение", "Смешанный формат")


@dataclass(frozen=True)
class Student:
    full_name: str
    age: int
    phone: str
    email: str
    institution: str
    course: str
    study_format: str
    extras: tuple[str, ...]


def create_student(
    full_name: str,
    age_text: str,
    phone: str,
    email: str,
    institution: str,
    course: str,
    study_format: str,
    extras: tuple[str, ...],
) -> Student:
    values = {
        "Ф. И. О.": full_name,
        "Возраст": age_text,
        "Номер телефона": phone,
        "Электронная почта": email,
        "Учебное заведение": institution,
    }
    empty_fields = [label for label, value in values.items() if not value.strip()]
    if empty_fields:
        raise ValueError("Заполните обязательные поля: " + ", ".join(empty_fields) + ".")

    try:
        age = int(age_text)
    except ValueError as error:
        raise ValueError("Возраст должен быть целым числом.") from error
    if not 14 <= age <= 80:
        raise ValueError("Возраст должен быть в диапазоне от 14 до 80 лет.")
    if not re.fullmatch(r"\+?\d+", phone):
        raise ValueError("Телефон может содержать только цифры и знак «+» в начале.")
    if "@" not in email or "." not in email:
        raise ValueError("Проверьте адрес электронной почты: он должен содержать символы @ и точку.")
    if course not in COURSES:
        raise ValueError("Выберите учебный курс.")
    if study_format not in STUDY_FORMATS:
        raise ValueError("Выберите форму обучения.")

    return Student(
        full_name=full_name.strip(),
        age=age,
        phone=phone,
        email=email,
        institution=institution.strip(),
        course=course,
        study_format=study_format,
        extras=extras,
    )


class CourseRegistrationApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Регистрация на учебные курсы")
        self.root.geometry("1040x760")
        self.root.minsize(700, 580)
        self.root.configure(bg="#f3f6fb")

        self.students: dict[str, Student] = {}
        self.next_student_id = 1
        self.form_vars = {
            "full_name": tk.StringVar(),
            "age": tk.StringVar(),
            "phone": tk.StringVar(),
            "email": tk.StringVar(),
            "institution": tk.StringVar(),
            "course": tk.StringVar(),
            "study_format": tk.StringVar(),
            "search": tk.StringVar(),
        }
        self.extra_vars = {
            "Сертификат": tk.BooleanVar(),
            "Доступ к видеозаписям": tk.BooleanVar(),
            "Дополнительные практические занятия": tk.BooleanVar(),
        }

        self._configure_styles()
        self._build_interface()
        self.form_vars["search"].trace_add("write", self._filter_students)

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background="#f3f6fb")
        style.configure("TLabelframe", background="#ffffff", bordercolor="#dce3ed")
        style.configure(
            "TLabelframe.Label",
            background="#ffffff",
            foreground="#23334d",
            font=("Segoe UI", 10, "bold"),
        )
        style.configure("TLabel", background="#ffffff", foreground="#34445c", font=("Segoe UI", 9))
        style.configure("TEntry", padding=6)
        style.configure("TCombobox", padding=5)
        style.configure("TRadiobutton", background="#ffffff", foreground="#34445c")
        style.configure("TCheckbutton", background="#ffffff", foreground="#34445c")
        style.configure(
            "Treeview",
            background="#ffffff",
            fieldbackground="#ffffff",
            foreground="#23334d",
            rowheight=27,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Treeview.Heading",
            background="#e8eef7",
            foreground="#23334d",
            font=("Segoe UI", 9, "bold"),
            padding=7,
        )
        style.map("Treeview", background=[("selected", "#cfe0fb")], foreground=[("selected", "#172b4d")])
        style.configure("Accent.TButton", font=("Segoe UI", 9, "bold"), padding=(12, 8))
        style.configure("TButton", font=("Segoe UI", 9), padding=(10, 7))

    def _build_interface(self) -> None:
        container = ttk.Frame(self.root, padding=(18, 14))
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(3, weight=1)

        heading = tk.Label(
            container,
            text="Регистрация на учебные курсы",
            bg="#f3f6fb",
            fg="#1c2f4d",
            font=("Segoe UI", 19, "bold"),
            anchor="w",
        )
        heading.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        form = ttk.LabelFrame(container, text="Данные студента и параметры обучения", padding=12)
        form.grid(row=1, column=0, sticky="ew")
        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)

        personal = ttk.Frame(form)
        personal.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        personal.columnconfigure(1, weight=1)
        fields = (
            ("Фамилия, имя, отчество", "full_name"),
            ("Возраст", "age"),
            ("Номер телефона", "phone"),
            ("Электронная почта", "email"),
            ("Учебное заведение", "institution"),
        )
        for row, (label, key) in enumerate(fields):
            ttk.Label(personal, text=label).grid(row=row, column=0, sticky="w", padx=(0, 10), pady=5)
            entry = ttk.Entry(personal, textvariable=self.form_vars[key])
            entry.grid(row=row, column=1, sticky="ew", pady=5)

        options = ttk.Frame(form)
        options.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        options.columnconfigure(0, weight=1)
        ttk.Label(options, text="Учебный курс").grid(row=0, column=0, sticky="w", pady=(2, 4))
        course_box = ttk.Combobox(
            options,
            textvariable=self.form_vars["course"],
            values=COURSES,
            state="readonly",
        )
        course_box.grid(row=1, column=0, sticky="ew", pady=(0, 9))

        ttk.Label(options, text="Форма обучения").grid(row=2, column=0, sticky="w", pady=(0, 3))
        format_frame = ttk.Frame(options)
        format_frame.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        for row, study_format in enumerate(STUDY_FORMATS):
            ttk.Radiobutton(
                format_frame,
                text=study_format,
                value=study_format,
                variable=self.form_vars["study_format"],
            ).grid(row=row, column=0, sticky="w", pady=1)

        ttk.Label(options, text="Дополнительные возможности").grid(
            row=4, column=0, sticky="w", pady=(1, 3)
        )
        extras_frame = ttk.Frame(options)
        extras_frame.grid(row=5, column=0, sticky="ew")
        for row, (label, variable) in enumerate(self.extra_vars.items()):
            ttk.Checkbutton(extras_frame, text=label, variable=variable).grid(
                row=row, column=0, sticky="w", pady=1
            )

        register_button = ttk.Button(
            form,
            text="Зарегистрироваться",
            style="Accent.TButton",
            command=self.register_student,
        )
        register_button.grid(row=1, column=0, columnspan=2, sticky="e", pady=(10, 0))

        search_frame = ttk.Frame(container)
        search_frame.grid(row=2, column=0, sticky="ew", pady=(13, 7))
        search_frame.columnconfigure(1, weight=1)
        ttk.Label(search_frame, text="Поиск по Ф. И. О. или курсу:").grid(
            row=0, column=0, sticky="w", padx=(0, 9)
        )
        ttk.Entry(search_frame, textvariable=self.form_vars["search"]).grid(
            row=0, column=1, sticky="ew"
        )

        table_frame = ttk.Frame(container)
        table_frame.grid(row=3, column=0, sticky="nsew")
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        columns = ("full_name", "age", "course", "study_format", "phone")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")
        headings = {
            "full_name": "Ф. И. О.",
            "age": "Возраст",
            "course": "Курс",
            "study_format": "Форма обучения",
            "phone": "Телефон",
        }
        widths = {"full_name": 190, "age": 70, "course": 245, "study_format": 190, "phone": 145}
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], minwidth=60, anchor="w")
        self.tree.column("age", anchor="center", stretch=False)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<Double-1>", lambda _event: self.show_details())

        buttons = ttk.Frame(container)
        buttons.grid(row=4, column=0, sticky="ew", pady=(10, 0))
        button_specs = (
            ("Очистить форму", self.clear_form),
            ("Удалить выбранную запись", self.delete_student),
            ("Показать подробности", self.show_details),
            ("Сохранить в файл", self.save_students),
            ("Закрыть программу", self.root.destroy),
        )
        for index, (text, command) in enumerate(button_specs):
            buttons.columnconfigure(index, weight=1)
            ttk.Button(buttons, text=text, command=command).grid(
                row=0, column=index, sticky="ew", padx=(0 if index == 0 else 5, 0)
            )

    def register_student(self) -> None:
        try:
            student = create_student(
                full_name=self.form_vars["full_name"].get(),
                age_text=self.form_vars["age"].get().strip(),
                phone=self.form_vars["phone"].get().strip(),
                email=self.form_vars["email"].get().strip(),
                institution=self.form_vars["institution"].get(),
                course=self.form_vars["course"].get(),
                study_format=self.form_vars["study_format"].get(),
                extras=tuple(label for label, var in self.extra_vars.items() if var.get()),
            )
        except ValueError as error:
            messagebox.showerror("Ошибка ввода", str(error), parent=self.root)
            return

        student_id = str(self.next_student_id)
        self.next_student_id += 1
        self.students[student_id] = student
        self._filter_students()
        messagebox.showinfo(
            "Регистрация завершена",
            f"Студент {student.full_name} успешно зарегистрирован на курс «{student.course}».",
            parent=self.root,
        )

    def _filter_students(self, *_args: object) -> None:
        query = self.form_vars["search"].get().strip().casefold()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for student_id, student in self.students.items():
            if query and query not in student.full_name.casefold() and query not in student.course.casefold():
                continue
            self.tree.insert(
                "",
                "end",
                iid=student_id,
                values=(
                    student.full_name,
                    student.age,
                    student.course,
                    student.study_format,
                    student.phone,
                ),
            )

    def clear_form(self) -> None:
        for variable in self.form_vars.values():
            variable.set("")
        for variable in self.extra_vars.values():
            variable.set(False)

    def _selected_student(self) -> tuple[str, Student] | None:
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(
                "Запись не выбрана", "Сначала выберите запись в таблице.", parent=self.root
            )
            return None
        student_id = selection[0]
        student = self.students.get(student_id)
        if student is None:
            messagebox.showerror("Ошибка", "Выбранная запись не найдена.", parent=self.root)
            return None
        return student_id, student

    def delete_student(self) -> None:
        selected = self._selected_student()
        if selected is None:
            return
        student_id, student = selected
        confirmed = messagebox.askyesno(
            "Подтверждение удаления",
            f"Удалить запись студента «{student.full_name}»?",
            parent=self.root,
        )
        if confirmed:
            del self.students[student_id]
            self._filter_students()

    def show_details(self) -> None:
        selected = self._selected_student()
        if selected is None:
            return
        _, student = selected
        extras = ", ".join(student.extras) if student.extras else "Не выбраны"
        details = (
            f"Ф. И. О.: {student.full_name}\n"
            f"Возраст: {student.age}\n"
            f"Телефон: {student.phone}\n"
            f"Электронная почта: {student.email}\n"
            f"Учебное заведение: {student.institution}\n"
            f"Курс: {student.course}\n"
            f"Форма обучения: {student.study_format}\n"
            f"Дополнительные возможности: {extras}"
        )
        messagebox.showinfo("Подробности регистрации", details, parent=self.root)

    def save_students(self) -> None:
        if not self.students:
            messagebox.showwarning(
                "Нет данных", "Список зарегистрированных студентов пуст.", parent=self.root
            )
            return
        from tkinter import filedialog

        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Сохранить список студентов",
            defaultextension=".csv",
            filetypes=(("CSV-файл", "*.csv"), ("Все файлы", "*.*")),
            initialfile="students.csv",
        )
        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file, delimiter=";")
                writer.writerow(
                    (
                        "Ф. И. О.",
                        "Возраст",
                        "Телефон",
                        "Электронная почта",
                        "Учебное заведение",
                        "Курс",
                        "Форма обучения",
                        "Дополнительные возможности",
                    )
                )
                for student in self.students.values():
                    writer.writerow(
                        (
                            student.full_name,
                            student.age,
                            student.phone,
                            student.email,
                            student.institution,
                            student.course,
                            student.study_format,
                            ", ".join(student.extras) if student.extras else "Не выбраны",
                        )
                    )
        except OSError as error:
            messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить файл:\n{error}", parent=self.root)
            return

        messagebox.showinfo("Сохранение завершено", "Данные успешно сохранены в CSV-файл.", parent=self.root)


def main() -> None:
    root = tk.Tk()
    CourseRegistrationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
