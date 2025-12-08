from PySide6.QtCore import QObject, Signal, Slot, QIODevice, QDeadlineTimer, QCoreApplication
from PySide6.QtSerialPort import QSerialPort, QSerialPortInfo
from app.core.protocol_parser import ProtocolParser

class SerialManager(QObject):
    connected = Signal(str)
    disconnected = Signal()
    data_received = Signal(str)
    raw_received = Signal(bytes)
    error = Signal(str)

    def __init__(self, protocol_parser: ProtocolParser, parent=None, encoding='utf-8'):
        super().__init__(parent)
        self.serial = QSerialPort(self)
        self.serial.readyRead.connect(self._handle_ready_read)
        self.serial.errorOccurred.connect(self._handle_error)
        self.buffer = ""
        self._terminator = "\r"
        self.encoding = encoding
        self._frame_queue = []
        
        self.protocol_parser = protocol_parser

    @staticmethod
    def list_ports():
        return [p.portName() for p in QSerialPortInfo.availablePorts()]
    
    def setTerminator(self, term: str | None):
        self._terminator = term

    def open(self, port_name: str, baud_rate=9600):
        if self.serial.isOpen():
            self.serial.close()

        self.serial.setPortName(port_name)
        self.serial.setBaudRate(baud_rate)
        if self.serial.open(QIODevice.OpenModeFlag.ReadWrite):
            self.connected.emit(port_name)
            return True
        else:
            self.error.emit(f"Failed to open {port_name}")
            return False
        
    def close(self):
        if self.serial.isOpen():
            self.serial.close()
            self.disconnected.emit()

    def write(self, data):
        if not self.serial.isOpen():
            self.error.emit("Port not open")
            return False        
        
        if isinstance(data, str):
            data = data.encode(self.encoding)
        
        result = self.serial.write(data)
        return result
    
    @Slot()
    def _handle_ready_read(self):
        raw = bytes(self.serial.readAll().data())
        self.raw_received.emit(raw)

        try:
            text = raw.decode(self.encoding, errors='ignore')
        except Exception as e:
            self.error.emit(f"Decode error: {e}")
            return        
        
        if self._terminator is None:
            self.data_received.emit(text)
        else:
            self.buffer += text
            term = self._terminator

            while term in self.buffer:
                line, self.buffer = self.buffer.split(term, 1)
                # line = line.rstrip('\r')
                line = line.strip()
                self.data_received.emit(line)

        self.protocol_parser.feed(raw)
        frames = self.protocol_parser.parse_frame()
        self._frame_queue.extend(frames)

    def read_frame(self, timeout=1.0):
        if self._frame_queue:
            return self._frame_queue.pop(0)
        
        timer = QDeadlineTimer(int(timeout * 1000))
        while not timer.hasExpired():
            QCoreApplication.processEvents()
            if self._frame_queue:
                return self._frame_queue.pop(0)
                
        return None

    @Slot(object)
    def _handle_error(self, err):
        self.error.emit(str(err))
