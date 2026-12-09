"""Запуск: python -m config_tool -i input.cfg -o output.xml"""

import sys

from config_tool.cli import main

if __name__ == "__main__":
    sys.exit(main())
