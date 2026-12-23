"""One type per way an import can fail. Messages never hold a value of the exports."""


class ImportFailed(Exception):
    pass


class UnreadableExport(ImportFailed):
    pass


class UnsafeOutput(ImportFailed):
    pass


class UploadFailed(ImportFailed):
    pass
