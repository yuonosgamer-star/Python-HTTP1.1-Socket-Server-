import sys
sys.path.append("c:/Users/User/Desktop/http/tcplistener")
from response.response import get_default_headers
from response.response import ResponseWriter
from request.request import request_from_reader
from response.response import StatueCode

class SocketReader:
    def __init__(self, sock):
        self.sock = sock
    def read(self,size=-1):
        return self.sock.recv(size if size != -1 else 1024)

def run_connection(server,conn):
        

        try:
            try:
                reader = SocketReader(conn)
                request = request_from_reader(reader)
            except Exception:
                ResponseWriter.write_statue_line(conn,StatueCode.BAD_REQUEST)
                ResponseWriter.write_headers(conn,get_default_headers(0))
                return
            
            writer = ResponseWriter(conn)
            server.handler(writer,request)

        finally:
            conn.close()