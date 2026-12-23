import pytest

from tests.python.history_home import History
from tests.python.website import Website, connect, reset_tables


@pytest.fixture(scope="module")
def website(tmp_path_factory):
    site = Website(tmp_path_factory.mktemp("site"))
    yield site
    site.stop()


@pytest.fixture
def database():
    connection = connect()
    reset_tables(connection)
    yield connection
    connection.close()


@pytest.fixture
def history(tmp_path):
    history = History(tmp_path)
    yield history
    history.stop()
