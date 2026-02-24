from enum import IntEnum
import sys
sys.path.append("c:/Users/User/Desktop/http/tcplistener")
from headers.header import Headers

class StatueCode(IntEnum):
    OK = 200
    BAD_REQUEST = 400
    INTERNAL_SERVER_ERROR = 500

class HandlerError(Exception):
    def __init__(self,statuecode:StatueCode,message:str):
        self.statuecode = statuecode
        self.message = message

def get_default_headers(content_len:int)->Headers:
        h = Headers()
        h.set('Content-Length',content_len)
        h.set('Connection','close')
        h.set('Content-Type','text/html')
        return h
class ResponseWriter:
    def __init__(self,conn):
        self.conn = conn
    
    def write_headers(self,headers:Headers):
        b = b''
        for i, j in headers.headers.items():
            b += f'{i}: {j}\r\n'.encode()
        b += b'\r\n'
        
        self.conn.sendall(b)

    
    def write_statue_line(self,statuecode:StatueCode):
        if statuecode == StatueCode.OK:
            line = 'HTTP/1.1 200 OK\r\n'
        elif statuecode == StatueCode.BAD_REQUEST:
            line = 'HTTP/1.1 400 Bad Request\r\n'
        elif statuecode == StatueCode.INTERNAL_SERVER_ERROR:
            line = 'HTTP/1.1 500 Internal Server Error'
        else:
            raise ValueError('unrecognaized statues code')
        self.conn.sendall(line.encode())

    def write_body(self,body:bytes):
        self.conn.sendall(body)

    def send_response(self,sock,body:bytes,statuecode = StatueCode.OK):
        self.write_statue_line(sock,statuecode)

        headers = self.get_default_headers(len(body))
        self.write_headers(sock,headers)
        
        sock.sendall(body)

