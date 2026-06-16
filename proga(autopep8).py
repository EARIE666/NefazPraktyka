import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os


def get_data_path():
    appdata = os.path.join(
        os.environ.get(
            'APPDATA',
            os.path.expanduser('~')),
        'NEFAZ')
    if not os.path.exists(appdata):
        os.makedirs(appdata)
    return os.path.join(appdata, 'transport_requests.json')


DATA_FILE = get_data_path()

DEMO_DATA = [{"id": 1,
              "department": "ОИиКТ",
              "transport": "Автобус",
              "route": "Цех №1 - Склад ГП",
              "date": "15.06.2025",
              "description": "Доставка сотрудников на совещание",
              "status": "Выполнена",
              "created": "2025-06-14 09:00:00"},
             {"id": 2,
              "department": "Сборочный цех",
              "transport": "Самосвал",
              "route": "Карьер - Производство",
              "date": "16.06.2025",
              "description": "Перевозка материалов для сборки",
              "status": "В обработке",
              "created": "2025-06-14 10:30:00"},
             {"id": 3,
              "department": "Логистика",
              "transport": "Электробус",
              "route": "Завод - Городской маршрут",
              "date": "17.06.2025",
              "description": "Тестирование нового электробуса",
              "status": "Новая",
              "created": "2025-06-14 11:45:00"}]


class TransportRequestApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Модуль управления заявками на транспорт | ПАО НЕФАЗ")
        self.root.geometry("900x580")
        self.requests = self.load_data()
        self.create_widgets()
        self.refresh_table()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except BaseException:
                return []
        return []

    def save_data(self):
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.requests, f, ensure_ascii=False, indent=2)

    def create_widgets(self):
        tk.Label(
            self.root,
            text="ПАО «НЕФАЗ» - Модуль управления заявками на транспорт",
            font=(
                "Arial",
                14,
                "bold"),
            fg="#003366").pack(
            pady=10)

        input_frame = tk.LabelFrame(
            self.root, text="Новая заявка", padx=10, pady=10)
        input_frame.pack(fill="x", padx=20, pady=5)

        tk.Label(
            input_frame,
            text="Отдел:").grid(
            row=0,
            column=0,
            sticky="e",
            pady=3)
        self.department_var = tk.StringVar()
        ttk.Combobox(
            input_frame,
            textvariable=self.department_var,
            values=[
                "Сборочный цех",
                "Цех окраски",
                "Склад",
                "ОИиКТ",
                "Логистика",
                "ОТК",
                "Отдел сбыта"],
            width=25).grid(
            row=0,
            column=1,
            pady=3,
            padx=5)

        tk.Label(
            input_frame,
            text="Тип транспорта:").grid(
            row=0,
            column=2,
            sticky="e",
            pady=3)
        self.transport_var = tk.StringVar()
        ttk.Combobox(
            input_frame,
            textvariable=self.transport_var,
            values=[
                "Автобус",
                "Самосвал",
                "Электробус",
                "Грузовик КАМАЗ",
                "Спецтехника",
                "Автовоз"],
            width=25).grid(
            row=0,
            column=3,
            pady=3,
            padx=5)

        tk.Label(
            input_frame,
            text="Маршрут:").grid(
            row=1,
            column=0,
            sticky="e",
            pady=3)
        self.route_var = tk.StringVar()
        tk.Entry(
            input_frame,
            textvariable=self.route_var,
            width=28).grid(
            row=1,
            column=1,
            pady=3,
            padx=5)

        tk.Label(
            input_frame,
            text="Дата (ДД.ММ.ГГГГ):").grid(
            row=1,
            column=2,
            sticky="e",
            pady=3)
        self.date_var = tk.StringVar()
        tk.Entry(
            input_frame,
            textvariable=self.date_var,
            width=28).grid(
            row=1,
            column=3,
            pady=3,
            padx=5)

        tk.Label(
            input_frame,
            text="Описание:").grid(
            row=2,
            column=0,
            sticky="e",
            pady=3)
        self.desc_var = tk.StringVar()
        tk.Entry(
            input_frame,
            textvariable=self.desc_var,
            width=28).grid(
            row=2,
            column=1,
            pady=3,
            padx=5)

        btn_frame = tk.Frame(input_frame)
        btn_frame.grid(row=3, column=0, columnspan=4, pady=10)
        tk.Button(
            btn_frame,
            text="✅ Добавить заявку",
            command=self.add_request,
            bg="#4CAF50",
            fg="white",
            width=20).pack(
            side="left",
            padx=5)
        tk.Button(
            btn_frame,
            text="🔄 Сменить статус",
            command=self.change_status,
            bg="#FF9800",
            fg="white",
            width=20).pack(
            side="left",
            padx=5)
        tk.Button(
            btn_frame,
            text="❌ Удалить выбранную",
            command=self.delete_request,
            bg="#f44336",
            fg="white",
            width=20).pack(
            side="left",
            padx=5)
        tk.Button(
            btn_frame,
            text="📊 Статистика",
            command=self.show_stats,
            bg="#2196F3",
            fg="white",
            width=20).pack(
            side="left",
            padx=5)

        table_frame = tk.LabelFrame(
            self.root, text="Список заявок", padx=10, pady=10)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        columns = (
            "id",
            "department",
            "transport",
            "route",
            "date",
            "description",
            "status")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12)
        self.tree.heading("id", text="№")
        self.tree.heading("department", text="Отдел")
        self.tree.heading("transport", text="Транспорт")
        self.tree.heading("route", text="Маршрут")
        self.tree.heading("date", text="Дата")
        self.tree.heading("description", text="Описание")
        self.tree.heading("status", text="Статус")
        self.tree.column("id", width=40, anchor="center")
        self.tree.column("department", width=130)
        self.tree.column("transport", width=130)
        self.tree.column("route", width=130)
        self.tree.column("date", width=100, anchor="center")
        self.tree.column("description", width=160)
        self.tree.column("status", width=110, anchor="center")

        self.tree.bind("<Double-1>", lambda e: self.change_status())

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure("Новая", background="#E3F2FD")
        self.tree.tag_configure("В обработке", background="#FFF9C4")
        self.tree.tag_configure("Выполнена", background="#C8E6C9")
        self.tree.tag_configure("Отменена", background="#FFCDD2")

        self.status_label = tk.Label(
            self.root,
            text="Готов к работе | ПАО «НЕФАЗ»",
            bd=1,
            relief="sunken",
            anchor="w",
            padx=10)
        self.status_label.pack(side="bottom", fill="x")

    def change_status(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите заявку!")
            return

        item = self.tree.item(selected[0])
        request_id = item['values'][0]
        current_status = item['values'][6]

        request_to_change = None
        for r in self.requests:
            if r['id'] == request_id:
                request_to_change = r
                break

        win = tk.Toplevel(self.root)
        win.title(f"Смена статуса заявки №{request_id}")
        win.geometry("400x350")
        win.resizable(False, False)
        win.grab_set()

        tk.Label(
            win,
            text=f"Заявка №{request_id}",
            font=(
                "Arial",
                11,
                "bold")).pack(
            pady=(
                10,
                5))
        tk.Label(win, text=f"Текущий статус: {current_status}").pack()

        var = tk.StringVar(value=current_status)

        # Рамка с радиокнопками
        radio_frame = tk.Frame(win)
        radio_frame.pack(pady=10)

        for s in ["Новая", "В обработке", "Выполнена", "Отменена"]:
            tk.Radiobutton(
                radio_frame,
                text=s,
                variable=var,
                value=s,
                font=(
                    "Arial",
                    10)).pack(
                anchor="w",
                pady=3)

        def apply():
            request_to_change['status'] = var.get()
            self.save_data()
            self.refresh_table()
            win.destroy()
            self.status_label.config(
                text=f"Статус заявки №{request_id} изменён на «{
                    var.get()}»")

        tk.Button(
            win,
            text="ПРИМЕНИТЬ",
            command=apply,
            bg="#4CAF50",
            fg="white",
            font=(
                "Arial",
                10,
                "bold"),
            width=20,
            height=2).pack(
            pady=15)

    def add_request(self):
        if not all([self.department_var.get(),
                    self.transport_var.get(),
                    self.route_var.get(),
                    self.date_var.get(),
                    self.desc_var.get()]):
            messagebox.showwarning("Ошибка", "Все поля обязательны!")
            return
        new_id = max([r['id'] for r in self.requests], default=0) + 1
        self.requests.append({
            "id": new_id,
            "department": self.department_var.get(),
            "transport": self.transport_var.get(),
            "route": self.route_var.get(),
            "date": self.date_var.get(),
            "description": self.desc_var.get(),
            "status": "Новая",
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        self.save_data()
        self.refresh_table()
        self.clear_inputs()
        self.status_label.config(text=f"Заявка №{new_id} добавлена")
        messagebox.showinfo("Успех", f"Заявка №{new_id} создана!")

    def delete_request(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Выберите заявку!")
            return
        request_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno(
            "Подтверждение",
                f"Удалить заявку №{request_id}?"):
            self.requests = [r for r in self.requests if r['id'] != request_id]
            self.save_data()
            self.refresh_table()
            self.status_label.config(text=f"Заявка №{request_id} удалена")

    def show_stats(self):
        if not self.requests:
            messagebox.showinfo("Статистика", "Нет данных")
            return
        deps, trans, stats = {}, {}, {}
        for r in self.requests:
            deps[r['department']] = deps.get(r['department'], 0) + 1
            trans[r['transport']] = trans.get(r['transport'], 0) + 1
            stats[r['status']] = stats.get(r['status'], 0) + 1
        win = tk.Toplevel(self.root)
        win.title("Статистика")
        win.geometry("400x400")
        tk.Label(win, text=f"Всего заявок: {len(self.requests)}", font=(
            "Arial", 12, "bold")).pack(pady=10)
        for title, data in [
                ("По отделам", deps), ("По транспорту", trans), ("По статусам", stats)]:
            frm = tk.LabelFrame(win, text=title)
            frm.pack(fill="x", padx=20, pady=5)
            for k, v in data.items():
                tk.Label(frm, text=f"{k}: {v}").pack(anchor="w", padx=10)
        tk.Button(
            win,
            text="Закрыть",
            command=win.destroy,
            width=15).pack(
            pady=10)

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in self.requests:
            self.tree.insert(
                "",
                "end",
                values=(
                    r['id'],
                    r['department'],
                    r['transport'],
                    r['route'],
                    r['date'],
                    r['description'],
                    r['status']),
                tags=(
                    r['status'],
                ))

    def clear_inputs(self):
        self.department_var.set("")
        self.transport_var.set("")
        self.route_var.set("")
        self.date_var.set("")
        self.desc_var.set("")


def main():
    root = tk.Tk()
    app = TransportRequestApp(root)
    if not app.requests:
        app.requests = DEMO_DATA.copy()
        app.save_data()
        app.refresh_table()
    root.mainloop()


if __name__ == "__main__":
    main()
