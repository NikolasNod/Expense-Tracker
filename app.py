import customtkinter as ctk
import database as db
from datetime import date, datetime
from decimal import Decimal

class App(ctk.CTk):
    def __init__(self):

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        super().__init__()
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.title("Expense Tracker")
        self.geometry(f"680x750+{(self.winfo_screenwidth() - 680) // 2}+{(self.winfo_screenheight() - 750) // 2}")
        self.resizable(False,False)

        self.connection = db.connect_db("expenses")
        self.cursor = db.get_cursor(self.connection)
        db.initialize_db(self.connection, self.cursor)

        self.container = ctk.CTkFrame(self)
        self.container.pack(fill="both", expand=True)

        self.sidebar = ctk.CTkFrame(
            self.container,
            width = 180,
            corner_radius = 0
        )
        self.sidebar.pack(fill="y", side="left")

        left_border = ctk.CTkFrame(
            self.sidebar,
            fg_color = "#353535",
            width = 2
        )
        left_border.pack(fill="y", side="right")

        self.main_area = ctk.CTkFrame(
            self.container,
            corner_radius = 0
        )
        self.main_area.pack(side="right", fill="both", expand=True)

        self.create_sidebar()

    def create_sidebar(self):
        title = ctk.CTkLabel(
            self.sidebar,
            text = "Expense Tracker",
            font = ctk.CTkFont("Arial", 20, "bold")
        )
        title.pack(pady=7)

        categories_btn = ctk.CTkButton(
            self.sidebar,
            text = "Κατηγορίες",
            font = ctk.CTkFont("Arial", 17, "bold"),
            command = self.show_categories
        )
        categories_btn.pack(fill="x", padx=20, pady=7)

        add_cat_btn = ctk.CTkButton(
            self.sidebar,
            text = "Πρόσθεσε Κατηγορία",
            font = ctk.CTkFont("Arial", 17, "bold"),
            command = self.show_add_category
        )
        add_cat_btn.pack(fill="x", padx=20, pady=7)

        stats_btn = ctk.CTkButton(
            self.sidebar,
            text = "Στατιστικά",
            font = ctk.CTkFont("Arial", 17, "bold"),
            command = self.show_statistics
        )
        stats_btn.pack(fill="x", padx=20, pady=7)

    def clear_main_area(self):
        for widget in self.main_area.winfo_children():
            widget.destroy()

    def show_add_category(self):
        self.clear_main_area()

        title = ctk.CTkLabel(
            self.main_area,
            text = "Πρόσθεσε κατηγορία",
            font = ctk.CTkFont("Arial", 22, "bold")
        )
        title.pack(pady=15)

        cat_label = ctk.CTkLabel(
            self.main_area,
            text = "Όνομα κατηγορίας",
            font = ctk.CTkFont("Arial", 14)
        )
        cat_label.pack(pady=3)

        self.category_var = ctk.StringVar()
        self.limit_var = ctk.StringVar()

        cat_entry = ctk.CTkEntry(
            self.main_area,
            textvariable = self.category_var,
            width = 250,
            font = ctk.CTkFont("Arial", 14)
        )
        cat_entry.pack(pady=3)

        limit_label = ctk.CTkLabel(
            self.main_area,
            text = "Όριο εξόδων κατηγορίας",
            font = ctk.CTkFont("Arial", 14)
        )
        limit_label.pack(pady=3)

        limit_entry = ctk.CTkEntry(
            self.main_area,
            textvariable = self.limit_var,
            width = 250,
            font = ctk.CTkFont("Arial", 14)
        )
        limit_entry.pack(pady=3)

        self.succeded_label = ctk.CTkLabel(
            self.main_area,
            text = "",
            font = ctk.CTkFont("Arial", 17, "bold")
        )
        self.succeded_label.pack(pady=5)

        submit_btn = ctk.CTkButton(
            self.main_area,
            text = "Πρόσθεσε",
            font = ctk.CTkFont("Arial", 17, "bold"),
            command = self.add_category
        )
        submit_btn.pack(pady=10)

    def add_category(self):
        name = self.category_var.get().strip()
        limit = self.limit_var.get().strip()
        if name != "" and limit != "":
            if len(name) <= 20:
                try:
                    if Decimal(limit) > 0:
                        if Decimal(limit) < 10 ** 10:
                            success = db.create_category(self.connection, self.cursor, name)
                            limit_decimal = Decimal(limit)
                        else:
                            self.succeded_label.configure(
                                text = "Έχεις τόσα λεφτά να ξοδέψεις ρε;",
                                text_color = "#B42121"
                            )
                            return
                    else:
                        self.succeded_label.configure(
                            text = "Το όριο πρέπει να είναι θετικός αριθμός!",
                            text_color = "#B42121"
                        )
                        return
                except ValueError:
                    self.succeded_label.configure(
                        text = "Το όριο πρέπει να είναι θετικός αριθμός!",
                        text_color = "#B42121"
                    )
                    return
            else:
                self.succeded_label.configure(
                    text = "Πρέπει να είναι λιγότερο από 20 χαρακτήρες!",
                    text_color = "#B42121"
                )
                return
        else:
            self.succeded_label.configure(
                text = "Συμπλήρωσε το πεδίο!",
                text_color = "#B42121"
            )
            return

        if success:
            db.create_limit(self.connection, self.cursor, name, int(limit_decimal * 100))
            self.succeded_label.configure(
                text = f"Η κατηγορία {name} προστέθηκε!",
                text_color = "#2A992F"
            )
            self.category_var.set("")
            self.limit_var.set("")
        else:
            self.succeded_label.configure(
                text = f"Η κατηγορία {name} υπάρχει ήδη!",
                text_color = "#B42121"
            )
            self.category_var.set("")
            self.limit_var.set("")

    def show_categories(self):
        self.clear_main_area()

        title = ctk.CTkLabel(
            self.main_area,
            text = "Κατηγορίες",
            font = ctk.CTkFont("Arial", 22, "bold")
        )
        title.pack(pady=15)

        categories = db.fetch_all_cats(self.cursor)

        if not categories:
            not_found_lbl = ctk.CTkLabel(
                self.main_area,
                text = "Δεν υπάρχουν κατηγορίες!",
                font = ctk.CTkFont("Arial", 20, "bold")
            )
            not_found_lbl.pack(pady=20)
            return

        self.cat_frame = ctk.CTkScrollableFrame(
            self.main_area,
            width = 400,
            height = 500
        )
        self.cat_frame.pack(
            fill = "both",
            expand = True,
            padx = 20,
            pady = 10
        )

        for category in categories:
            row = ctk.CTkFrame(
                self.cat_frame
            )
            row.pack(fill="x", pady=5, padx=5)

            ctk.CTkButton(
                row,
                text = category,
                command = lambda c = category: self.show_expenses(c)
            ).pack(
                side = "left",
                expand = True,
                fill = "x",
                padx = 5
            )

            ctk.CTkButton(
                row,
                text = "🗑️",
                width = 40,
                fg_color = "red",
                command = lambda c = category: self.del_cat(c)
            ).pack(side="right", padx=5)

    def del_cat(self, category):
        success = db.delete_category(self.connection, self.cursor, category)

        if success:
            self.show_categories()

    def show_expenses(self, category):
        self.clear_main_area()

        title = ctk.CTkLabel(
            self.main_area,
            text = f"Έξοδα: {category}",
            font = ctk.CTkFont("Arial", 22, "bold")
        )
        title.pack(pady=15)

        add_exp_btn = ctk.CTkButton(
            self.main_area,
            text = "Προσθήκη εξόδου",
            command = lambda c = category: self.show_add_expense(c)
        )
        add_exp_btn.pack(pady=10)

        frame = ctk.CTkScrollableFrame(self.main_area)
        frame.pack(
            fill = "both",
            expand = True,
            padx = 20,
            pady = 10
        )

        for expense_id, amount, exp_date, desc in db.get_expenses_by_cat(self.cursor,category):
            row = ctk.CTkFrame(frame)
            row.pack(fill="x", pady=4)

            text = f"{exp_date} | {amount/100:.2f}€"
            if desc:
                text += f"\n {desc}"

            ctk.CTkLabel(
                row,
                text = text,
                font = ctk.CTkFont("Arial", 17)
            ).pack(side="left", padx=10)

            ctk.CTkButton(
                row,
                text = "🗑️",
                width = 40,
                fg_color = "red",
                command = lambda i = expense_id, c = category: self.remove_expense(i, c)
            ).pack(side="right", padx=10)

    def remove_expense(self, expense_id, category):
        db.delete_expense(self.connection, self.cursor, expense_id)
        self.show_expenses(category)

    def show_add_expense(self,category):
        self.clear_main_area()

        amount = ctk.StringVar()
        date_var = ctk.StringVar(value=str(date.today()))
        desc = ctk.StringVar()

        title = ctk.CTkLabel(
            self.main_area,
            text = "Νέο έξοδο",
            font = ctk.CTkFont("Arial", 22, "bold")
        )
        title.pack(pady=15)

        ctk.CTkLabel(
            self.main_area,
            text = "Ποσό",
            font = ctk.CTkFont("Arial", 14)
        ).pack(pady=3)

        ctk.CTkEntry(
            self.main_area,
            textvariable = amount,
            font = ctk.CTkFont("Arial", 14)
        ).pack(pady=3)

        ctk.CTkLabel(
            self.main_area,
            text = "Ημερομηνία (ΧΧΧΧ-ΜΜ-ΗΗ)",
            font = ctk.CTkFont("Arial", 14)
        ).pack(pady=3)

        ctk.CTkEntry(
            self.main_area,
            textvariable = date_var,
            font = ctk.CTkFont("Arial", 14)
        ).pack(pady=3)

        ctk.CTkLabel(
            self.main_area,
            text = "Αιτιολόγηση (χαρακτήρες λιγότεροι από 25)",
            font = ctk.CTkFont("Arial", 14)
        ).pack(pady=3)

        ctk.CTkEntry(
            self.main_area,
            textvariable = desc,
            font = ctk.CTkFont("Arial", 14)
        ).pack(pady=3)

        error = ctk.CTkLabel(
            self.main_area,
            text = "",
            text_color = "#B42121"
        )
        error.pack()

        def submit():
            try:
                amnt = Decimal(amount.get().replace(",","."))
                if len(desc.get()) > 25:
                    error.configure(
                        text = "Η περιγραφή πρέπει να είναι λιγότερο από 25 χαρακτήρες!"
                    )
                    return
                elif amnt <= 0:
                    raise(ValueError)
                elif amnt > 10 ** 10:
                    error.configure(
                        text = "Άντε ρε που θα μας το παίζεις και πλούσιος..."
                    )
                    return

                dt = datetime.strptime(date_var.get(), "%Y-%m-%d")
                formatted_date = dt.strftime("%Y-%m-%d")

            except (ValueError, TypeError):
                error.configure(
                    text = "Λάθος δεδομένα! Τσέκαρε την μορφή της ημ/νίας\n" \
                    "και του ποσού!"
                )
                return

            db.create_expense(self.connection, self.cursor, category, int(amnt*100), formatted_date, desc.get())
            self.show_expenses(category)

        ctk.CTkButton(
            self.main_area,
            text = "Αποθήκευση",
            command = submit
        ).pack(pady=10)

    def show_statistics(self):
        self.clear_main_area()

        categories = db.fetch_all_cats(self.cursor)
        total = 0
        for category in categories:
            total += db.get_total_spent_cat(self.cursor,category)/100

        title = ctk.CTkLabel(
            self.main_area,
            text = f"Σύνολο εξόδων: {total:.2f}€",
            font = ctk.CTkFont("Arial", 22, "bold")
        )
        title.pack(pady=15)

        for category in categories:
            amount = db.get_total_spent_cat(self.cursor, category)
            limit = db.get_limit_cat(self.cursor, category)
            remaining = (limit/100) - (amount/100)
            if remaining < 0:
                status = "Υπερβήκατε το όριο!"
            else:
                status = f"{remaining:.2f}€"
            ctk.CTkLabel(
                self.main_area,
                text = f"{category}: \n\n"+
                f"Έξοδα: {amount/100:.2f}€\n"+
                f"Όριο: {limit/100:.2f}€\n"+
                f"Χρήματα που απομένουν: {status}\n\n",
                font = ctk.CTkFont("Arial", 18)
            ).pack(pady=3)

    def on_close(self):
        db.close_conn(self.connection)
        self.destroy()

if __name__ == "__main__":
    app = App()
    app.mainloop()
