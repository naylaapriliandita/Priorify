import sys
import csv
import os
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QComboBox, QFileDialog,
    QDateEdit, QListWidget, QListWidgetItem, QGroupBox, QGridLayout
)
from PyQt5.QtCore import Qt, QDate

class Priorify(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Priorify")
        self.resize(1500, 1000)

        # FILE DEFAULT UNTUK AUTO SAVE/LOAD  
        self.data_file = "tasks.csv"

        # Struktur data tasks (pakai key internal Q1-Q4)
        self.tasks = {"Q1": [], "Q2": [], "Q3": [], "Q4": []}
        self.listboxes = {}

        # Warna background tiap kuadran
        self.colors = {
            "Q1": "#ffcccc",   # merah muda
            "Q2": "#ccffcc",   # hijau muda
            "Q3": "#ccccff",   # biru muda
            "Q4": "#ffffcc"    # kuning muda
        }

        # Mapping nama kuadran untuk tampilan UI <-> key internal
        self.quadrant_map = {
            "Q1 - Urgent & Important": "Q1",
            "Q2 - Not Urgent & Important": "Q2",
            "Q3 - Urgent & Not Important": "Q3",
            "Q4 - Not Urgent & Not Important": "Q4",
        }

        # UI  
        main_widget = QWidget()
        main_layout = QVBoxLayout(main_widget)

        # 1. INPUT TASK
        input_layout = QHBoxLayout()
        input_layout.addWidget(QLabel("Task:"))
        self.task_entry = QLineEdit()
        input_layout.addWidget(self.task_entry)

        input_layout.addWidget(QLabel("Deadline:"))
        self.deadline_entry = QDateEdit(calendarPopup=True)
        self.deadline_entry.setDate(QDate.currentDate())
        self.deadline_entry.setDisplayFormat("yyyy-MM-dd")
        input_layout.addWidget(self.deadline_entry)

        input_layout.addWidget(QLabel("Quadrant:"))
        self.quadrant_cb = QComboBox()
        self.quadrant_cb.addItems(self.quadrant_map.keys())
        input_layout.addWidget(self.quadrant_cb)

        main_layout.addLayout(input_layout)

        # 2. EISENHOWER MATRIX
        matrix_layout = QGridLayout()
        self.create_quadrant(matrix_layout, 0, 0, "Q1", "Q1 - Urgent & Important")
        self.create_quadrant(matrix_layout, 0, 1, "Q2", "Q2 - Not Urgent & Important")
        self.create_quadrant(matrix_layout, 1, 0, "Q3", "Q3 - Urgent & Not Important")
        self.create_quadrant(matrix_layout, 1, 1, "Q4", "Q4 - Not Urgent & Not Important")
        matrix_layout.setRowStretch(0, 1)
        matrix_layout.setRowStretch(1, 1)
        matrix_layout.setColumnStretch(0, 1)
        matrix_layout.setColumnStretch(1, 1)
        main_layout.addLayout(matrix_layout)

        # 3. BUTTONS
        btn_layout = QHBoxLayout()
        btn_add = QPushButton("Add Task")
        btn_add.clicked.connect(self.add_task)
        btn_layout.addWidget(btn_add)

        btn_delete = QPushButton("Delete Task")
        btn_delete.clicked.connect(self.delete_task)
        btn_layout.addWidget(btn_delete)

        # Manual Save/Open (opsional)
        btn_save = QPushButton("Save As...")
        btn_save.clicked.connect(self.save_list_as)
        btn_layout.addWidget(btn_save)

        btn_open = QPushButton("Open...")
        btn_open.clicked.connect(self.open_list_manual)
        btn_layout.addWidget(btn_open)

        main_layout.addLayout(btn_layout)

        self.setCentralWidget(main_widget)

        # 🔹 Load otomatis saat aplikasi dibuka
        self.load_auto()
        self.refresh_listboxes()

    # BUAT QUADRANT  
    def create_quadrant(self, layout, row, col, key, title):
        group = QGroupBox(title)
        group.setStyleSheet(f"background-color: {self.colors[key]}")
        vbox = QVBoxLayout(group)

        lb = QListWidget()
        lb.setMinimumSize(300, 200)
        lb.setSizePolicy(lb.sizePolicy().Expanding, lb.sizePolicy().Expanding)
        lb.itemDoubleClicked.connect(lambda item, q=key: self.toggle_done(q, item))

        vbox.addWidget(lb)
        layout.addWidget(group, row, col)
        self.listboxes[key] = lb

    # REFRESH LIST  
    def refresh_listboxes(self):
        for q, lb in self.listboxes.items():
            lb.clear()
            for t in self.tasks[q]:
                deadline = t["deadline"]
                done = t["done"]

                text = "[X] " if done else "[ ] "
                text += f'{t["task"]} - {deadline}'

                item = QListWidgetItem(text)
                if not done and datetime.strptime(deadline, "%Y-%m-%d").date() < datetime.today().date():
                    item.setForeground(Qt.red)
                    item.setText(item.text() + " (Overdue)")
                lb.addItem(item)

    # TAMBAH TASK  
    def add_task(self):
        task = self.task_entry.text()
        deadline = self.deadline_entry.date().toString("yyyy-MM-dd")
        quadrant_label = self.quadrant_cb.currentText()
        quadrant = self.quadrant_map[quadrant_label]  # pakai key internal
        if task:
            self.tasks[quadrant].append({"task": task, "deadline": deadline, "done": False})
            self.refresh_listboxes()
            self.task_entry.clear()

    # TOGGLE DONE  
    def toggle_done(self, q, item):
        idx = self.listboxes[q].row(item)
        self.tasks[q][idx]["done"] = not self.tasks[q][idx]["done"]
        self.refresh_listboxes()

    # HAPUS TASK  
    def delete_task(self):
        for quad, lb in self.listboxes.items():
            row = lb.currentRow()
            if row != -1:
                self.tasks[quad].pop(row)
                self.refresh_listboxes()
                return

    # MANUAL SAVE / OPEN  
    def save_list_as(self):
        file_name, _ = QFileDialog.getSaveFileName(self, "Save File", "", "CSV Files (*.csv)")
        if file_name:
            self.save_to_csv(file_name)

    def open_list_manual(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Open File", "", "CSV Files (*.csv)")
        if file_name:
            self.load_from_csv(file_name)
            self.refresh_listboxes()

    # AUTO SAVE / LOAD  
    def save_auto(self):
        self.save_to_csv(self.data_file)

    def load_auto(self):
        if os.path.exists(self.data_file):
            self.load_from_csv(self.data_file)

    # SAVE / LOAD KE CSV
    def save_to_csv(self, filename):
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["quadrant", "task", "deadline", "done"])
            writer.writeheader()
            for q, tasks in self.tasks.items():
                for t in tasks:
                    writer.writerow({
                        "quadrant": q,
                        "task": t["task"],
                        "deadline": t["deadline"],
                        "done": "Done" if t["done"] else "Not Done"
                    })

    def load_from_csv(self, filename):
        self.tasks = {"Q1": [], "Q2": [], "Q3": [], "Q4": []}
        with open(filename, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                q = row["quadrant"]
                self.tasks[q].append({
                    "task": row["task"],
                    "deadline": row["deadline"],
                    "done": (row["done"] == "Done")
                })

    # AUTO SAVE SAAT CLOSE  
    def closeEvent(self, event):
        self.save_auto()
        event.accept()

# MAIN
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Priorify()
    window.show()
    sys.exit(app.exec_())