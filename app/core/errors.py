"""Domain errors. They know nothing about HTTP."""


class LibraryError(Exception):
    code = "library_error"


class BookNotFound(LibraryError): code = "book_not_found"
class LoanNotFound(LibraryError): code = "loan_not_found"
class NoCopies(LibraryError): code = "no_copies"
class LoanLimit(LibraryError): code = "loan_limit"
class AlreadyConfirmed(LibraryError): code = "already_confirmed"
class FileTooBig(LibraryError): code = "file_too_big"
class FileTypeNotAllowed(LibraryError): code = "file_type_not_allowed"
class UnreadableFile(LibraryError): code = "unreadable_file"
class LLMFailed(LibraryError): code = "llm_failed"
class LLMTimeout(LibraryError): code = "llm_timeout"
