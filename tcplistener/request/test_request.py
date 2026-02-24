import unittest
from request import request_from_reader
class ChunkReader:
    def __init__(self,data:str,num_bytes_per_read:int):
        self.data = data.encode('utf-8')
        self.num_bytes_per_read = num_bytes_per_read
        self.pos = 0

    def read(self,size :int = -1)->bytes:
        if self.pos >= len(self.data):
            return b''
        max_read = self.num_bytes_per_read
        if size != -1:
            max_read = min(max_read,size)
        end = min(self.pos + max_read,len(self.data))
        chunk = self.data[self.pos:end]
        self.pos = end
        return chunk

    def read_all_bytes(self)->bytes:
        result = b''
        while True:
            chunk = self.read()
            if not chunk:
                break
            result += chunk
        return result

class TestRequestFromReader(unittest.TestCase):
    def test_good_set_root(self):
        reader = ChunkReader('GET / HTTP/1.1\r\nHost: localhost\r\n\r\n',3)
        r = request_from_reader(reader)
        self.assertEqual('GET',r.request_line.method)
        self.assertEqual('1.1',r.request_line.http_version)
        self.assertEqual('/',r.request_line.request_target)

    def test_good_get_with_path(self):
        reader = ChunkReader('GET /coffee HTTP/1.1\r\nHost: localhost\r\n\r\n',1)
        r = request_from_reader(reader)
        self.assertEqual('GET',r.request_line.method)
        self.assertEqual('1.1',r.request_line.http_version)
        self.assertEqual('/coffee',r.request_line.request_target)

    def test_parse_headers(self):
        reader = ChunkReader('GET / HTTP/1.1\r\nHOST: localhost:42069\r\nUser-Agent: curl/7.81.0\r\nAccept: */*\r\n\r\n',3)
        r = request_from_reader(reader)
        self.assertEqual('GET',r.request_line.method)
        self.assertEqual('1.1',r.request_line.http_version)
        self.assertEqual('/',r.request_line.request_target)

        host, ok = r.headers.get('HOST')
        self.assertEqual('localhost:42069',host)
        self.assertTrue(ok)

        useragent, ok = r.headers.get('User-Agent')
        self.assertEqual('curl/7.81.0',useragent)
        self.assertTrue(ok)

        accept, ok = r.headers.get('Accept')
        self.assertEqual('*/*',accept)
        self.assertTrue(ok)
    
    def test_malformed_header(self):
        reader = ChunkReader('GET / HTTP/1.1\r\nHOST localhost:42069\r\n\r\n',3)
        with self.assertRaises(ValueError):
            request_from_reader(reader)
    
    def test_parse_body(self):
        reader = ChunkReader('POST / HTTP/1.1\r\nHOST: localhost:42069\r\nContent-Length: 13\r\n\r\nhelloworld!\n ',1)
        r = request_from_reader(reader)
        self.assertEqual('POST',r.request_line.method)
        self.assertEqual('1.1',r.request_line.http_version)
        self.assertEqual('/',r.request_line.request_target)

        host, ok = r.headers.get('HOST')
        self.assertEqual('localhost:42069',host)
        self.assertTrue(ok)

        contentlength, ok = r.headers.get('Content-Length')
        self.assertEqual('13',contentlength)
        self.assertTrue(ok)
        self.assertEqual('helloworld!\n ',r.body)
    
    def test_short_body(self):
        reader = ChunkReader('POST /submit HTTP/1.1\r\nHOST: localhost:42069\r\nContent-Length: 20\r\n\r\npartial content\n',3)
        with self.assertRaises(ValueError):
            request_from_reader(reader)
    
if __name__ == '__main__':
    unittest.main()