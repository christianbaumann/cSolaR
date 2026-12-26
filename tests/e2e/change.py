"""What happens to the test database beside the page: time passes, another member acts."""

import sys

from tests.python.portal import set_password
from tests.python.website import connect, rows


def age_values(database, seconds):
    with database.cursor() as cursor:
        cursor.execute("UPDATE live SET time = time - INTERVAL %s SECOND", (int(seconds),))


def choose_layouts(database, name, phone, desktop):
    """Another account with its chosen layouts."""
    set_password(database, name)
    sql = "INSERT INTO preferences (user, flow_phone, flow_desktop) VALUES (%s, %s, %s)"
    rows(database, sql, name, phone, desktop)


def main(change, *values):
    database = connect()
    changes = {"age": age_values, "password": set_password, "choice": choose_layouts}
    changes[change](database, *values)
    database.close()


if __name__ == "__main__":
    main(*sys.argv[1:])
