import unittest
from header import Headers

class TestHeader(unittest.TestCase):
    def test_header(self):
        headers = Headers()
        data = b'HOST: localhost:42069\r\nFooFoo:   barbar\r\n\r\n'
        
        n , done ,err = headers.prase(data)
        self.assertIsNotNone(headers)
        host, ok = headers.get('Host')
        self.assertEqual('localhost:42069',host)
        self.assertTrue(ok)

        FooFoo, ok = headers.get('FooFoo')
        self.assertEqual('barbar',FooFoo)
        self.assertTrue(ok)
        
        _, ok = headers.get('missingkey')
        self.assertFalse(ok)
        self.assertEqual(len(data),n)
        self.assertTrue(done)

        headers = Headers()
        data  = b'          Host : localhost:42069          \r\n\r\n'
        n , done ,err = headers.prase(data)
        self.assertIsNotNone(headers)
        self.assertEqual(0,n)
        self.assertFalse(done)

        headers = Headers()
        data  = b'H@st: localhost:42069\r\n\r\n'
        n , done ,err = headers.prase(data)
        self.assertIsNotNone(headers)
        self.assertEqual(0,n)
        self.assertFalse(done)

        headers = Headers()
        data  = b'Host: localhost:42069\r\nHost: localhost:42069\r\n\r\n'
        n , done ,err = headers.prase(data)
        self.assertIsNotNone(headers)

        host, ok = headers.get('Host')
        self.assertEqual('localhost:42069,localhost:42069',host)
        self.assertTrue(ok)
        self.assertEqual(len(data),n)
        self.assertTrue(done)

if __name__ == '__main__':
    unittest.main()