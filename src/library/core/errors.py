class LibraryError(Exception):
    status = 400


class NotFound(LibraryError):
    status = 404


class Unavailable(LibraryError):
    status = 409


class LLMError(LibraryError):
    status = 502
