import logging
import sys
from termcolor import colored

class Logger:
    @staticmethod
    def info(msg):
        print(f"[{colored('*', 'cyan')}] {msg}")

    @staticmethod
    def success(msg):
        print(f"[{colored('+', 'green')}] {msg}")

    @staticmethod
    def warning(msg):
        print(f"[{colored('!', 'yellow')}] {msg}")

    @staticmethod
    def error(msg):
        print(f"[{colored('x', 'red')}] {msg}")

    @staticmethod
    def debug(msg):
        # In a real app, check verbosity level
        if "--debug" in sys.argv:
            print(f"[{colored('D', 'blue')}] {msg}")

    @staticmethod
    def data(msg):
        print(f"    {msg}")

logger = Logger()
