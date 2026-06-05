import sys
import os

# Pastikan root project ada di sys.path agar semua import module berjalan
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from gui.main_window import MainWindow


def main():
    app = MainWindow()
    app.mainloop()


if __name__ == '__main__':
    main()