from __future__ import annotations

import logging

from eddtech.app.menus import run_main_menu
from eddtech.app.seed import build_facade_with_seed


def main() -> None:
    """
    The console application shall be started with seeded data and main menu.
    """
    logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")
    facade = build_facade_with_seed()
    try:
        run_main_menu(facade)
    except KeyboardInterrupt:
        print("\nInterrupted. Goodbye.", flush=True)


if __name__ == "__main__":
    main()
