from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QTextEdit, QLineEdit, QPushButton
from app.core.serial_manager import SerialManager
from app.core.protocol_parser import ProtocolParser


class SerialMonitor(QWidget):
    def __init__(self, serial_manager: SerialManager, protocol_parser: ProtocolParser, parent=None):
        super().__init__(parent)

        self.serial_manager = serial_manager
        self.protocol_parser = protocol_parser

        main_layout = QVBoxLayout()

        port_layout = QHBoxLayout()
        port_layout.addWidget(QLabel("Port:"))
        self.port_combo = QComboBox()
        self.port_combo.addItems(SerialManager.list_ports())
        port_layout.addWidget(self.port_combo)

        self.connect_button = QPushButton("Connect")
        self.connect_button.clicked.connect(self.toggle_connection)
        port_layout.addWidget(self.connect_button)
        
        main_layout.addLayout(port_layout)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        main_layout.addWidget(self.log)

        send_layout = QHBoxLayout()
        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("Enter Message...")
        self.input_box.returnPressed.connect(self.send_data)
        send_layout.addWidget(self.input_box)

        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self.send_data)
        send_layout.addWidget(self.send_button)

        main_layout.addLayout(send_layout)

        self.setLayout(main_layout)

        self.serial_manager.connected.connect(lambda port: self.log.append(f"[connected] {port}"))
        self.serial_manager.disconnected.connect(lambda: self.log.append("[Disconnected]"))
        self.serial_manager.data_received.connect(lambda text: self.log.append(f"<-- {text}"))
        self.serial_manager.error.connect(lambda err: self.log.append(f"[Error] {err}"))

        self.serial_manager.raw_received.connect(self.handle_raw)

    def toggle_connection(self):
        if not self.serial_manager.serial.isOpen():
            port = self.port_combo.currentText()
            if self.serial_manager.open(port, 9600):
                self.connect_button.setText("Disconnect")
        else:
            self.serial_manager.close()
            self.connect_button.setText("Connect")

    def send_data(self):
        text = self.input_box.text()
        if text:
            self.serial_manager.write(text + "\n")
            self.log.append(f"--> {text}")
            self.input_box.clear()

    def handle_raw(self, data: bytes):
        self.log.append(f"[Raw] {data.hex()}")

        self.protocol_parser.feed(data)
        frames = self.protocol_parser.parse_frame()

        for frame in frames:
            self.log.append(f"[FRAME] cmd={frame['cmd']} data{frame['data']}")
