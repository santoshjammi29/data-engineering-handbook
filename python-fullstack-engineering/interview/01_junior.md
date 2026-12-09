# Junior Python & Full-Stack Data Engineer Interview Bank (`Q001` – `Q060`)

> 60 foundational questions covering Python 3.11+ semantics, `Decimal` financial math, collections, files, Git, and systematic debugging.

---

### Q001: Why must binary `float` never be used for banking balances or currency math?
- **Answer:** IEEE 754 binary floats cannot represent base-10 fractions like `0.1` or `0.2` exactly (`0.1 + 0.2 == 0.30000000000000004`). Use `decimal.Decimal` initialized from strings or integer minor units.
- **Production / Banking Note:** In double-entry ledgers, penny drift breaks trial balances (`SUM(debits) == SUM(credits)`).

### Q002: Why is `Decimal('0.10')` safe while `Decimal(0.10)` is a bug?
- **Answer:** `Decimal(0.10)` first creates an imprecise binary float and converts its exact binary approximation (`0.10000000000000000555...`). Always pass strings (`Decimal('0.10')`) or integers.
- **Production / Banking Note:** Use `.quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN)` for currency rounding.

### Q003: What is Banker's Rounding (`ROUND_HALF_EVEN`) and why do financial systems prefer it?
- **Answer:** When a value is exactly halfway (e.g., `2.5` or `3.5`), `ROUND_HALF_EVEN` rounds to the nearest even digit (`2` and `4`), eliminating systematic upward bias across millions of transactions.
- **Production / Banking Note:** Contrast with `ROUND_HALF_UP`, which skews aggregate sums upward over large ledgers.

### Q004: What is the difference between `is` and `==` in Python?
- **Answer:** `==` checks value equality (`__eq__`), whereas `is` checks object identity (`id(a) == id(b)`). Use `is` strictly for singletons like `None`, `True`, and `False`.
- **Production / Banking Note:** Never use `is` for strings or integers because small-integer/string interning is an implementation detail.

### Q005: Why are mutable default arguments like `def append_tx(tx, items=[]):` dangerous?
- **Answer:** Default argument objects are evaluated once at function definition time, not per call, so every call shares and mutates the same list.
- **Production / Banking Note:** Use `items: list[str] | None = None` and initialize `items = [] if items is None else list(items)`.

### Q006: Explain the difference between `list`, `tuple`, `set`, and `dict` with average lookup complexity.
- **Answer:** `list` is mutable/ordered (`O(n)` membership); `tuple` is immutable/hashable if elements are hashable; `set` and `dict` are hash tables with `O(1)` average lookup.
- **Production / Banking Note:** Use `set` for membership checks over large account allowlists instead of scanning a `list`.

### Q007: What is the difference between shallow copy (`copy.copy`) and deep copy (`copy.deepcopy`)?
- **Answer:** Shallow copy duplicates the outer container but shares references to nested mutable objects; `deepcopy` recursively duplicates nested objects as well.
- **Production / Banking Note:** Immutable frozen dataclasses avoid defensive-copy bugs altogether.

### Q008: How do `list` comprehensions differ from generator expressions?
- **Answer:** List comprehensions (`[x for x in data]`) materialize all elements in RAM immediately; generator expressions (`(x for x in data)`) yield items lazily with `O(1)` memory.
- **Production / Banking Note:** Use generators when streaming multi-GB CSV/JSONL banking extracts.

### Q009: Why is `datetime.now(UTC)` preferred over `datetime.utcnow()` in Python 3.11+?
- **Answer:** `datetime.utcnow()` returns a timezone-naive object (deprecated in Python 3.12+) that can silently mix with local times. `datetime.now(UTC)` is explicitly timezone-aware.
- **Production / Banking Note:** Always store UTC timestamps in ISO-8601 format (`2026-04-01T12:00:00Z`).

### Q010: Why should `business_date: date` be stored separately from `processed_at: datetime`?
- **Answer:** A payment processed at `00:15 UTC` may belong to the previous accounting `business_date` (or a value date in another timezone). Deriving business dates from UTC timestamps causes EOD cutoff errors.
- **Production / Banking Note:** Explicitly separate accounting/value date from system ingestion time.

### Q011: What does a `with` statement (context manager) guarantee?
- **Answer:** It guarantees deterministic resource cleanup (`__exit__`) — closing files, sockets, locks, or DB sessions — even if an exception is raised inside the block.
- **Production / Banking Note:** Never rely on garbage collection (`__del__`) to release file descriptors.

### Q012: Why is `pathlib.Path` preferred over `os.path` string manipulation?
- **Answer:** `pathlib.Path` provides object-oriented, cross-platform path joining (`/`), suffix/stem inspection, and safe containment checks (`target.resolve().is_relative_to(base)`).
- **Production / Banking Note:** Always validate user-supplied filenames with `is_relative_to()` to stop path traversal.

### Q013: What is the difference between `str` and `bytes` in Python 3?
- **Answer:** `str` is a sequence of Unicode code points; `bytes` is a sequence of raw 8-bit integers (`0..255`). Convert explicitly via `.encode('utf-8')` and `.decode('utf-8')`.
- **Production / Banking Note:** Always specify `encoding='utf-8'` when calling `open()` or `Path.read_text()`.

### Q014: Why should you never write a bare `except:` or `except Exception: pass`?
- **Answer:** Bare `except:` catches `KeyboardInterrupt` and `SystemExit`; swallowing exceptions hides bugs and data corruption. Catch specific exception types and log or re-raise with context (`raise DomainError(...) from exc`).
- **Production / Banking Note:** Exception chaining (`from exc`) preserves the root-cause traceback.

### Q015: What is the purpose of `try / except / else / finally`?
- **Answer:** `else` runs only if no exception occurred in `try` (keeping the `try` block minimal); `finally` always runs for cleanup regardless of success or error.
- **Production / Banking Note:** Keep `try` blocks narrow so you don't accidentally catch unrelated errors.

### Q016: How does Python's `dict` preserve insertion order, and since which version?
- **Answer:** Since Python 3.7 (language guarantee), `dict` preserves insertion order using a compact hash table layout.
- **Production / Banking Note:** Do not rely on `set` ordering — sets remain unordered.

### Q017: What does `dict.get(key, default)` do vs `dict.setdefault(key, default)`?
- **Answer:** `get()` returns `default` without modifying the dict; `setdefault()` inserts `default` into the dict if `key` is missing. For grouping, `collections.defaultdict(list)` is cleaner.
- **Production / Banking Note:** Avoid mutating a dict while iterating over it directly.

### Q018: When should you use `collections.Counter` and `collections.deque`?
- **Answer:** `Counter` tallies frequencies in `O(n)` (e.g., error codes per batch); `deque` gives `O(1)` appends and pops from both ends (e.g., bounded sliding windows via `maxlen`).
- **Production / Banking Note:** `list.pop(0)` is `O(n)` and degrades under large queues.

### Q019: Explain `*args` and `**kwargs` in function signatures.
- **Answer:** `*args` collects extra positional arguments into a `tuple`; `**kwargs` collects extra keyword arguments into a `dict`. Use `/` (positional-only) and `*` (keyword-only) to make APIs explicit.
- **Production / Banking Note:** Keyword-only flags (`*, strict: bool = True`) prevent positional-argument mixups.

### Q020: What is the difference between `sort()` and `sorted()`?
- **Answer:** `list.sort()` mutates the list in place and returns `None`; `sorted(iterable)` works on any iterable and returns a new sorted `list` without mutating the input.
- **Production / Banking Note:** Both use Timsort (`O(n log n)` worst-case, stable).

### Q021: How do `any()` and `all()` behave on empty iterables and short-circuiting?
- **Answer:** Both short-circuit as soon as the result is known. `any([])` is `False`; `all([])` is `True` (vacuous truth).
- **Production / Banking Note:** Guard `all(checks)` with a non-empty check if an empty input should fail validation.

### Q022: What is the difference between `enumerate()` and `range(len(x))`?
- **Answer:** `enumerate(items, start=1)` yields `(index, value)` pairs cleanly across any iterable (including generators) without manual indexing.
- **Production / Banking Note:** Pair with `zip(a, b, strict=True)` in Python 3.10+ to catch mismatched lengths.

### Q023: Why is `zip(a, b, strict=True)` safer than plain `zip(a, b)`?
- **Answer:** Plain `zip` silently truncates to the shortest iterable, hiding missing rows or misaligned columns; `strict=True` raises `ValueError` on length mismatch.
- **Production / Banking Note:** Critical when pairing financial accounts with balance arrays.

### Q024: What does `if __name__ == '__main__':` do?
- **Answer:** It ensures script entrypoint code executes only when run directly (`python script.py`), not when the module is imported by tests or other modules.
- **Production / Banking Note:** Allows clean unit testing of CLI helper functions.

### Q025: How do Python truthiness rules treat `0`, `Decimal('0.00')`, `''`, `[]`, and `None`?
- **Answer:** All of them evaluate to `False`. When checking for missing optional numeric values, always test `if amount is None:` rather than `if not amount:`, because `Decimal('0.00')` is a valid zero balance!
- **Production / Banking Note:** A classic banking bug is treating a `0.00` balance as missing.

### Q026: What is string interning and why is `''.join(parts)` faster than `+=` in a loop?
- **Answer:** Strings are immutable, so repeated `+=` in a loop can allocate new copies (`O(n^2)` worst case); `''.join(parts)` computes total length once and copies in `O(n)`.
- **Production / Banking Note:** Use f-strings for readable interpolation and `join` for large concatenations.

### Q027: How do you safely parse CSV files containing quoted commas and currency amounts?
- **Answer:** Use `csv.DictReader` with `newline=''` and `encoding='utf-8'`, parsing monetary strings straight into `Decimal` rather than `float` or naive `.split(',')`.
- **Production / Banking Note:** Never parse CSVs with `line.split(',')` — quoted descriptions with commas break it.

### Q028: How do you serialize and deserialize `Decimal` and `datetime` safely with `json`?
- **Answer:** Standard `json.dumps` raises `TypeError` on `Decimal`/`datetime`. Serialize `Decimal` as string (`str(d)`) and `datetime` as `.isoformat()`, and parse back with `parse_float=Decimal` or Pydantic v2.
- **Production / Banking Note:** Passing `parse_float=Decimal` to `json.loads` prevents float precision loss.

### Q029: Why must `xml.etree.ElementTree` be replaced or hardened (`defusedxml`) for untrusted XML?
- **Answer:** Standard XML parsers can be vulnerable to XXE (External Entity) and Billion Laughs entity-expansion DoS attacks. Use `defusedxml` when parsing external ISO 20022/SWIFT XML payloads.
- **Production / Banking Note:** Always cap maximum input payload size before parsing.

### Q030: How does Python's `re.compile()` improve performance and what is catastrophic backtracking (ReDoS)?
- **Answer:** `re.compile()` caches compiled regex bytecode; nested quantifiers like `(a+)+$` cause exponential backtracking on crafted inputs, freezing the CPU.
- **Production / Banking Note:** Keep validation regexes anchored and linear-time (e.g., `^[A-Z]{3}$`).

### Q031: Explain Python's LEGB scope resolution rule.
- **Answer:** Python resolves names in order: **L**ocal -> **E**nclosing -> **G**lobal -> **B**uilt-in. Rebinding an enclosing/global name requires `nonlocal` or `global` (avoid `global` in production).
- **Production / Banking Note:** Shadowing built-ins like `list`, `id`, or `sum` causes subtle bugs.

### Q032: What is a virtual environment (`.venv`) and why does `uv` improve over bare `pip`?
- **Answer:** A `.venv` isolates project dependencies from system Python. `uv` resolves and installs locked dependency graphs (`uv.lock`) 10x–100x faster with deterministic hashes.
- **Production / Banking Note:** Always run commands via `uv run` in CI and local development.

### Q033: What is the difference between `pyproject.toml` and `uv.lock`?
- **Answer:** `pyproject.toml` declares direct dependency constraints and tool config (`ruff`, `mypy`, `pytest`); `uv.lock` pins exact transitive versions and cryptographic hashes for reproducible builds.
- **Production / Banking Note:** Commit `uv.lock` for applications and tracks; use `uv sync --locked` in CI.

### Q034: How do you debug a failing Python script systematically without scattering `print()` statements?
- **Answer:** Use `breakpoint()` (`pdb` commands `n`, `s`, `c`, `p`, `w`), structured logging (`logging`/`structlog`), and minimal reproducible `pytest` cases.
- **Production / Banking Note:** Never leave `breakpoint()` or raw `print()` statements in committed code.

### Q035: What is the difference between `git merge`, `git rebase`, and `git cherry-pick`?
- **Answer:** `merge` preserves branch history with a merge commit; `rebase` replays commits linearly onto a new base (never rebase shared/pushed `main`); `cherry-pick` copies a specific commit.
- **Production / Banking Note:** Use `git status` and `git diff` before every commit to prevent leaking `.env` files.

### Q036: How do you undo a local commit without losing your working changes in Git?
- **Answer:** `git reset --soft HEAD~1` moves the branch pointer back one commit while keeping changes staged; `git revert <sha>` safely creates an inverse commit on shared branches.
- **Production / Banking Note:** Never `git push --force` to `main`.

### Q037: What is the difference between `logging` levels (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`)?
- **Answer:** `DEBUG` is verbose dev detail; `INFO` tracks normal lifecycle milestones; `WARNING` flags recoverable anomalies; `ERROR` marks failed operations; `CRITICAL` indicates system-wide failure.
- **Production / Banking Note:** Use lazy formatting `logger.info('tx=%s', tx_id)` or structured fields (`structlog`) and scrub PII.

### Q038: Why is `f-string` logging (`logger.debug(f'...')`) suboptimal for disabled log levels?
- **Answer:** An f-string evaluates eagerly even when `DEBUG` logging is disabled, wasting CPU and memory. Pass structured keyword args (`structlog`) or `%s` placeholders.
- **Production / Banking Note:** Structured JSON logs make Datadog/Loki/Log Analytics queries fast and exact.

### Q039: What happens when you mutate a list while iterating over it?
- **Answer:** Removing or inserting elements shifts indices, causing skipped items or `IndexError`. Iterate over a copy (`items[:]`) or build a new filtered list via comprehension.
- **Production / Banking Note:** Same rule applies to `dict`: iterate over `list(d.keys())` if deleting keys.

### Q040: Explain slicing (`seq[start:stop:step]`) and negative indexing.
- **Answer:** `start` is inclusive, `stop` is exclusive; negative indices count from the end (`seq[-1]` is last element); out-of-range slices clamp safely without raising `IndexError`.
- **Production / Banking Note:** `seq[::-1]` creates a reversed shallow copy.

### Q041: What is tuple unpacking and starred assignment (`first, *middle, last = items`)?
- **Answer:** Python unpacks iterables cleanly into named variables; `*middle` captures zero or more remaining items into a list.
- **Production / Banking Note:** Improves readability over cryptic `row[0]`, `row[1]`, `row[-1]` indexing.

### Q042: How do `set` operations (`|`, `&`, `-`, `^`) simplify reconciliation checks?
- **Answer:** Union (`|`), intersection (`&`), difference (`-`), and symmetric difference (`^`) find missing or extra IDs between two extracts in `O(n)` time.
- **Production / Banking Note:** `gl_ids - subledger_ids` immediately isolates unmatched GL references.

### Q043: What makes an object hashable in Python?
- **Answer:** It implements `__hash__` (constant over its lifetime) and `__eq__` such that `a == b` implies `hash(a) == hash(b)`. Immutable types (`int`, `str`, `tuple` of immutables, frozen dataclasses) are hashable; `list`/`dict`/`set` are not.
- **Production / Banking Note:** Only hashable objects can be `dict` keys or `set` members.

### Q044: What is the difference between `isinstance(x, cls)` and `type(x) is cls`?
- **Answer:** `isinstance` respects inheritance and `ABC`/`Protocol` registrations (`isinstance(True, int)` is `True`!); `type(x) is cls` checks exact class identity only.
- **Production / Banking Note:** Watch out for `bool` being a subclass of `int` in Python!

### Q045: Why is `bool` a subclass of `int` in Python, and what bug can it cause?
- **Answer:** `True == 1` and `False == 0` for historical reasons, so `isinstance(True, int)` is `True` and `{1: 'a', True: 'b'}` collides to one key!
- **Production / Banking Note:** Check `isinstance(x, bool)` explicitly before `isinstance(x, int)` in strict validators.

### Q046: How does Python handle integer overflow?
- **Answer:** Python `int` has arbitrary precision and never overflows like C `int64`, though NumPy/Arrow/Polars `Int64` columns DO have fixed bit widths and can overflow.
- **Production / Banking Note:** Always check integer bit widths when moving minor-unit amounts into Arrow/SQL.

### Q047: What is the difference between `/` and `//` division operators?
- **Answer:** `/` always performs true floating-point division (`5 / 2 == 2.5`); `//` performs floor division toward negative infinity (`-5 // 2 == -3`, not `-2`).
- **Production / Banking Note:** Use `divmod(total_cents, 100)` or `Decimal` for exact financial splits.

### Q048: How do you safely read environment variables with defaults and validation?
- **Answer:** Avoid raw `os.environ['KEY']` scattered across files; centralize config in a Pydantic `BaseSettings` class that validates types, required secrets, and defaults at startup.
- **Production / Banking Note:** Fail fast at boot if a required secret or DB URL is missing.

### Q049: What is a `NamedTuple` vs a `@dataclass(frozen=True)`?
- **Answer:** `NamedTuple` is a lightweight tuple subclass (unpackable, indexable); `@dataclass(frozen=True, slots=True)` offers richer defaults, `post_init` validation, and avoids accidental tuple-position comparison.
- **Production / Banking Note:** Prefer frozen dataclasses for domain DTOs and commands.

### Q050: What is the walrus operator (`:=`) and when is it appropriate?
- **Answer:** Assignment expressions (`if (match := pattern.search(text)):`) bind and test a value in one expression, reducing redundant calls in `while` loops or comprehensions.
- **Production / Banking Note:** Avoid nesting walrus operators in complex expressions where clarity suffers.

### Q051: How does structural pattern matching (`match / case`) in Python 3.10+ differ from `if/elif`?
- **Answer:** `match / case` destructures sequences, mappings, and dataclasses by shape and type with optional guards (`case Transfer(amount=a) if a > 0:`).
- **Production / Banking Note:** Ideal for dispatching domain events and API webhook payloads.

### Q052: What is the difference between `os.path.join` and `Path.joinpath` when a segment starts with `/`?
- **Answer:** In both, an absolute second component (`/etc/passwd`) discards the base directory! Always sanitize untrusted filenames and verify `resolved.is_relative_to(base_dir)`.
- **Production / Banking Note:** Critical security check for file-upload and report-download endpoints.

### Q053: Why should you use `secrets.token_urlsafe()` instead of `random` for tokens or API keys?
- **Answer:** `random` uses Mersenne Twister (predictable PRNG); `secrets` uses the OS CSPRNG (`os.urandom`) suitable for cryptographic tokens, nonces, and reset links.
- **Production / Banking Note:** Use `hmac.compare_digest()` for constant-time token comparison.

### Q054: What is a docstring and why do `doctest` / `ruff` care about it?
- **Answer:** A module/class/function string literal stored in `__doc__` that documents contracts, arguments, exceptions, and runnable examples.
- **Production / Banking Note:** Clear docstrings double as API documentation and onboarding guides.

### Q055: How do you inspect the MRO (Method Resolution Order) or attributes of an object interactively?
- **Answer:** Use `cls.__mro__`, `help(obj)`, `dir(obj)`, and `inspect.signature(fn)` in the REPL or `pdb`.
- **Production / Banking Note:** Avoid `eval()` on untrusted input while debugging.

### Q056: What is the difference between `assert` and raising `ValueError` in production code?
- **Answer:** `assert` statements are stripped completely when Python runs with `-O` (optimized mode). Use `assert` for tests and internal invariants, and explicit `if ...: raise ValueError(...)` for input/security validation.
- **Production / Banking Note:** Never use `assert user.is_admin` for authorization!

### Q057: Why does `round(2.675, 2)` return `2.67` instead of `2.68` in Python?
- **Answer:** Because binary float `2.675` is actually stored as `2.67499999999999982236...`, slightly below `2.675`. Using `Decimal('2.675').quantize(Decimal('0.01'), ROUND_HALF_EVEN)` gives exact `2.68`.
- **Production / Banking Note:** Classic demonstration of why financial math demands `Decimal`.

### Q058: How do you merge two dictionaries cleanly in Python 3.9+?
- **Answer:** Use the union operator `merged = base | overrides` (returns a new dict without mutating `base`) or `base |= overrides` for in-place update.
- **Production / Banking Note:** Right-hand keys win on collision.

### Q059: What is a `frozenset` and when is it useful?
- **Answer:** An immutable, hashable `set` suitable for constant allowlists (`VALID_CURRENCIES = frozenset({'USD', 'EUR', 'GBP'})`) or composite dictionary keys.
- **Production / Banking Note:** Prevents accidental runtime mutation of security allowlists.

### Q060: How do you write a clean CLI script in Python using `argparse` or `typer`?
- **Answer:** Define typed flags, defaults, help strings, and exit codes (`0` success, non-zero failure), keeping business logic in importable functions separate from `main()`.
- **Production / Banking Note:** Separation makes CLI logic 100% unit-testable without subprocess overhead.
