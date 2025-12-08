import os
from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QListWidget, QTextEdit
from app.core.test_runner import TestRunner

class TesterPanel(QWidget):
    def __init__(self, test_runner: TestRunner):
        super().__init__()

        self.test_runner = test_runner

        self.test_runner.log_signal.connect(self.add_log)
        self.test_runner.result_signal.connect(self.add_log)

        layout = QVBoxLayout()

        self.btn_load = QPushButton("Load Tests")
        self.btn_run = QPushButton("Run Selected Text")

        self.list_tests = QListWidget()
        self.logs = QTextEdit()
        self.logs.setReadOnly(True)

        layout.addWidget(self.btn_load)
        layout.addWidget(self.list_tests)
        layout.addWidget(self.btn_run)
        layout.addWidget(self.logs)

        self.setLayout(layout)

        self.btn_load.clicked.connect(self.load_tests)
        self.btn_run.clicked.connect(self.run_selected)
        
    def load_tests(self):
        json_path = os.path.join("app", "resources", "tests", "default_tests.json")
        self.test_runner.load_tests(json_path)

        self.list_tests.clear()
        for key in self.test_runner.tests.keys():
            self.list_tests.addItem(key)

    def run_selected(self):
        item = self.list_tests.currentItem()
        if item:
            test_name = item.text()
            self.test_runner.run_test(test_name)

    def add_log(self, text):
        self.logs.append(text)
