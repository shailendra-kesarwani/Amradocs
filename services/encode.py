import base64

class Encode:
    def encode(string):
        return base64.b64encode(string.encode('ascii')).decode('ascii')

    def decode(bytes):
        return base64.b64decode(bytes.encode('ascii')).decode('ascii')