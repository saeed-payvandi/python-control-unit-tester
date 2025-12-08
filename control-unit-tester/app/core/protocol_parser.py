class ProtocolError(Exception):
    pass

class ProtocolParser:
    START_BYTE = 0xAA

    def __init__(self):
        self.buffer = bytearray()

    def feed(self, data: bytes):
        self.buffer.extend(data)

    def parse_frame(self):
        frames = []

        while True:
            frame = self._extract_frame()
            if frame is None:
                break
            parsed = self._parse_frame(frame)
            frames.append(parsed)
        return frames



    def _extract_frame(self):
        # sample_frame_structure: [START][LEN][CMD][DATA...][CHECKSUM]
        buf = self.buffer

        if len(buf) < 3:
            return None
        
        try: 
            start_index = buf.index(self.START_BYTE)
        except ValueError:
            self.buffer.clear()
            return None
        
        if start_index > 0:
            del buf[:start_index]

        if len(buf) < 2:
            return None
        
        length = buf[1]
        total_length = 2 + length + 1

        if len(buf) < total_length:
            return None
        
        frame = buf[:total_length]
        del buf[:total_length]
        
        return frame

    def _parse_frame(self, frame: bytes):
        start = frame[0]
        # length = frame[1]
        cmd = frame[2]
        data = frame[3:-1]
        checksum = frame[-1]

        if start != self.START_BYTE:
            raise ProtocolError("Invalid start byte")
        
        if not self._verify_checksum(frame[:-1], checksum):
            raise ProtocolError("Invalid checksum")
        
        return {
            "cmd": cmd,
            "data": list(data),
            "raw": frame
        }
    
    def _verify_checksum(self, frame_no_cs: bytes, checksum: int):
        cs = 0
        for b in frame_no_cs:
            cs ^= b
        return cs == checksum
    
    def build_frame(self, cmd: int, data: bytes):
        length = 1 + len(data)
        # frame = bytearray([self.START_BYTE, length, cmd]) + data
        frame = bytearray()
        frame.append(self.START_BYTE)
        frame.append(length)
        frame.append(cmd)
        frame.extend(data)
        
        cs = 0
        for b in frame:
            cs ^= b
        frame.append(cs)

        return bytes(frame)
