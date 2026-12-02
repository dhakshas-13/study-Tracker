import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import date, timedelta

FILE_NAME = "study_data.json"

PURPLE = "mediumpurple"
WHITE = "white"
DARK = "indigo"
BG = "lavender"


def load_data():
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, "r") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_data():
    with open(FILE_NAME, "w") as file:
        json.dump(study_records, file, indent=4)


study_records = load_data()

root = tk.Tk()
root.title("My Study Tracker")
root.geometry("1000x850")
root.configure(bg=BG)


header = tk.Frame(root, bg=PURPLE, height=90)
header.pack(fill="x")

title = tk.Label(
    header,
    text="MY STUDY TRACKER",
    font=("Arial", 23, "bold"),
    bg=PURPLE,
    fg=WHITE
)
title.pack(pady=(15, 2))

subtitle = tk.Label(
    header,
    text="Plan • Study • Track • Improve",
    font=("Arial", 11),
    bg=PURPLE,
    fg=WHITE
)
subtitle.pack()


summary_frame = tk.Frame(root, bg=BG)
summary_frame.pack(fill="x", padx=20, pady=20)


def create_card(parent, heading):
    card = tk.Frame(
        parent,
        bg=WHITE,
        padx=15,
        pady=12
    )
    card.pack(side="left", expand=True, fill="x", padx=8)

    tk.Label(
        card,
        text=heading,
        font=("Arial", 11),
        bg=WHITE,
        fg="gray"
    ).pack()

    value = tk.Label(
        card,
        text="0",
        font=("Arial", 23, "bold"),
        bg=WHITE,
        fg=PURPLE
    )
    value.pack(pady=5)

    return value


total_hours_label = create_card(
    summary_frame, "Total Study Hours"
)

total_sessions_label = create_card(
    summary_frame, "Study Sessions"
)

today_hours_label = create_card(
    summary_frame, "Today's Hours"
)


form = tk.LabelFrame(
    root,
    text="Add Study Session",
    font=("Arial", 13, "bold"),
    bg=WHITE,
    fg=DARK,
    padx=15,
    pady=12
)
form.pack(fill="x", padx=25, pady=5)


tk.Label(form, text="Subject", bg=WHITE).grid(
    row=0, column=0, padx=8, pady=8
)

subject_entry = tk.Entry(form, width=20, font=("Arial", 11))
subject_entry.grid(row=0, column=1, padx=8)


tk.Label(form, text="Topic", bg=WHITE).grid(
    row=0, column=2, padx=8
)

topic_entry = tk.Entry(form, width=20, font=("Arial", 11))
topic_entry.grid(row=0, column=3, padx=8)


tk.Label(form, text="Hours", bg=WHITE).grid(
    row=1, column=0, padx=8, pady=8
)

hours_entry = tk.Entry(form, width=20, font=("Arial", 11))
hours_entry.grid(row=1, column=1, padx=8)


tk.Label(
    form,
    text="Date (YYYY-MM-DD)",
    bg=WHITE
).grid(row=1, column=2, padx=8)

date_entry = tk.Entry(form, width=20, font=("Arial", 11))
date_entry.grid(row=1, column=3, padx=8)
date_entry.insert(0, str(date.today()))


chart_frame = tk.LabelFrame(
    root,
    text="Weekly Study Progress",
    font=("Arial", 13, "bold"),
    bg=WHITE,
    fg=DARK,
    padx=10,
    pady=10
)
chart_frame.pack(fill="x", padx=25, pady=10)

chart = tk.Canvas(
    chart_frame,
    height=180,
    bg=WHITE,
    highlightthickness=0
)
chart.pack(fill="x")


def draw_weekly_chart():
    chart.delete("all")

    today = date.today()
    weekly_data = []

    for i in range(6, -1, -1):
        day = today - timedelta(days=i)

        hours = sum(
            float(record["hours"])
            for record in study_records
            if record["date"] == str(day)
        )

        weekly_data.append((day, hours))

    max_hours = max(
        [hours for day, hours in weekly_data] + [1]
    )

    for index, (day, hours) in enumerate(weekly_data):
        x = 40 + index * 115
        bar_width = 45
        bar_height = (hours / max_hours) * 100
        y = 130 - bar_height

        chart.create_rectangle(
            x, y, x + bar_width, 130,
            fill=PURPLE,
            outline=""
        )

        chart.create_text(
            x + bar_width / 2,
            max(y - 12, 10),
            text=str(hours),
            fill=DARK
        )

        chart.create_text(
            x + bar_width / 2,
            150,
            text=day.strftime("%a"),
            fill=DARK
        )


history_frame = tk.LabelFrame(
    root,
    text="Study History",
    font=("Arial", 13, "bold"),
    bg=WHITE,
    fg=DARK,
    padx=12,
    pady=12
)
history_frame.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=15
)

columns = ("Date", "Subject", "Topic", "Hours")

table = ttk.Treeview(
    history_frame,
    columns=columns,
    show="headings"
)

for column in columns:
    table.heading(column, text=column)
    table.column(column, anchor="center", width=180)

table.pack(fill="both", expand=True)


def update_dashboard():
    total_hours = sum(
        float(record["hours"])
        for record in study_records
    )

    total_sessions = len(study_records)
    today = str(date.today())

    today_hours = sum(
        float(record["hours"])
        for record in study_records
        if record["date"] == today
    )

    total_hours_label.config(text=f"{total_hours:g}")
    total_sessions_label.config(text=str(total_sessions))
    today_hours_label.config(text=f"{today_hours:g}")

    for item in table.get_children():
        table.delete(item)

    for index, record in enumerate(study_records):
        table.insert(
            "",
            "end",
            iid=str(index),
            values=(
                record["date"],
                record["subject"],
                record["topic"],
                record["hours"]
            )
        )

    draw_weekly_chart()


def add_session():
    subject = subject_entry.get().strip()
    topic = topic_entry.get().strip()
    hours = hours_entry.get().strip()
    study_date = date_entry.get().strip()

    if not subject or not topic or not hours or not study_date:
        messagebox.showwarning(
            "Missing Details",
            "Please fill in all the fields."
        )
        return

    try:
        hours = float(hours)

        if hours <= 0:
            raise ValueError

        date.fromisoformat(study_date)

    except ValueError:
        messagebox.showerror(
            "Invalid Input",
            "Enter valid hours and date."
        )
        return

    record = {
        "subject": subject,
        "topic": topic,
        "hours": hours,
        "date": study_date
    }

    study_records.append(record)

    save_data()
    update_dashboard()

    subject_entry.delete(0, tk.END)
    topic_entry.delete(0, tk.END)
    hours_entry.delete(0, tk.END)

    date_entry.delete(0, tk.END)
    date_entry.insert(0, str(date.today()))

    messagebox.showinfo(
        "Success",
        "Study session added successfully!"
    )


add_button = tk.Button(
    form,
    text="ADD SESSION",
    command=add_session,
    bg=PURPLE,
    fg=WHITE,
    font=("Arial", 10, "bold"),
    padx=12,
    pady=7,
    relief="flat",
    cursor="hand2"
)

add_button.grid(
    row=2,
    column=0,
    columnspan=4,
    pady=12
)


def delete_session():
    selected = table.selection()

    if not selected:
        messagebox.showwarning(
            "Select Record",
            "Please select a session to delete."
        )
        return

    confirm = messagebox.askyesno(
        "Confirm",
        "Do you want to delete this session?"
    )

    if confirm:
        index = int(selected[0])
        study_records.pop(index)

        save_data()
        update_dashboard()


delete_button = tk.Button(
    root,
    text="DELETE SELECTED SESSION",
    command=delete_session,
    bg="indianred",
    fg=WHITE,
    font=("Arial", 10, "bold"),
    padx=15,
    pady=8,
    relief="flat",
    cursor="hand2"
)

delete_button.pack(pady=(0, 15))


update_dashboard()

root.mainloop()
