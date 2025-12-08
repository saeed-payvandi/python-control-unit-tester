import sys
from PySide6.QtWidgets import QApplication
from app.ui.main_window import MainWindow
from app.core.protocol_parser import ProtocolParser
from app.core.serial_manager import SerialManager
from app.core.test_runner import TestRunner

def main():
    app = QApplication(sys.argv)

    protocol_parser = ProtocolParser()
    serial_manager = SerialManager(protocol_parser=protocol_parser)
    test_runner = TestRunner(serial_manager=serial_manager, frame_builder=protocol_parser.build_frame)
    
    window = MainWindow(serial_manager=serial_manager, protocol_parser=protocol_parser, test_runner=test_runner)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
