from maya import cmds
import maya.OpenMayaUI as omui
from shiboken6 import wrapInstance
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QListWidget,
    QListWidgetItem, QPushButton, QMessageBox
)

TASKS = []

def load_tasks():
    return list(TASKS)

def save_tasks(tasks):
    TASKS.clear()
    TASKS.extend(tasks)

def maya_main_window():
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QWidget)

class TodoList(QWidget):
    def __init__(self):
        super().__init__(maya_main_window())
        self.setWindowFlags(Qt.Window)
        self.setWindowTitle("To-doer")
        self.tasks = load_tasks()
        self.build_ui()
        self.refresh_list()

    def build_ui(self):
        main_layout = QVBoxLayout(self)
        self.build_task_input(main_layout)
        self.build_task_list(main_layout)
        self.build_delete_button(main_layout)

    def build_task_input(self, main_layout):
        input_layout = QHBoxLayout()
        self.task_edit = QLineEdit()
        self.task_edit.setPlaceholderText("New task")
        self.add_button = QPushButton("Add")
        input_layout.addWidget(self.task_edit)
        input_layout.addWidget(self.add_button)
        self.add_button.clicked.connect(self.on_add)
        self.task_edit.returnPressed.connect(self.on_add)
        main_layout.addLayout(input_layout)

    def build_task_list(self, main_layout):
        self.list_widget = QListWidget()
        self.list_widget.itemChanged.connect(self.on_item_changed)
        main_layout.addWidget(self.list_widget)

    def build_delete_button(self, main_layout):
        self.delete_button = QPushButton("Delete task")
        self.delete_button.clicked.connect(self.on_delete)
        main_layout.addWidget(self.delete_button)

    def refresh_list(self):
        self.list_widget.blockSignals(True)
        self.list_widget.clear()
        for task in self.tasks:
            item = QListWidgetItem(task["text"])
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            if task["done"]:
                state = Qt.Checked
            else:
                state = Qt.Unchecked
            item.setCheckState(state)
            self.list_widget.addItem(item)
        self.list_widget.blockSignals(False)

    def add_task(self, tasks, text):
        text = text.strip()
        if not text:
            QMessageBox.warning(self, "To-doer", "Write a task before adding it.")
            return False
        tasks.append({"text": text, "done": False})
        return True

    def on_add(self):
        if self.add_task(self.tasks, self.task_edit.text()):
            save_tasks(self.tasks)
            self.task_edit.clear()
            self.refresh_list()

    def on_delete(self):
        row = self.list_widget.currentRow()
        if row < 0:
            return
        del self.tasks[row]
        save_tasks(self.tasks)
        self.refresh_list()

    def on_item_changed(self, item):
        row = self.list_widget.row(item)
        self.tasks[row]["done"] = item.checkState() == Qt.Checked
        save_tasks(self.tasks)

def show_tool():
    global todo_window
    try:
        todo_window.close()
    except Exception:
        pass
    todo_window = TodoList()
    todo_window.show()

show_tool()
