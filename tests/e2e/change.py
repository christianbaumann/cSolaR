"""What happens to the test database while a page is open: time passes, a password changes."""

import sys

from tests.python.portal import set_password
from tests.python.website import connect


def age_values(database, seconds):
    with database.cursor() as cursor:
        cursor.execute("UPDATE live SET time = time - INTERVAL %s SECOND", (int(seconds),))


def main(change, *values):
    database = connect()
    {"age": age_values, "password": set_password}[change](database, *values)
    database.close()


if __name__ == "__main__":
    main(*sys.argv[1:])
