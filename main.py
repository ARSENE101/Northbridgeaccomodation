from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from data.repository import AccommodationRepository
from logic.accommodation_service import AccommodationService
from ui.main_window import MainWindow


def main() -> int:
    # QApplication owns the desktop event loop. Every PyQt program needs one
    # before any windows or widgets can be created.
    app = QApplication(sys.argv)

    # The app is split into three layers:
    # 1. Repository: reads and writes CSV data.
    # 2. Service: applies accommodation rules.
    # 3. Window: displays the PyQt interface.
    # Keeping those separate makes the code easier to test and explain.
    service = AccommodationService(AccommodationRepository())
    window = MainWindow(service)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
