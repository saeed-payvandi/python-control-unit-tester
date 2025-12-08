import json
from PySide6.QtCore import QObject, Signal
from app.core.serial_manager import SerialManager

class TestRunner(QObject):
    log_signal = Signal(str)
    result_signal = Signal(str)

    def __init__(self, serial_manager: SerialManager, frame_builder, timeout=1.5):
        super().__init__()
        self.serial_manager = serial_manager
        self.frame_builder = frame_builder
        self.timeout = timeout
        self.tests = {}

    def load_tests(self, json_path: str):
        try:
            with open(json_path, "r") as f:
                self.tests = json.load(f)
                
            self.log_signal.emit("Tests loaded successfully")

        except FileNotFoundError:
            self.log_signal.emit(f"Error: file not found -> {json_path}")
        except json.JSONDecodeError:
            self.log_signal.emit("Error: JSON file is corrupted or invalid")
        except Exception as e:
            self.log_signal.emit(f"Unexpected error: {e}")

    def run_test(self, test_name: str):
        if test_name not in self.tests:
            self.result_signal.emit("Test not found.")
            return
        
        test = self.tests[test_name]

        cmd = test["cmd"]
        data = test.get("data", [])
        expected = test.get("expected_response")

        frame = self.frame_builder(cmd, data)
        self.log_signal.emit(f"Sending frame: {frame}")
        
        self.serial_manager.write(frame)

        resp = self.serial_manager.read_frame(timeout=self.timeout)

        if resp is None:
            self.result_signal.emit("❌ No response received.")
            return
        
        self.log_signal.emit(f"Received: {resp}")

        if expected is not None and resp['cmd'] != expected:
            self.result_signal.emit(f"❌ Wrong response: {resp['cmd']} != {expected}")
        else:
            self.result_signal.emit("✅ test PASSED")
