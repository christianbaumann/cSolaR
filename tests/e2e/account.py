"""Empties the test database and creates one account with tools/create_user.php."""

import sys

from tests.python.portal import set_password
from tests.python.website import connect, reset_tables


def main(name, password):
    database = connect()
    reset_tables(database)
    set_password(database, name, password)
    database.close()


if __name__ == "__main__":
    main(*sys.argv[1:])
