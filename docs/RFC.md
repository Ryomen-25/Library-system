# RFC: Library Assistant

## Problem
Members ask the desk the same questions (hours, fines, rules) and must visit to request a book.

## Goals
- Answer questions from the library's own documents.
- Let a member request a loan; a librarian confirms it.

## Non-goals
- Paying fines, buying books, recommending outside the catalogue, user accounts (for now).

## Requirements
| Requirement | Source |
|---|---|
| Answers come only from library documents; otherwise say "I don't know" | Session 1 attempts |
| A loan needs a librarian's confirmation | Librarian |
| Max 3 loans per member | data/docs/borrowing.md |
| Accept PDF, TXT, MD documents only | Staff, security |

## Constraints: who can be harmed
- Member: a wrong fine or closing day costs money or a wasted trip.
- Other members: an unchecked loan blocks a copy they need.
- Library: uploaded files are untrusted; keys must never reach git.

## The action the model must not do alone
Lending a book. The API only creates a `pending` request; confirmation is a separate staff step.
(No staff authentication yet, so this is not secure enough for production.)

## Layers
`api -> services -> providers`; all may use `core`. Calls go one way. Prompts are text files.

## API contract
| Method | Endpoint | Success | Errors |
|---|---|---|---|
| GET | /health | 200 | - |
| GET | /books?q= | 200 | 422 |
| POST | /loans | 201 pending | 404 unknown book, 409 no copies or limit, 422 |
| POST | /loans/{id}/confirm | 200 | 404, 409 already confirmed |
| POST | /chat | 200 | 422, 502 LLM failed, 504 LLM timeout |
| POST | /documents | 201 | 413 too big, 415 type, 422 empty or unreadable |

Every error: `{"error": {"code": "...", "message": "..."}}`

## Known limits
Loans live in memory and reset on restart. /chat sends the built-in documents whole; search comes later.
