import sys

class Logger:
    def __init__(self):
        pass
    def debug(self, msg):
        print(f'DEBUG: {msg}', file=sys.stderr)