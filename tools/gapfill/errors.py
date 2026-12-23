"""Ways the gap fill can fail on top of those of the CSV import. No values of the dumps."""

from tools.csv_import.errors import ImportFailed


class UnreadableDump(ImportFailed):
    pass


class NothingRecovered(ImportFailed):
    pass


class EmptyRange(ImportFailed):
    pass
