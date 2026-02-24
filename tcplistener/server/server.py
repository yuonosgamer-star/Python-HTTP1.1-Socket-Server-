import hashlib
import socket
import sys
import ssl
sys.path.append("c:/Users/User/Desktop/http/tcplistener")
import threading
#from response.response import Response
#from request.request import request_from_reader
from response.response import StatueCode
from response.response import get_default_headers
import signal
from response.runconnection import run_connection
from headers.header import Headers

def respond400():
    return b'''<html>
  <head>
    <title>400 Bad Request</title>
  </head>
  <body>
    <h1>Bad Request</h1>
    <p>Your request honestly kinda sucked.</p>
  </body>
</html>'''

def respond200():
    return b'''<html>
  <head>
    <title>200 Ok</title>
  </head>
  <body>
    <h1>Success</h1>
    <p>Your request was an absolute banger.</p>
  </body>
</html>'''

def respond500():
    return b'''<html>
  <head>
    <title>500 Internal Server Error</title>
  </head>
  <body>
    <h1>Internal Server Error</h1>
    <p>Okay, you know what? This one is on me.</p>
  </body>
</html>'''

class Server:
    def __init__(self,port,handler):
        self.port = port
        self._close = False
        self.handler = handler
        self._sock = None

    def _shutdown(self, *args):
        self._close = True
        if self._sock:
            self._sock.close()

    def serve(self):
        self._sock = socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(('0.0.0.0', self.port))
        self._sock.listen()
        self._sock.settimeout(1.0)
        print(f'Server started on port {self.port}')

        # إيقاف Ctrl + C
        signal.signal(signal.SIGINT,self._shutdown)
        signal.signal(signal.SIGTERM,self._shutdown)
        
        print('WAITING FOR CONNECTION...')
        while not self._close:
            try:
                conn, addr = self._sock.accept()
                print('ACCEPTED', addr)
                t = threading.Thread(
                    target=run_connection,
                    args=(self,conn),
                    daemon=True
                )
                t.start()
                print('DISCONNECTED', addr)
                print('WAITING FOR CONNECTION...')
            except socket.timeout:
                continue
            except OSError as e:
                print('ACCEPT ERROR:', e)
                break
        print('Server gracefully stopped')

def handler(writer,req):
    headers = get_default_headers(0)
    body = respond200()
    statue = StatueCode.OK
    target = req.request_line.request_target
        
    if  target == '/yourproblem':
        body = respond400()
        statue = StatueCode.BAD_REQUEST
    elif target == '/myproblem':
        body = respond500()
        statue = StatueCode.INTERNAL_SERVER_ERROR
    elif target.startswith('/httpbin/stream'):
        host = 'httpbin.org'
        path = target[len('/httpbin/'):]

        sock = socket.create_connection((host,443))
        ctx = ssl.create_default_context()
        ssock = ctx.wrap_socket(sock, server_hostname=host)

        req_bytes = (
            f'GET /{path} HTTP/1.1\r\n'
            f'HOST: {host}\r\n'
            f'Connection: close\r\n\r\n'
        ).encode()

        ssock.sendall(req_bytes)

        headers.delete('content-length')
        headers.set('Transfer-Encoding', 'chunked')
        headers.replace('Content-Type', 'text/plain')

        writer.write_statue_line(statue)
        writer.write_headers(headers)
        
        buffer = b''

        while b'\r\n\r\n' not in buffer:
            buffer += ssock.recv(1)
        fullbody = b''
        while True:
            data = ssock.recv(32)
            if not data:
                break
            size = f'{len(data):x}\r\n'.encode()
            fullbody += data
            writer.write_body(size)
            writer.write_body(data)
            writer.write_body(b'\r\n')
        writer.write_body(b'0\r\n\r\n')
        tailers = Headers()
        out = hashlib.sha256(fullbody)
        
        tailers.set('X-Content-SHA256',out.hexdigest())
        tailers.set('X-Content-Length',str(len(fullbody)))
        writer.write_headers(tailers)
        ssock.close()

        return None
    elif target == '/video':
        with open('assests/VID-20251227-WA0021.mp4','rb') as f:
            video = f.read()
        headers.replace('Content-Type','video/mp4')
        headers.replace('Content-Length',str(len(video)))
            
        writer.write_statue_line(statue)
        writer.write_headers(headers)
        writer.write_body(video)

        return
            

    headers.replace('Content-Length',str(len(body)))
    
    writer.write_statue_line(statue)
    writer.write_headers(headers)
    writer.write_body(body)
    
def main():
    server = Server(port=42069,handler=handler)
    server.serve()

if __name__ == '__main__':
    main()