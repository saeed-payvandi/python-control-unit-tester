from PySide6.QtWidgets import QMainWindow, QTabWidget
from app.ui.serial_monitor import SerialMonitor
from app.ui.tester_panel import TesterPanel
from app.core.test_runner import TestRunner
from app.core.protocol_parser import ProtocolParser
from app.core.serial_manager import SerialManager


class MainWindow(QMainWindow):
    def __init__(self, serial_manager: SerialManager, protocol_parser: ProtocolParser, test_runner: TestRunner):
        super().__init__()

        self.serial_manager = serial_manager
        self.protocol_parser = protocol_parser
        self.test_runner = test_runner

        self.setWindowTitle("Control Unit Tester")
        self.resize(800, 600)

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.serial_monitor = SerialMonitor(serial_manager=self.serial_manager, protocol_parser=self.protocol_parser)
        self.tabs.addTab(self.serial_monitor, "Serial Monitor")

        self.tester_panel = TesterPanel(self.test_runner)
        self.tabs.addTab(self.tester_panel, "ECU Tester")
