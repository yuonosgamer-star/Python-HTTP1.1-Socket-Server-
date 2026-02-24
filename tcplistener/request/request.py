import sys
sys.path.append("c:/Users/User/Desktop/http/tcplistener")
from headers.header import Headers

class RequestLine:
    def __init__(self, http_version: str, request_target: str, method: str):
        self.http_version = http_version
        self.request_target = request_target
        self.method = method

class ParserState:
    init = 'init'
    headers = 'headers'
    body = 'body'
    done = 'done'

class Request:
    def __init__(self):
        self.request_line = None
        self.state = ParserState.init
        self.headers = Headers()
        self.body = b''

    def done(self):
        return self.state == ParserState.done

    def has_body(self) -> bool:
        return self.headers.get_int('content-length', 0) > 0

    def prase(self, data: bytes) -> int:
        read = 0
        while True:
            currentdata = data[read:]
            if not currentdata:
                break

            if self.state == ParserState.init:
                rl, n, err = prase_request_line(currentdata)
                if err:
                    raise err
                if n == 0:
                    break
                self.request_line = rl
                read += n
                self.state = ParserState.headers

            elif self.state == ParserState.headers:
                n, done, err = self.headers.prase(currentdata)
                if err:
                    raise err
                if n == 0:
                    break
                read += n
                if done:
                    self.state = ParserState.body if self.has_body() else ParserState.done

            elif self.state == ParserState.body:
                length = self.headers.get_int('content-length', 0)
                remaining = length - len(self.body)
                if remaining <= 0:
                    self.state = ParserState.done
                    break
                to_read = min(remaining, len(currentdata))
                if to_read == 0:
                    break
                self.body += currentdata[:to_read]
                read += to_read
                if len(self.body) == length:
                    self.state = ParserState.done

            elif self.state == ParserState.done:
                break
        return read

ERROR_BAD_START_LINE = ValueError('bad start line')
ERROR_MALFORMED_REQUEST_LINE = ValueError('malformed request line')
ERROR_UNSUPPORTED_HTTP_VERSION = ValueError('unsupported http version')
SEPARATOR = b'\r\n'

def prase_request_line(b: bytes):
    idx = b.find(SEPARATOR)
    if idx == -1:
        return None, 0, None
    startline = b[:idx]
    read = idx + len(SEPARATOR)
    parts = startline.split(b' ')
    if len(parts) != 3:
        return None, 0, ERROR_MALFORMED_REQUEST_LINE
    http_parts = parts[2].split(b'/')
    if len(http_parts) != 2 or http_parts[0] != b'HTTP':
        return None, 0, ERROR_UNSUPPORTED_HTTP_VERSION
    rl = RequestLine(
        method=parts[0].decode(),
        request_target=parts[1].decode(),
        http_version=http_parts[1].decode()
    )
    return rl, read, None

def request_from_reader(reader) -> Request:
    request = Request()
    buf = bytearray(2048)
    buf_len = 0

    while not request.done():
        data = reader.read(len(buf) - buf_len)
        if not data:
            if request.state == ParserState.body and len(request.body) < request.headers.get_int('content-length', 0):
                raise ValueError('body shorter than content-length')
            elif not request.done():
                raise RuntimeError('connection closed before request completed')
            break

        n = len(data)
        buf[buf_len:buf_len+n] = data
        buf_len += n
        readn = request.prase(buf[:buf_len])
        buf[:buf_len-readn] = buf[readn:buf_len]
        buf_len -= readn

    if request.body:
        request.body = request.body.decode('utf-8')

    return request