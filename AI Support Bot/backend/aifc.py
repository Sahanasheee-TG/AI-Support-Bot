# Minimal aifc module replacement for Python 3.13 compatibility
# This is a workaround for speech_recognition compatibility

class Error(Exception):
    pass

def open(*args, **kwargs):
    raise Error("AIFC format not supported in this environment")