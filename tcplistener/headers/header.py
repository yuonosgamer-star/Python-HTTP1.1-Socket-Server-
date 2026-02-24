def is_token(data:bytes)->bool:
    allowed = b"~|`_^-+*'&%$!#"
    for ch in data:
        if (
            ord('A') <= ch <= ord('Z') or
            ord('a') <= ch <= ord('z') or
            ord('0') <= ch <= ord('9') or
            ch in allowed
        ):
            continue
        return False
    return True

rn = b'\r\n'

class Headers:
    def __init__(self):
        self.headers = {}

    def get(self, name: str):
        key = name.lower()
        if key in self.headers:
            return self.headers[key], True
        return '', False

    def set(self, name: str, value: str):
        key = name.lower()
        if key not in self.headers or not self.headers[key]:
            self.headers[key] = value
        else:
            self.headers[key] += f',{value}'

    def delete(self,name:str):
        key = name.lower()
        self.headers.pop(key)

    def replace(self,name:str,value:str):
        key = name.lower()
        self.headers[key] = value

    def get_int(self, name: str, defaultvalue: int) -> int:
        value, exist = self.get(name)
        if not exist:
            return defaultvalue
        try:
            return int(value)
        except ValueError:
            return defaultvalue

    def prase(self, data: bytes):
        read = 0
        done = False
        while True:
            idx = data.find(rn, read)
            if idx == -1:
                break
            # empty line indicates end of headers
            if idx == read:
                done = True
                read += 2  # consume first \r\n
                # consume second \r\n if موجود
                if data[read:read+2] == b'\r\n':
                    read += 2
                break
            line = data[read:idx]
            name, value, err = prase_header(line)
            if err is not None:
                return 0, False, err
            if not is_token(name.encode()):
                return 0, False, ValueError('malformed header name')
            self.set(name, value)
            read = idx + 2
        return read, done, None

def prase_header(lines: bytes):
    parts = lines.split(b':', 1)
    if len(parts) != 2:
        return '', '', ValueError('malformed header')
    name = parts[0]
    value = parts[1].strip()
    if name.endswith(b' '):
        return '', '', ValueError('malformed header')
    return name.decode(), value.decode(), None