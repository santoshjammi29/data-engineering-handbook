# Python Keyword, Syntax & API Mastery Matrix

> **Auto-generated** from [`datasets/catalog/python_matrix.json`](datasets/catalog/python_matrix.json) via `scripts/generate_matrices.py` | **Total Symbols**: 527 | **Categories**: 22 | **Verified Against**: Python `keyword.kwlist` (35 reserved) + `softkwlist` (`match`, `case`, `_`, `type`)

> **Strict Taxonomy Guard**: Only Python's actual `keyword.kwlist` tokens are labeled `reserved_keyword`. Library APIs (FastAPI, Pydantic, SQLAlchemy, Polars, DuckDB, PySpark, Azure/Databricks SDK) are strictly separated into their own `kind` categories.

## Summary by Kind

| Kind | Entries |
| :--- | ---: |
| `reserved_keyword` | 35 |
| `soft_keyword` | 4 |
| `operator_expression` | 28 |
| `builtin_function` | 69 |
| `collection_method` | 26 |
| `string_method` | 25 |
| `file_io` | 18 |
| `stdlib_module` | 42 |
| `oop_construct` | 16 |
| `dunder_method` | 24 |
| `typing_api` | 24 |
| `asyncio_api` | 22 |
| `testing_api` | 18 |
| `serialization_api` | 16 |
| `database_api` | 16 |
| `fastapi_api` | 24 |
| `pydantic_api` | 20 |
| `sqlalchemy_api` | 20 |
| `pandas_polars_api` | 26 |
| `duckdb_api` | 18 |
| `pyspark_ref` | 18 |
| `azure_databricks_sdk` | 18 |

## `reserved_keyword` (35)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `False` | Beginner | `False` | Boolean literal representing logical falsehood. | Comparing with `== False` instead of `not flag`. |
| `None` | Beginner | `None` | Singleton null object representing absence of a value. | Using `== None` instead of `is None`. |
| `True` | Beginner | `True` | Boolean literal representing logical truth. | Using `is True` on non-bool truthy values. |
| `and` | Beginner | `a and b` | Short-circuit logical conjunction returning first falsy or last value. | Confusing bitwise `&` with logical `and`. |
| `as` | Beginner | `import x as y / with ctx() as v / except E as e` | Bind alias for import, context manager target, or exception instance. | Shadowing builtin names with short aliases. |
| `assert` | Beginner | `assert condition, message` | Debug-time invariant check raising AssertionError when falsy. | Using `assert` for production auth/input validation (stripped under `python -O`). |
| `async` | Intermediate | `async def fn(): / async with / async for` | Declare coroutine functions, async context managers, and async iterators. | Calling blocking I/O inside `async def` and stalling the event loop. |
| `await` | Intermediate | `result = await coro()` | Suspend current coroutine until awaitable completes. | Forgetting `await` and passing a raw coroutine object. |
| `break` | Beginner | `break` | Immediately terminate the nearest enclosing loop. | Expecting `break` to exit nested outer loops. |
| `class` | Beginner | `class Name(Base):` | Define a new user class type. | Using mutable class attributes shared across all instances. |
| `continue` | Beginner | `continue` | Skip remainder of current loop iteration and advance to next item. | Skipping loop counter updates in a `while` loop causing infinite loops. |
| `def` | Beginner | `def name(args) -> Ret:` | Define a function or method. | Using mutable default arguments like `def f(items=[])`. |
| `del` | Intermediate | `del target` | Unbind a variable name, delete a dict key, or remove a list slice. | Assuming `del x` immediately frees memory when other references exist. |
| `elif` | Beginner | `elif condition:` | Chain mutually exclusive conditional branches after `if`. | Ordering broader conditions before narrower ones. |
| `else` | Beginner | `else:` | Fallback branch for `if`, loop normal completion (`for`/`while`), or `try`. | Misunderstanding `for ... else` (runs only when loop did NOT `break`). |
| `except` | Beginner | `except ExcType as err:` | Catch and handle specified exception types in a `try` block. | Using bare `except:` which swallows `KeyboardInterrupt` and `SystemExit`. |
| `finally` | Beginner | `finally:` | Execute cleanup block unconditionally whether or not an exception occurred. | Placing `return` inside `finally`, silently swallowing active exceptions. |
| `for` | Beginner | `for item in iterable:` | Iterate sequentially over elements of any iterable. | Mutating a list while iterating directly over it. |
| `from` | Beginner | `from pkg import obj / yield from gen / raise E from cause` | Import specific symbols, delegate generators, or chain exception causes. | Using wildcard `from module import *` polluting namespace. |
| `global` | Intermediate | `global var_name` | Declare that an assignment inside a function binds to module-level scope. | Relying on mutable global state instead of dependency injection. |
| `if` | Beginner | `if condition:` | Conditionally execute a block when expression evaluates truthy. | Using `=` instead of `==` (SyntaxError) or shadowing truthiness of `0`. |
| `import` | Beginner | `import module` | Load a module and bind it in the current namespace. | Creating circular imports at module top-level. |
| `in` | Beginner | `x in container / for x in it` | Test membership or drive iteration. | Running repeated `in` checks on a large `list` ($O(n)$) instead of a `set` ($O(1)$). |
| `is` | Beginner | `a is b` | Test object identity (same memory object), primarily for `None`. | Using `is` to compare strings or integers instead of `==`. |
| `lambda` | Beginner | `lambda args: expr` | Create a concise anonymous single-expression function. | Binding loop variables late in closures without default arg capture. |
| `nonlocal` | Intermediate | `nonlocal var_name` | Rebind a variable in the nearest enclosing non-global function scope. | Using `nonlocal` when a small class or dataclass is clearer. |
| `not` | Beginner | `not expr` | Logical negation returning a `bool`. | Writing `not a == b` instead of `a != b`. |
| `or` | Beginner | `a or b` | Short-circuit logical disjunction returning first truthy or last value. | Using `x or default` when `0` or `''` is a valid non-None value. |
| `pass` | Beginner | `pass` | No-op placeholder statement where syntax requires a block. | Leaving `pass` inside an `except` block that hides failures. |
| `raise` | Beginner | `raise Exception('msg')` | Raise a new exception or re-raise the active exception. | Writing `raise exc` instead of bare `raise`, losing original traceback frame. |
| `return` | Beginner | `return value` | Exit function and return a value (defaults to `None`). | Forgetting `return` in a helper function, silently returning `None`. |
| `try` | Beginner | `try: ... except ...:` | Guard a block of code that may raise runtime exceptions. | Wrapping hundreds of lines in one `try` block masking exact failure site. |
| `while` | Beginner | `while condition:` | Repeat a block while condition remains truthy. | Forgetting a termination guard or max-iteration bound. |
| `with` | Beginner | `with expr as var:` | Enter and deterministically exit a context manager (`__enter__`/`__exit__`). | Opening files or DB connections without `with`, leaking descriptors. |
| `yield` | Intermediate | `yield value` | Pause generator execution and emit the next lazy item. | Iterating over an exhausted generator a second time and getting empty results. |

## `soft_keyword` (4)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `match` | Intermediate | `match subject:     case pattern:` | Structural pattern matching statement introduced in Python 3.10. | Forgetting that `match` can still be used as a variable name outside match blocks. |
| `case` | Intermediate | `case pattern if guard:` | Branch clause inside a `match` statement with optional guard. | Using a bare variable name in `case STATUS:` which captures instead of matching a constant. |
| `_` | Intermediate | `case _:` | Wildcard match-all pattern inside `match`/`case` without binding. | Placing `case _:` before more specific patterns, making later branches unreachable. |
| `type` | Intermediate | `type Alias[T] = list[T]` | PEP 695 soft keyword (Python 3.12+) declaring lazily evaluated type aliases. | Confusing the `type` statement (3.12+) with the builtin `type(obj)` function. |

## `operator_expression` (28)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `+` | Beginner | `a + b` | Arithmetic addition or sequence concatenation. | Concatenating str and int without conversion. |
| `-` | Beginner | `a - b` | Arithmetic subtraction or set difference. | Using binary float subtraction for currency amounts. |
| `*` | Beginner | `a * b` | Arithmetic multiplication or sequence repetition. | Multiplying nested lists `[[]] * 3` creates aliased inner references. |
| `/` | Beginner | `a / b` | True division returning float (or Decimal). | Assuming `4 / 2` returns `int` instead of `float`. |
| `//` | Beginner | `a // b` | Floor division rounding toward negative infinity. | Forgetting `-7 // 2 == -4` (floors toward -inf, not zero). |
| `%` | Beginner | `a % b` | Modulo remainder operator. | Assuming `%` has same sign semantics as C for negative dividends. |
| `**` | Beginner | `a ** b` | Exponentiation operator (right-associative). | Forgetting `-2 ** 2 == -4` because `**` binds tighter than unary `-`. |
| `==` | Beginner | `a == b` | Value equality comparison via `__eq__`. | Comparing floats with `==` instead of `math.isclose` or `Decimal`. |
| `!=` | Beginner | `a != b` | Value inequality comparison. | Chaining `a != b != c` expecting all-distinct (does not check `a != c`). |
| `<` | Beginner | `a < b` | Strict less-than ordering comparison. | Comparing `None < 5` raises `TypeError` in Python 3. |
| `<=` | Beginner | `a <= b` | Less-than-or-equal ordering comparison. | Off-by-one boundary checks on inclusive date ranges. |
| `>` | Beginner | `a > b` | Strict greater-than ordering comparison. | Comparing timezone-naive and timezone-aware `datetime` objects. |
| `>=` | Beginner | `a >= b` | Greater-than-or-equal ordering comparison. | Using `>` when threshold is inclusive. |
| `:=` | Beginner | `(x := expr)` | Walrus assignment expression binding inside an expression. | Using `:=` in complex nested expressions hurting readability. |
| `a if c else b` | Beginner | `x if cond else y` | Inline ternary conditional expression. | Nesting multiple ternary expressions on one line. |
| `&` | Beginner | `a & b` | Bitwise AND or set intersection. | Using `&` for boolean short-circuiting instead of `and`. |
| `\|` | Beginner | `a \| b` | Bitwise OR, set union, dict merge, or type union (PEP 604). | Assuming `dict1 \| dict2` mutates `dict1` in place (it returns a new dict). |
| `^` | Beginner | `a ^ b` | Bitwise XOR or set symmetric difference. | Using `^` expecting exponentiation instead of `**`. |
| `~` | Beginner | `~a` | Bitwise NOT / pandas-polars boolean mask negation. | Applying `~` to Python `bool` (`~True == -2`). |
| `<<` | Beginner | `a << n` | Bitwise left shift. | Shifting by a negative count raises `ValueError`. |
| `>>` | Beginner | `a >> n` | Bitwise right shift. | Confusing arithmetic right shift on negative ints. |
| `@` | Beginner | `a @ b` | Matrix multiplication operator (`__matmul__`). | Assuming lists support `@` without NumPy arrays. |
| `*unpack` | Beginner | `*iterable` | Iterable unpacking in calls, literals, and assignments. | Using two starred targets in one assignment. |
| `**unpack` | Beginner | `**mapping` | Keyword argument or dictionary unpacking. | Passing duplicate keyword keys across merged dicts. |
| `[start:stop:step]` | Beginner | `seq[a:b:c]` | Sequence slicing creating a shallow slice copy. | Assuming slicing mutates the original list. |
| `list_comprehension` | Beginner | `[f(x) for x in it if cond]` | Eager list construction expression. | Using list comprehension for side effects instead of a `for` loop. |
| `dict_comprehension` | Beginner | `{k: v for k, v in it}` | Eager dictionary construction expression. | Silent key overwrite when input keys are not unique. |
| `generator_expression` | Beginner | `(f(x) for x in it)` | Lazy iterator expression with constant memory. | Passing a generator expression twice and getting empty second pass. |

## `builtin_function` (69)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `abs` | Beginner | `abs(x)` | Return absolute value of a number. | Calling `abs` on `None`. |
| `aiter` | Beginner | `aiter(async_iterable)` | Return an asynchronous iterator (Python 3.10+). | Calling `aiter` on a synchronous iterable. |
| `all` | Beginner | `all(iterable)` | Return True if every element is truthy (vacuously True on empty). | Forgetting `all([])` returns `True`. |
| `anext` | Beginner | `await anext(ait, default)` | Retrieve next item from an async iterator. | Forgetting `await` on `anext()`. |
| `any` | Beginner | `any(iterable)` | Return True if at least one element is truthy. | Using a list comprehension instead of a lazy generator inside `any()`. |
| `ascii` | Beginner | `ascii(obj)` | Return printable ASCII representation escaping non-ASCII. | Using `ascii` where UTF-8 logging is expected. |
| `bin` | Beginner | `bin(n)` | Convert integer to binary string prefixed with `0b`. | Expecting fixed-width padding without `format(n, '08b')`. |
| `bool` | Beginner | `bool(x)` | Convert value to True/False using truth value testing. | Passing `'false'` string and expecting `False` (`bool('false')` is `True`). |
| `breakpoint` | Beginner | `breakpoint()` | Drop into configured debugger (`pdb` by default). | Leaving `breakpoint()` calls in committed production code. |
| `bytearray` | Beginner | `bytearray(source)` | Mutable sequence of bytes (0..255). | Using `bytearray` as a dict key (unhashable). |
| `bytes` | Beginner | `bytes(source, encoding)` | Immutable sequence of bytes. | Mixing `bytes` and `str` without explicit UTF-8 `.encode()`/`.decode()`. |
| `callable` | Beginner | `callable(obj)` | Return True if object appears callable. | Assuming callable implies a specific argument signature. |
| `chr` | Beginner | `chr(codepoint)` | Return Unicode character for integer code point. | Passing out-of-range code points (> 0x10FFFF). |
| `classmethod` | Beginner | `@classmethod` | Bind method to class (`cls`) rather than instance. | Forgetting `cls` as first parameter. |
| `compile` | Beginner | `compile(src, filename, mode)` | Compile source into a code or AST object. | Compiling untrusted user strings (code execution risk). |
| `complex` | Beginner | `complex(real, imag)` | Construct complex number. | Using `complex` for financial values. |
| `delattr` | Beginner | `delattr(obj, name)` | Delete named attribute from object. | Deleting attributes on `__slots__` objects without handling `AttributeError`. |
| `dict` | Beginner | `dict(**kwargs)` | Create a hash-table mapping preserving insertion order. | Expecting dict equality to depend on insertion order (it does not). |
| `dir` | Beginner | `dir(obj)` | List valid attributes in current scope or on object. | Relying on `dir()` for runtime type checks instead of `isinstance()`. |
| `divmod` | Beginner | `divmod(a, b)` | Return `(a // b, a % b)` tuple in one operation. | Unpacking wrong order (quotient first, remainder second). |
| `enumerate` | Beginner | `enumerate(iterable, start=0)` | Yield `(index, item)` pairs during iteration. | Manually maintaining `i += 1` counters instead of `enumerate`. |
| `eval` | Beginner | `eval(expr)` | Evaluate a Python expression string (avoid on untrusted input!). | Calling `eval()` on user or API input — critical RCE vulnerability. |
| `exec` | Beginner | `exec(code)` | Execute dynamic Python statements (avoid on untrusted input!). | Using `exec()` on untrusted payloads. |
| `filter` | Beginner | `filter(func, iterable)` | Lazily yield items where `func(item)` is truthy. | Forgetting `filter` returns a one-shot iterator, not a `list`. |
| `float` | Beginner | `float(x)` | IEEE-754 binary floating-point number. | Using `float` for monetary ledger amounts instead of `Decimal`. |
| `format` | Beginner | `format(value, spec)` | Format a single value using format specification mini-language. | Using invalid format spec for custom objects. |
| `frozenset` | Beginner | `frozenset(iterable)` | Immutable, hashable set suitable as dict key or constant. | Attempting `.add()` on a `frozenset`. |
| `getattr` | Beginner | `getattr(obj, name, default)` | Dynamically retrieve attribute with optional fallback. | Omitting default and hitting unhandled `AttributeError`. |
| `globals` | Beginner | `globals()` | Return current module's global symbol dictionary. | Mutating `globals()` dynamically making static analysis blind. |
| `hasattr` | Beginner | `hasattr(obj, name)` | Check whether object has named attribute. | Using `hasattr` on properties that raise `AttributeError` internally. |
| `hash` | Beginner | `hash(obj)` | Return integer hash value for hashable objects. | Persisting `hash()` across processes (randomized per run via `PYTHONHASHSEED`). |
| `hex` | Beginner | `hex(n)` | Convert integer to lowercase hexadecimal string. | Confusing `hex(int)` with `bytes.hex()`. |
| `id` | Beginner | `id(obj)` | Return unique integer identity of object during its lifetime. | Assuming `id()` is never reused after an object is garbage collected. |
| `input` | Beginner | `input(prompt)` | Read a line from stdin as a string. | Calling `input()` in non-interactive CI or server processes. |
| `int` | Beginner | `int(x, base=10)` | Arbitrary-precision integer constructor. | Calling `int('10.5')` directly (raises `ValueError`). |
| `isinstance` | Beginner | `isinstance(obj, cls_or_tuple)` | Check if object is an instance of class or tuple of classes. | Forgetting `isinstance(True, int)` is `True`. |
| `issubclass` | Beginner | `issubclass(cls, base)` | Check class inheritance relationship. | Passing an instance instead of a class as first argument. |
| `iter` | Beginner | `iter(obj) / iter(callable, sentinel)` | Obtain an iterator from an iterable or sentinel callable. | Calling `iter()` on non-iterable objects. |
| `len` | Beginner | `len(sized)` | Return number of items in a container ($O(1)$ for built-ins). | Calling `len()` on a generator (raises `TypeError`). |
| `list` | Beginner | `list(iterable)` | Create a mutable dynamic array sequence. | Materializing huge streams into `list()` causing OOM. |
| `locals` | Beginner | `locals()` | Return mapping of current local symbol table. | Modifying `locals()` inside a function expecting local variables to update. |
| `map` | Beginner | `map(func, *iterables)` | Lazily apply function to items of iterable(s). | Expecting `map()` to execute immediately without consuming it. |
| `max` | Beginner | `max(iterable, *, key=..., default=...)` | Return largest item, optionally by key function. | Calling `max([])` without `default=` raises `ValueError`. |
| `memoryview` | Beginner | `memoryview(obj)` | Zero-copy view over buffer-protocol objects like bytes/bytearray. | Forgetting to release `memoryview` before resizing a `bytearray`. |
| `min` | Beginner | `min(iterable, *, key=..., default=...)` | Return smallest item, optionally by key function. | Calling `min([])` without `default=` raises `ValueError`. |
| `next` | Beginner | `next(iterator, default)` | Advance iterator and return next item. | Omitting default and catching `StopIteration` inside a generator. |
| `object` | Beginner | `object()` | Base class of all Python classes; also ideal unique sentinel. | Assuming `object()` can hold arbitrary attributes. |
| `oct` | Beginner | `oct(n)` | Convert integer to octal string prefixed with `0o`. | Writing legacy Python 2 octal literals like `0600` (SyntaxError). |
| `open` | Beginner | `open(file, mode='r', encoding='utf-8')` | Open a file and return a file object. | Omitting `encoding='utf-8'` causing platform-dependent decoding failures. |
| `ord` | Beginner | `ord(char)` | Return Unicode code point integer for a single character. | Passing a multi-character string to `ord()`. |
| `pow` | Beginner | `pow(base, exp, mod=None)` | Exponentiation with optional fast modular arithmetic. | Passing floats with a `mod` argument (not supported). |
| `print` | Beginner | `print(*objs, sep=' ', end='\n', file=...)` | Write formatted text to stdout or a file stream. | Using `print()` instead of `structlog` in production services. |
| `property` | Beginner | `@property` | Define managed getter/setter/deleter descriptor on a class. | Performing heavy I/O inside a `@property` getter. |
| `range` | Beginner | `range(start, stop, step)` | Immutable memory-efficient arithmetic integer sequence. | Assuming `range(1, 10)` includes `10` (stop is exclusive). |
| `repr` | Beginner | `repr(obj)` | Return unambiguous developer-oriented string representation. | Leaking secrets or PII inside a custom `__repr__`. |
| `reversed` | Beginner | `reversed(seq)` | Return reverse iterator over a sequence. | Passing a generator or `set` to `reversed()`. |
| `round` | Beginner | `round(number, ndigits=None)` | Banker's round-half-to-even rounding. | Expecting round-half-up instead of round-half-to-even (use `Decimal.quantize`). |
| `set` | Beginner | `set(iterable)` | Mutable unordered collection of unique hashable elements. | Writing `{}` expecting an empty set (creates an empty `dict`). |
| `setattr` | Beginner | `setattr(obj, name, value)` | Dynamically set named attribute on object. | Setting arbitrary attributes from untrusted user input. |
| `slice` | Beginner | `slice(start, stop, step)` | Construct a reusable slice object. | Forgetting slice bounds are clamped without IndexError. |
| `sorted` | Beginner | `sorted(iterable, *, key=None, reverse=False)` | Return a new Timsort-sorted list (stable sort). | Confusing `sorted(xs)` (new list) with `xs.sort()` (in-place, returns `None`). |
| `staticmethod` | Beginner | `@staticmethod` | Define a method on a class that receives neither `self` nor `cls`. | Using `@staticmethod` when a module-level function is simpler. |
| `str` | Beginner | `str(obj)` | Immutable Unicode text sequence. | Using `str(b'abc')` which yields `"b'abc'"` instead of `b'abc'.decode('utf-8')`. |
| `sum` | Beginner | `sum(iterable, start=0)` | Sum numeric items from an iterable. | Using `sum(lists, [])` for flattening ($O(n^2)$); use `itertools.chain`. |
| `super` | Beginner | `super()` | Delegate method call to next class in MRO (Method Resolution Order). | Hardcoding parent class name instead of `super()`, breaking cooperative MI. |
| `tuple` | Beginner | `tuple(iterable)` | Immutable ordered sequence, hashable if elements are hashable. | Forgetting trailing comma in single-element tuple `('USD',)`. |
| `type` | Beginner | `type(obj) / type(name, bases, dict)` | Return runtime class of object or dynamically construct a class. | Using `type(x) == Base` when `isinstance(x, Base)` is needed for subclasses. |
| `vars` | Beginner | `vars(obj)` | Return `__dict__` attribute of a module, class, or instance. | Calling `vars()` on a `__slots__` class without `__dict__`. |
| `zip` | Beginner | `zip(*iterables, strict=False)` | Aggregate elements from multiple iterables in parallel. | Omitting `strict=True` and silently truncating mismatched lengths. |

## `collection_method` (26)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `list.append` | Beginner | `lst.append(x)` | Append a single element to the end of a list in amortized $O(1)$. | Confusing `append([1, 2])` with `extend([1, 2])`. |
| `list.extend` | Beginner | `lst.extend(iterable)` | Append all elements from an iterable in place. | Passing a string to `extend('USD')` which adds `'U','S','D'`. |
| `list.insert` | Beginner | `lst.insert(i, x)` | Insert element at index `i` ($O(n)$ shift). | Repeated `insert(0, x)` instead of `collections.deque.appendleft`. |
| `list.pop` | Beginner | `lst.pop(i=-1)` | Remove and return item at index (`-1` is $O(1)$, `0` is $O(n)$). | Popping from index `0` in a queue loop instead of `deque.popleft()`. |
| `list.remove` | Beginner | `lst.remove(x)` | Remove first occurrence of value `x` or raise `ValueError`. | Calling `remove` without verifying membership. |
| `list.sort` | Beginner | `lst.sort(*, key=None, reverse=False)` | Sort list in place using Timsort; returns `None`. | Assigning `ordered = events.sort()` which binds `None`. |
| `list.copy` | Beginner | `lst.copy()` | Return a shallow copy of the list. | Expecting `copy()` to deep-copy nested dicts or lists. |
| `list.clear` | Beginner | `lst.clear()` | Remove all items from list in place. | Forgetting aliases to the same list also become empty. |
| `dict.get` | Beginner | `d.get(key, default=None)` | Return value for key if present, else default without raising KeyError. | Assuming `get(k, default)` inserts `default` into the dict. |
| `dict.setdefault` | Beginner | `d.setdefault(key, default)` | Return key value, inserting `default` if absent. | Allocating expensive default objects eagerly on every call (prefer `defaultdict`). |
| `dict.update` | Beginner | `d.update(other)` | Merge key/value pairs from mapping or iterable in place. | Mutating a shared default config dict in place. |
| `dict.pop` | Beginner | `d.pop(key, default)` | Remove key and return its value. | Omitting default and hitting `KeyError` on optional keys. |
| `dict.items` | Beginner | `d.items()` | Return dynamic view of `(key, value)` tuples. | Mutating dict keys while iterating over `.items()`. |
| `dict.keys` | Beginner | `d.keys()` | Return set-like dynamic view of dictionary keys. | Wrapping `.keys()` in `list()` unnecessarily for membership checks. |
| `dict.values` | Beginner | `d.values()` | Return dynamic view of dictionary values. | Assuming `.values()` supports fast $O(1)$ membership lookup. |
| `dict.fromkeys` | Beginner | `dict.fromkeys(keys, value=None)` | Create dict with given keys sharing the same default value. | Passing a mutable value like `[]` — every key shares the exact same list! |
| `set.add` | Beginner | `s.add(elem)` | Add hashable element to set in amortized $O(1)$. | Attempting to add an unhashable `dict` or `list`. |
| `set.discard` | Beginner | `s.discard(elem)` | Remove element if present; never raises KeyError. | Using `set.remove` when absence is expected. |
| `set.union` | Beginner | `s.union(*others)` | Return new set containing elements from all sets. | Confusing `.union()` (returns new set) with `.update()` (in-place). |
| `set.intersection` | Beginner | `s.intersection(*others)` | Return new set of common elements. | Iterating over a list to intersect instead of sets. |
| `set.difference` | Beginner | `s.difference(*others)` | Return elements in `s` not in others. | Reversing operand order (`a - b` != `b - a`). |
| `set.issubset` | Beginner | `s.issubset(other)` | Test whether every element of `s` is in `other`. | Using `in` instead of `issubset` for set containment. |
| `deque.appendleft` | Beginner | `dq.appendleft(x)` | Prepend element in $O(1)$ time. | Using `list.insert(0, x)` for sliding windows. |
| `deque.popleft` | Beginner | `dq.popleft()` | Pop oldest element from left in $O(1)$ time. | Calling `popleft()` on an empty deque without checking. |
| `Counter.most_common` | Beginner | `cnt.most_common(n)` | Return `n` most frequent `(element, count)` pairs. | Forgetting `Counter` returns `0` for missing keys instead of raising `KeyError`. |
| `defaultdict` | Beginner | `defaultdict(factory)` | Dict subclass invoking `factory()` automatically on missing keys. | Accidental key insertion on read lookups (`if k in dd` avoids inserting). |

## `string_method` (25)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `str.strip` | Beginner | `s.strip(chars=None)` | Remove leading and trailing whitespace or specified character set. | Passing a prefix string like `'USD_'` to `strip()` (strips individual chars, not prefix!). |
| `str.lstrip` | Beginner | `s.lstrip(chars=None)` | Remove leading whitespace or characters. | Stripping all zeros from `'0'` leaving empty string. |
| `str.rstrip` | Beginner | `s.rstrip(chars=None)` | Remove trailing whitespace or characters. | Using `rstrip('.csv')` instead of `removesuffix('.csv')`. |
| `str.split` | Beginner | `s.split(sep=None, maxsplit=-1)` | Split string into list of substrings. | Omitting `maxsplit=1` when value itself contains the delimiter. |
| `str.rsplit` | Beginner | `s.rsplit(sep=None, maxsplit=-1)` | Split from the right end. | Using `split('.')` on filenames with multiple dots. |
| `str.splitlines` | Beginner | `s.splitlines(keepends=False)` | Split on universal line boundaries (`\n`, `\r\n`, `\r`). | Using `split('\n')` on CRLF banking files leaving trailing `\r`. |
| `str.join` | Beginner | `sep.join(iterable)` | Concatenate an iterable of strings in $O(n)$ time. | Concatenating strings in a loop with `+=` or passing non-strings to `join`. |
| `str.replace` | Beginner | `s.replace(old, new, count=-1)` | Return copy with occurrences of `old` replaced by `new`. | Forgetting `str` is immutable and discarding the returned string. |
| `str.startswith` | Beginner | `s.startswith(prefix_or_tuple)` | Check whether string begins with prefix or any prefix in tuple. | Passing a `list` instead of a `tuple` of prefixes. |
| `str.endswith` | Beginner | `s.endswith(suffix_or_tuple)` | Check whether string ends with suffix or tuple of suffixes. | Case-sensitive check on mixed-case extensions without `.lower()`. |
| `str.removeprefix` | Beginner | `s.removeprefix(prefix)` | Remove exact leading prefix if present (Python 3.9+). | Using `lstrip('Bearer ')` which corrupts tokens starting with `B/e/a/r`. |
| `str.removesuffix` | Beginner | `s.removesuffix(suffix)` | Remove exact trailing suffix if present (Python 3.9+). | Using `rstrip('.parquet')` which strips characters greedily. |
| `str.lower` | Beginner | `s.lower()` | Convert ASCII/Unicode characters to lowercase. | Using `.lower()` instead of `.casefold()` for international Unicode comparisons. |
| `str.upper` | Beginner | `s.upper()` | Convert characters to uppercase. | Assuming uppercase normalization guarantees valid ISO-4217 code. |
| `str.casefold` | Beginner | `s.casefold()` | Aggressive Unicode case folding for case-insensitive matching. | Ignoring Unicode normalization (NFC/NFKC) alongside casefold. |
| `str.title` | Beginner | `s.title()` | Convert string to titlecase. | Using `.title()` on acronyms like `'API'` or apostrophes (`"Bank'S"`). |
| `str.find` | Beginner | `s.find(sub, start, end)` | Return lowest index of substring or `-1` if not found. | Treating `-1` as truthy in `if s.find(sub):`! |
| `str.index` | Beginner | `s.index(sub)` | Like `find()`, but raises `ValueError` when not found. | Not handling `ValueError` on malformed input. |
| `str.count` | Beginner | `s.count(sub)` | Count non-overlapping occurrences of substring. | Expecting overlapping matches from `str.count`. |
| `str.isdigit` | Beginner | `s.isdigit()` | Check if all characters are Unicode digits. | Forgetting Unicode superscript `'²'.isdigit()` is True (use `isascii() and isdigit()`). |
| `str.isalnum` | Beginner | `s.isalnum()` | Check if all characters are alphanumeric. | Allowing non-ASCII letters when ASCII-only identifiers are required. |
| `str.zfill` | Beginner | `s.zfill(width)` | Pad numeric string on the left with zeros preserving sign. | Using `zfill` on floats with decimals without checking total width. |
| `str.encode` | Beginner | `s.encode(encoding='utf-8', errors='strict')` | Encode Unicode text into `bytes`. | Using `errors='ignore'` and silently corrupting financial text. |
| `bytes.decode` | Beginner | `b.decode(encoding='utf-8', errors='strict')` | Decode `bytes` into Unicode `str`. | Assuming ASCII/latin-1 when partner files contain UTF-8 BOM (`utf-8-sig`). |
| `f-string` | Beginner | `f'{val:,.2f}' / f'{var=}'` | Fast formatted string literal with inline expressions and debug `=`. | Interpolating untrusted values into SQL strings with f-strings (SQL injection!). |

## `file_io` (18)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `Path` | Beginner | `Path('/dir') / 'file.parquet'` | Object-oriented cross-platform filesystem path. | Concatenating paths with string `+ '/' +` instead of `/` operator. |
| `Path.read_text` | Beginner | `path.read_text(encoding='utf-8')` | Read entire text file safely closing handle automatically. | Reading multi-GB files with `read_text()` causing OOM. |
| `Path.write_text` | Beginner | `path.write_text(data, encoding='utf-8')` | Write string to file (overwriting existing contents). | Writing directly to live target without atomic temp-file + `os.replace`. |
| `Path.read_bytes` | Beginner | `path.read_bytes()` | Read raw binary file contents as `bytes`. | Using `read_bytes()` on huge artifacts instead of chunked hashing. |
| `Path.mkdir` | Beginner | `path.mkdir(parents=True, exist_ok=True)` | Create directory and missing parents idempotently. | Omitting `exist_ok=True` and crashing on re-runs. |
| `Path.glob` | Beginner | `path.glob('*.parquet')` | Lazily match files in directory using glob pattern. | Expecting `glob('*.py')` to recurse (use `rglob('*.py')`). |
| `Path.rglob` | Beginner | `path.rglob('*.py')` | Recursively match files across subdirectories. | Scanning `.venv` or `.git` unintentionally without filtering. |
| `Path.resolve` | Beginner | `path.resolve(strict=False)` | Resolve symlinks and relative segments to absolute canonical path. | Not verifying `safe_path.is_relative_to(base)` against path traversal. |
| `Path.is_relative_to` | Beginner | `path.is_relative_to(base)` | Verify resolved path remains inside an allowed root directory. | Checking `str(target).startswith(str(base))` which fails on `/app2` vs `/app`. |
| `os.replace` | Beginner | `os.replace(src, dst)` | Atomic cross-platform file replacement on the same filesystem. | Calling `os.replace` across different mounted filesystems (`EXDEV`). |
| `tempfile.NamedTemporaryFile` | Beginner | `tempfile.NamedTemporaryFile(dir=..., delete=False)` | Create secure temporary file with mode `0600`. | Using hardcoded `/tmp/myfile` vulnerable to race conditions. |
| `tempfile.TemporaryDirectory` | Beginner | `with tempfile.TemporaryDirectory() as td:` | Auto-cleaned temporary workspace directory. | Keeping references to files after exiting the context manager. |
| `io.StringIO` | Beginner | `io.StringIO(initial_value)` | In-memory text stream implementing file-like interface. | Forgetting `buf.seek(0)` before reading back after writing. |
| `io.BytesIO` | Beginner | `io.BytesIO(initial_bytes)` | In-memory binary stream for Parquet/CSV/PDF buffers. | Forgetting `buf.getvalue()` or `buf.seek(0)`. |
| `csv.DictReader` | Beginner | `csv.DictReader(f)` | Stream CSV rows as dictionaries keyed by header row. | Omitting `newline=''` on `open()` causing double blank lines on Windows. |
| `gzip.open` | Beginner | `gzip.open(path, 'rt', encoding='utf-8')` | Read/write gzip-compressed files transparently. | Opening gzip in default binary mode `'rb'` when expecting `str`. |
| `shutil.copy2` | Beginner | `shutil.copy2(src, dst)` | Copy file contents while preserving timestamps and permissions. | Using `shutil.copytree` without `dirs_exist_ok=True` when syncing. |
| `file.readline / chunked loop` | Beginner | `for line in fh:` | Stream text files line-by-line in constant memory. | Calling `fh.readlines()` on a multi-GB log file. |

## `stdlib_module` (42)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `decimal.Decimal` | Intermediate | `Decimal('1250.50')` | Exact base-10 fixed/floating arithmetic for financial ledgers. | Constructing `Decimal(0.1)` from a binary float instead of `Decimal('0.1')`. |
| `decimal.ROUND_HALF_EVEN` | Intermediate | `amt.quantize(Decimal('0.01'), rounding=ROUND_HALF_EVEN)` | Explicit banker's rounding mode for currency quantization. | Relying on ambient thread decimal context instead of explicit rounding. |
| `datetime.datetime` | Intermediate | `datetime.now(timezone.utc)` | Date and time representation; always use UTC-aware timestamps. | Using deprecated `datetime.utcnow()` which returns naive datetimes. |
| `datetime.timedelta` | Intermediate | `timedelta(hours=24)` | Duration arithmetic between dates and datetimes. | Ignoring daylight saving transitions in local timezone math. |
| `zoneinfo.ZoneInfo` | Intermediate | `ZoneInfo('Europe/London')` | IANA timezone database support in stdlib (Python 3.9+). | Hardcoding fixed UTC+1 offsets instead of IANA zone names. |
| `uuid.uuid4` | Intermediate | `uuid4().hex` | Cryptographically random RFC 4122 version 4 UUID. | Using `uuid1()` which embeds host MAC address. |
| `hashlib.sha256` | Intermediate | `hashlib.sha256(data).hexdigest()` | SHA-256 cryptographic digest for integrity and audit hash chains. | Using MD5 or SHA-1 for security integrity checks. |
| `hmac.compare_digest` | Intermediate | `hmac.compare_digest(a, b)` | Constant-time comparison preventing timing side-channel attacks. | Comparing HMAC signatures or API tokens with `==`. |
| `secrets.token_urlsafe` | Intermediate | `secrets.token_urlsafe(32)` | CSPRNG token generator for session IDs, nonces, and API keys. | Using `random.choice` for security tokens or passwords. |
| `json.loads / dumps` | Intermediate | `json.dumps(obj, sort_keys=True)` | Standard JSON encoder/decoder with deterministic key sorting. | Serializing `Decimal` or `datetime` without a `default=` handler. |
| `re.compile` | Intermediate | `re.compile(r'^[A-Z]{2}\d{2}[A-Z0-9]{11,30}$')` | Pre-compiled regular expression pattern matching. | Writing catastrophic backtracking regexes vulnerable to ReDoS. |
| `itertools.islice` | Intermediate | `itertools.islice(it, n)` | Lazy slicing over arbitrary iterators. | Using negative indices in `islice` (not supported). |
| `itertools.batched` | Intermediate | `itertools.batched(it, 1000)` | Yield fixed-size chunks from an iterable (Python 3.12+; recipe in 3.11). | Assuming final batch is padded to full size. |
| `itertools.chain` | Intermediate | `itertools.chain.from_iterable(chunks)` | Flatten nested iterables lazily in $O(1)$ extra memory. | Using `sum(pages, [])` instead of `chain.from_iterable`. |
| `functools.lru_cache` | Intermediate | `@lru_cache(maxsize=256)` | Memoize pure function calls with bounded LRU eviction. | Decorating instance methods with `@lru_cache` (leaks `self` references). |
| `functools.partial` | Intermediate | `partial(func, *args, **kwargs)` | Pre-bind arguments to create specialized callables. | Forgetting `functools.wraps` when building decorators. |
| `functools.wraps` | Intermediate | `@wraps(fn)` | Preserve `__name__`, `__doc__`, and signature on wrapped functions. | Omitting `@wraps` breaking FastAPI/pytest signature inspection. |
| `contextlib.contextmanager` | Intermediate | `@contextmanager` | Build a context manager from a single `yield` generator. | Forgetting `try ... finally` around `yield` so cleanup runs on errors. |
| `contextlib.ExitStack` | Intermediate | `with ExitStack() as stack:` | Manage a dynamic number of context managers cleanly. | Nesting dynamic file opens without `ExitStack`. |
| `dataclasses.dataclass` | Intermediate | `@dataclass(frozen=True, slots=True)` | Generate `__init__`, `__repr__`, and `__eq__` with immutability and slots. | Using mutable list defaults without `field(default_factory=list)`. |
| `enum.StrEnum` | Intermediate | `class Status(StrEnum):` | String-compatible enumeration (Python 3.11+) that serializes cleanly to JSON. | Comparing raw strings with `Enum` instead of `StrEnum`. |
| `logging.getLogger` | Intermediate | `logger = logging.getLogger(__name__)` | Hierarchical stdlib logger namespace. | Logging f-strings eagerly or emitting raw PII/tokens in log lines. |
| `subprocess.run` | Intermediate | `subprocess.run(['ruff', 'check'], check=True, shell=False)` | Run external processes safely without shell injection. | Passing `shell=True` with interpolated user strings (command injection!). |
| `concurrent.futures.ThreadPoolExecutor` | Intermediate | `with ThreadPoolExecutor(max_workers=8) as ex:` | Pool of OS threads for concurrent I/O-bound tasks. | Using threads to speed up pure-Python CPU loops (limited by GIL). |
| `concurrent.futures.ProcessPoolExecutor` | Intermediate | `with ProcessPoolExecutor(max_workers=4) as ex:` | Pool of worker processes bypassing the GIL for CPU-bound work. | Passing unpicklable lambdas or large DataFrames across process IPC. |
| `multiprocessing` | Intermediate | `mp.get_context('spawn')` | Parallel process execution with explicit start method. | Using `fork` in multithreaded apps causing deadlocks on locks. |
| `threading.Lock` | Intermediate | `with lock:` | Mutual exclusion primitive protecting shared mutable state. | Acquiring two locks in inconsistent order causing deadlock. |
| `queue.Queue` | Intermediate | `q: Queue[str] = Queue(maxsize=100)` | Thread-safe bounded FIFO queue with backpressure. | Using unbounded `Queue()` allowing memory exhaustion under burst load. |
| `sqlite3.connect` | Intermediate | `sqlite3.connect(db_path)` | Embedded SQL database driver in Python stdlib. | Formatting SQL with f-strings instead of `?` bind parameters. |
| `urllib.parse` | Intermediate | `urlparse(url) / urlencode(params)` | RFC-compliant URL parsing and query encoding. | Validating URLs with substring checks instead of `urlparse`. |
| `ipaddress` | Intermediate | `ip_address(raw_ip)` | Validate and classify IPv4/IPv6 addresses and CIDR networks. | Missing SSRF checks against private RFC 1918 or link-local metadata IPs. |
| `inspect.signature` | Intermediate | `inspect.signature(fn)` | Introspect callable parameters, defaults, and annotations. | Assuming all C-extension callables expose full signatures. |
| `ast.literal_eval` | Intermediate | `ast.literal_eval(text)` | Safely parse Python literal structures without code execution. | Using `eval()` where `ast.literal_eval()` or `json.loads()` suffices. |
| `math.isclose` | Intermediate | `math.isclose(a, b, rel_tol=1e-9)` | Tolerance-based floating-point comparison. | Using `math.isclose` for currency instead of exact `Decimal`. |
| `statistics.quantiles` | Intermediate | `statistics.quantiles(samples, n=100)` | Compute percentiles/quantiles without external dependencies. | Calling `quantiles` on fewer than 2 data points. |
| `time.perf_counter` | Intermediate | `t0 = time.perf_counter()` | High-resolution monotonic clock for benchmarking durations. | Using `time.time()` for benchmarking (affected by NTP wall-clock jumps). |
| `tracemalloc` | Intermediate | `tracemalloc.start(); cur, peak = tracemalloc.get_traced_memory()` | Measure Python heap allocations and peak memory usage. | Leaving `tracemalloc` active in latency-sensitive production servers. |
| `cProfile` | Intermediate | `cProfile.Profile()` | Deterministic function-level CPU profiler. | Benchmarking wall time while cProfile instrumentation is enabled. |
| `contextvars.ContextVar` | Intermediate | `CORR_ID: ContextVar[str] = ContextVar('corr_id')` | Async-safe task-local context variable for request tracing. | Using `threading.local()` in `asyncio` apps (leaks across coroutines!). |
| `sys.exit` | Intermediate | `sys.exit(1)` | Terminate CLI process with explicit exit status code. | Calling `sys.exit()` inside library code instead of raising an exception. |
| `os.environ` | Intermediate | `os.environ.get('APP_ENV', 'dev')` | Process environment variable mapping. | Scattering `os.environ` lookups across code instead of `pydantic-settings`. |
| `warnings.warn` | Intermediate | `warnings.warn('deprecated', DeprecationWarning, stacklevel=2)` | Emit structured runtime warnings for deprecations. | Omitting `stacklevel=2` so warning points inside the library instead of caller. |

## `oop_construct` (16)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `self` | Intermediate | `def method(self): ...` | Explicit reference to the current class instance. | Forgetting `self` in method definition causing `TypeError` on call. |
| `cls` | Intermediate | `@classmethod def build(cls): ...` | Reference to the class object in `@classmethod` and `__new__`. | Hardcoding class name inside classmethod instead of `cls(...)`. |
| `__slots__` | Intermediate | `__slots__ = ('id', 'amount')` | Restrict instance attributes to fixed tuple reducing memory footprint. | Assuming `__slots__` alone makes an instance immutable. |
| `ABC` | Intermediate | `class Repository(ABC):` | Abstract Base Class enforcing interface contracts at instantiation. | Forgetting to inherit from `ABC` when using `@abstractmethod`. |
| `@abstractmethod` | Intermediate | `@abstractmethod` | Mark method that concrete subclasses must implement. | Calling an unimplemented abstract method directly. |
| `Protocol` | Intermediate | `class Clock(Protocol):` | Structural subtyping (static duck typing) without inheritance. | Expecting `isinstance(x, MyProto)` to work without `@runtime_checkable`. |
| `Mixin` | Intermediate | `class AuditMixin:` | Small reusable behavior class composed via multiple inheritance. | Creating deep diamond inheritance hierarchies instead of composition. |
| `Composition` | Intermediate | `class Service:     def __init__(self, repo: Repo): ...` | Inject collaborator objects instead of inheriting implementation. | Overusing inheritance when simple dependency injection is cleaner. |
| `Descriptor` | Intermediate | `__get__ / __set__ / __set_name__` | Protocol powering `@property`, methods, and ORM columns. | Storing per-instance values directly on the descriptor object (shared across instances!). |
| `Metaclass` | Intermediate | `class Meta(type):` | Class-of-a-class customizing class creation (use sparingly). | Writing a metaclass where `__init_subclass__` or a decorator suffices. |
| `__init_subclass__` | Intermediate | `def __init_subclass__(cls, **kwargs):` | Hook invoked automatically whenever a class is subclassed. | Forgetting to call `super().__init_subclass__(**kw)`. |
| `MRO` | Intermediate | `MyClass.__mro__` | C3 linearization order Python searches for attributes and `super()`. | Causing `TypeError: Cannot create a consistent method resolution order`. |
| `Name mangling (__attr)` | Intermediate | `self.__secret` | Double-leading-underscore mangles attribute to `_Class__attr`. | Treating `__attr` as a security boundary (it is only collision avoidance). |
| `Protected convention (_attr)` | Intermediate | `self._internal_state` | Single-leading-underscore signals internal non-public API. | Accessing `_internal` attributes of third-party libraries in prod code. |
| `Immutable value object` | Intermediate | `@dataclass(frozen=True)` | Domain object whose state cannot be mutated after creation. | Placing a mutable `list` inside a frozen dataclass and mutating it. |
| `Enum dispatch` | Intermediate | `HANDLERS[event_type](payload)` | Replace long `if/elif` chains with typed enum-keyed dispatch tables. | Forgetting to handle missing enum keys when new members are added. |

## `dunder_method` (24)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `__init__` | Intermediate | `def __init__(self, ...): None` | Initialize a newly created instance. | Returning a non-None value from `__init__` raises `TypeError`. |
| `__new__` | Intermediate | `def __new__(cls, *args, **kw):` | Allocate and return a new instance (used for immutable subclasses). | Overriding `__new__` when `__init__` is sufficient. |
| `__repr__` | Intermediate | `def __repr__(self) -> str:` | Unambiguous developer representation used in logs and debuggers. | Including sensitive tokens or PII in `__repr__`. |
| `__str__` | Intermediate | `def __str__(self) -> str:` | Human-readable string representation. | Defining `__str__` without `__repr__` (lists display `__repr__`). |
| `__eq__` | Intermediate | `def __eq__(self, other: object) -> bool:` | Define value equality (`==`); return `NotImplemented` for unknown types. | Defining `__eq__` without `__hash__` silently makes instances unhashable. |
| `__hash__` | Intermediate | `def __hash__(self) -> int:` | Compute hash consistent with `__eq__` for dict/set membership. | Hashing mutable fields — mutating an object inside a `set` corrupts lookup. |
| `__lt__` | Intermediate | `def __lt__(self, other) -> bool:` | Less-than comparison used by `sorted()` and `heapq`. | Not returning `NotImplemented` when comparing incompatible types. |
| `__bool__` | Intermediate | `def __bool__(self) -> bool:` | Define truthiness for `if obj:` (falls back to `__len__`). | Returning non-bool from `__bool__` raises `TypeError`. |
| `__len__` | Intermediate | `def __len__(self) -> int:` | Return container size for `len(obj)`. | Returning negative integer from `__len__`. |
| `__iter__` | Intermediate | `def __iter__(self) -> Iterator[T]:` | Return an iterator enabling `for x in obj`. | Making `__iter__` return `self` without resetting state on re-iteration. |
| `__next__` | Intermediate | `def __next__(self) -> T:` | Return next element of an iterator or raise `StopIteration`. | Forgetting to raise `StopIteration` causing infinite loops. |
| `__getitem__` | Intermediate | `def __getitem__(self, key):` | Enable indexing `obj[key]` and slicing. | Raising `ValueError` instead of `KeyError`/`IndexError`. |
| `__contains__` | Intermediate | `def __contains__(self, item) -> bool:` | Implement `item in obj` membership test. | Falling back to $O(n)$ scan when an $O(1)$ set index is available. |
| `__call__` | Intermediate | `def __call__(self, *args, **kw):` | Allow an instance to be invoked like a function. | Overusing `__call__` when a named method is clearer. |
| `__enter__` | Intermediate | `def __enter__(self):` | Acquire resource on entering a `with` block. | Forgetting to return `self` (or resource) so `as var` binds `None`. |
| `__exit__` | Intermediate | `def __exit__(self, exc_type, exc, tb) -> bool:` | Release resource on exiting `with`; return True only to suppress exception. | Accidentally returning truthy value and swallowing exceptions. |
| `__aenter__` | Intermediate | `async def __aenter__(self):` | Async resource acquisition for `async with`. | Using sync `with` on an async context manager. |
| `__aexit__` | Intermediate | `async def __aexit__(self, et, e, tb):` | Async resource cleanup for `async with`. | Not awaiting cleanup coroutines inside `__aexit__`. |
| `__add__` | Intermediate | `def __add__(self, other):` | Implement `+` operator for domain value objects. | Adding two `Money` objects with different currencies without validation. |
| `__post_init__` | Intermediate | `def __post_init__(self) -> None:` | Dataclass hook for invariant validation right after `__init__`. | Assigning `self.x = ...` directly on `frozen=True` dataclass (use `object.__setattr__`). |
| `__getattr__` | Intermediate | `def __getattr__(self, name: str):` | Fallback hook called only when normal attribute lookup fails. | Confusing `__getattr__` with `__getattribute__` (causes recursion). |
| `__match_args__` | Intermediate | `__match_args__ = ('currency', 'amount')` | Define positional pattern order for `match`/`case`. | Assuming non-dataclass custom classes support positional patterns without `__match_args__`. |
| `__name__` | Intermediate | `if __name__ == '__main__':` | Module name; `'__main__'` when executed directly as a script. | Executing side effects at import time outside `if __name__ == '__main__'`. |
| `__all__` | Intermediate | `__all__ = ['Ledger', 'post_entry']` | Explicitly declare public symbols exported by a module. | Forgetting to update `__all__` when renaming public APIs. |

## `typing_api` (24)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `from __future__ import annotations` | Intermediate | `from __future__ import annotations` | Defer evaluation of type annotations to strings (PEP 563). | Using runtime introspection (like Pydantic) on local-scope forward refs without rebuilding. |
| `Any` | Intermediate | `x: Any` | Escape hatch disabling static type checking for a value. | Overusing `Any` where `object` or a `TypedDict`/`BaseModel` is safer. |
| `Union / \|` | Intermediate | `int \| str` | Type accepting any of the listed member types (PEP 604). | Forgetting to narrow union types with `isinstance()` before use. |
| `Optional` | Intermediate | `Optional[str]  # prefer str \| None` | Shorthand for `T \| None`. | Assuming `Optional[str]` makes a function parameter optional without `= None`. |
| `Literal` | Intermediate | `Literal['P0', 'P1', 'P2']` | Restrict value to exact compile-time literal constants. | Passing unvalidated runtime strings to `Literal` without checking. |
| `Final` | Intermediate | `MAX_RETRIES: Final[int] = 3` | Indicate constant variable or non-overridable method. | Expecting `Final` to raise at runtime (enforced by mypy/pyright). |
| `TypedDict` | Intermediate | `class TxDict(TypedDict): id: str; amount: str` | Type-check dictionary keys and value types. | Assuming `TypedDict` validates data at runtime (use Pydantic for runtime validation). |
| `NamedTuple` | Intermediate | `class Quote(NamedTuple): bid: Decimal; ask: Decimal` | Typed immutable tuple subclass with named fields. | Confusing `typing.NamedTuple` with `collections.namedtuple` (untyped). |
| `Callable` | Intermediate | `Callable[[Decimal], Decimal]` | Type hint for functions and callable objects. | Writing `Callable[str, int]` without inner list brackets `[[str], int]`. |
| `Sequence` | Intermediate | `Sequence[str]` | Read-only covariant sequence protocol (`list`, `tuple`, `str`). | Accepting `list[Base]` (invariant) when `Sequence[Base]` allows `list[Sub]`. |
| `Mapping` | Intermediate | `Mapping[str, Decimal]` | Read-only mapping protocol for function inputs. | Annotating read-only params as `dict[K, V]` preventing `MappingProxyType`. |
| `Iterable` | Intermediate | `Iterable[dict[str, Any]]` | Any object supporting `for x in obj`. | Iterating twice over an `Iterable` parameter (may be a single-pass generator). |
| `Iterator` | Intermediate | `Iterator[bytes]` | Return type for generators and single-pass iterators. | Annotating a generator that returns a value without `Generator[Y, S, R]`. |
| `Generator` | Intermediate | `Generator[YieldType, SendType, ReturnType]` | Full type annotation for coroutine/generator functions. | Using `Generator` when simpler `Iterator[Row]` suffices. |
| `TypeVar` | Intermediate | `T = TypeVar('T')` | Generic type variable preserving input/output type relationships. | Using `Any` instead of `TypeVar` and losing return type information. |
| `Generic` | Intermediate | `class Page(Generic[T]): items: list[T]` | Define parameterized generic classes. | Forgetting to parameterize generic class in strict mypy mode. |
| `ParamSpec` | Intermediate | `P = ParamSpec('P')` | Capture exact parameter specification for typed decorators. | Typing decorators as `Callable[..., Any]` erasing argument checking. |
| `Annotated` | Intermediate | `Annotated[Decimal, Field(gt=0)]` | Attach runtime metadata (FastAPI `Depends`, Pydantic `Field`) to types. | Expecting mypy to enforce runtime `Annotated` constraints. |
| `Self` | Intermediate | `def with_status(self, s: str) -> Self:` | Type hint returning the current class or subclass (Python 3.11+). | Hardcoding base class return type breaking subclass method chaining. |
| `Never / NoReturn` | Intermediate | `def fail(msg: str) -> NoReturn:` | Indicate function never returns normally or branch is unreachable. | Returning a value from a `NoReturn` function. |
| `TypeGuard` | Intermediate | `def is_str_list(val: list[object]) -> TypeGuard[list[str]]:` | User-defined type narrowing predicate for static checkers. | Writing an inaccurate `TypeGuard` check that misleads mypy. |
| `cast` | Intermediate | `cast(dict[str, Any], raw)` | Zero-runtime-cost static type assertion for mypy/pyright. | Assuming `cast()` converts or validates the object at runtime. |
| `overload` | Intermediate | `@overload` | Declare multiple input-to-output type signatures for one function. | Forgetting the concrete implementation function after `@overload` stubs. |
| `ClassVar` | Intermediate | `registry: ClassVar[dict[str, type]] = {}` | Mark attribute as class-level, excluded from dataclass/Pydantic fields. | Forgetting `ClassVar` so Pydantic treats a class constant as an instance field. |

## `asyncio_api` (22)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `asyncio.run` | Intermediate | `asyncio.run(main())` | Top-level entry point creating, running, and closing an event loop. | Calling `asyncio.run()` inside an already running loop (e.g. FastAPI/Jupyter). |
| `asyncio.gather` | Intermediate | `await asyncio.gather(*coros, return_exceptions=False)` | Run awaitables concurrently and collect results in order. | Not cancelling sibling tasks or ignoring exceptions with `return_exceptions=True`. |
| `asyncio.TaskGroup` | Intermediate | `async with asyncio.TaskGroup() as tg:` | Structured concurrency (Python 3.11+) cancelling siblings on first failure. | Not handling `ExceptionGroup` via `except*` when tasks fail. |
| `asyncio.create_task` | Intermediate | `task = asyncio.create_task(coro())` | Schedule coroutine concurrently on the running event loop. | Creating fire-and-forget tasks without keeping a strong reference (GC risk!). |
| `asyncio.Semaphore` | Intermediate | `sem = asyncio.Semaphore(10)` | Bound maximum concurrent async operations to protect downstreams. | Launching 10,000 unbounded `gather()` calls and exhausting sockets/rate limits. |
| `asyncio.timeout` | Intermediate | `async with asyncio.timeout(5.0):` | Deadline context manager cancelling slow async blocks (Python 3.11+). | Making network calls without any timeout. |
| `asyncio.wait_for` | Intermediate | `await asyncio.wait_for(coro(), timeout=5.0)` | Await single coroutine with timeout raising `TimeoutError`. | Swallowing `CancelledError` inside the timed-out coroutine. |
| `asyncio.sleep` | Intermediate | `await asyncio.sleep(0.1)` | Non-blocking async delay yielding control to the event loop. | Calling blocking `time.sleep()` inside `async def`! |
| `asyncio.to_thread` | Intermediate | `await asyncio.to_thread(blocking_fn, arg)` | Offload blocking sync I/O or CPU work to default thread pool. | Running sync `requests.get` or heavy disk I/O directly on the event loop. |
| `asyncio.Queue` | Intermediate | `q: asyncio.Queue[Event] = asyncio.Queue(maxsize=100)` | Async producer-consumer queue with backpressure. | Forgetting `q.task_done()` causing `await q.join()` to hang forever. |
| `asyncio.Lock` | Intermediate | `async with lock:` | Coroutine-safe mutual exclusion lock. | Using `threading.Lock` inside `async def` (deadlocks the event loop). |
| `asyncio.Event` | Intermediate | `ev = asyncio.Event(); await ev.wait()` | Signal readiness or shutdown across multiple coroutines. | Using `Event` as a single-consumer queue instead of `asyncio.Queue`. |
| `asyncio.wait` | Intermediate | `done, pending = await asyncio.wait(tasks, return_when=FIRST_COMPLETED)` | Wait for tasks with fine-grained completion control. | Forgetting to cancel and await `pending` tasks. |
| `asyncio.as_completed` | Intermediate | `for fut in asyncio.as_completed(coros):` | Process concurrent tasks as soon as each finishes. | Expecting results in original submission order. |
| `asyncio.shield` | Intermediate | `await asyncio.shield(critical_commit())` | Protect an awaitable from outer cancellation. | Forgetting that outer coroutine still receives `CancelledError`. |
| `asyncio.CancelledError` | Intermediate | `except asyncio.CancelledError:` | BaseException raised when a task is cancelled (always re-raise!). | Catching `CancelledError` and not re-raising, breaking shutdown. |
| `asyncio.get_running_loop` | Intermediate | `loop = asyncio.get_running_loop()` | Retrieve the active event loop inside a coroutine. | Using deprecated `asyncio.get_event_loop()`. |
| `asyncio.Condition` | Intermediate | `async with cond: await cond.wait()` | Coordinate complex state transitions between coroutines. | Using `if` instead of `while`/predicate on condition wakeup. |
| `asyncio.BoundedSemaphore` | Intermediate | `asyncio.BoundedSemaphore(5)` | Semaphore that raises `ValueError` if released more times than acquired. | Calling `.release()` manually instead of `async with sem:`. |
| `asyncio.create_subprocess_exec` | Intermediate | `await asyncio.create_subprocess_exec('ruff', 'check')` | Spawn non-blocking subprocess without shell invocation. | Not calling `await proc.communicate()` causing pipe deadlock. |
| `async for` | Intermediate | `async for msg in consumer:` | Iterate over an asynchronous stream (`__aiter__`/`__anext__`). | Using plain `for` on an async generator. |
| `async with` | Intermediate | `async with httpx.AsyncClient() as client:` | Enter/exit an async context manager cleanly. | Creating a new `AsyncClient` per request instead of sharing connection pool. |

## `testing_api` (18)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `pytest.fixture` | Beginner | `@pytest.fixture(scope='function')` | Provide reusable, auto-cleaned test dependencies. | Using `scope='session'` for mutable state mutated by individual tests. |
| `pytest.mark.parametrize` | Beginner | `@pytest.mark.parametrize('inp,exp', [...])` | Run one test function across many input/expected cases. | Duplicating test functions instead of parametrizing cases. |
| `pytest.raises` | Beginner | `with pytest.raises(ValueError, match='...'):` | Assert that a block raises a specific exception and message. | Omitting `match=` and accidentally passing on an unrelated error. |
| `pytest.approx` | Beginner | `assert actual == pytest.approx(1.23, rel=1e-6)` | Tolerance-based floating-point assertion in tests. | Using `pytest.approx` on exact `Decimal` ledger checks. |
| `tmp_path` | Beginner | `def test_export(tmp_path: Path):` | Built-in pytest fixture providing a unique temporary `Path` per test. | Writing test artifacts into the repo working tree. |
| `monkeypatch` | Beginner | `monkeypatch.setenv('APP_ENV', 'test')` | Safely patch env vars, attributes, or dict entries for one test. | Mutating `os.environ` directly without teardown. |
| `caplog` | Beginner | `caplog.at_level(logging.WARNING)` | Capture and assert stdlib log records emitted during a test. | Not asserting on structured error/audit logs. |
| `capsys` | Beginner | `captured = capsys.readouterr()` | Capture stdout and stderr emitted by CLI commands. | Leaving noisy debug prints unchecked. |
| `pytest.mark.skipif` | Beginner | `@pytest.mark.skipif(cond, reason='...')` | Conditionally skip tests when optional infra/cloud is absent. | Silently passing instead of explicitly marking skipped. |
| `pytest.mark.xfail` | Beginner | `@pytest.mark.xfail(strict=True, reason='...')` | Mark a known bug test that is expected to fail until fixed. | Using `xfail` without `strict=True`, hiding unexpected passes. |
| `pytest.fail` | Beginner | `pytest.fail('reason')` | Explicitly fail a test with a diagnostic message. | Using `assert False` without context. |
| `unittest.mock.Mock` | Beginner | `Mock(spec=LedgerRepo)` | Configurable test double recording calls and arguments. | Creating `Mock()` without `spec=`, allowing typos in mocked method names! |
| `unittest.mock.AsyncMock` | Beginner | `AsyncMock(return_value={'ok': True})` | Async-compatible mock for `await`-ed coroutines. | Using sync `Mock` for an async method causing `TypeError`. |
| `unittest.mock.patch` | Beginner | `with patch('pkg.mod.func') as m:` | Temporarily replace a symbol at its lookup target. | Patching where a function is defined instead of where it is imported. |
| `hypothesis.given` | Beginner | `@given(st.decimals(min_value=0, max_value=10**9, places=2))` | Generate hundreds of randomized property-based test cases. | Allowing `NaN`/`Infinity` in `st.decimals` without `allow_nan=False`. |
| `hypothesis.strategies` | Beginner | `st.text(), st.integers(), st.decimals()` | Composable data generators for property-based testing. | Over-filtering strategies with `.filter()` causing slow health-check failures. |
| `TestClient (FastAPI)` | Beginner | `with TestClient(app) as client:` | In-process ASGI HTTP client triggering FastAPI lifespan events. | Calling `TestClient(app)` without `with` block, skipping lifespan startup/shutdown. |
| `httpx.AsyncClient(ASGITransport)` | Beginner | `AsyncClient(transport=ASGITransport(app=app), base_url='http://test')` | True async integration testing of FastAPI apps. | Forgetting `base_url` when constructing `AsyncClient` with `ASGITransport`. |

## `serialization_api` (16)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `json.dumps` | Intermediate | `json.dumps(obj, ensure_ascii=False, sort_keys=True)` | Serialize Python object to JSON string. | Allowing `NaN`/`Infinity` (`allow_nan=True` by default) producing invalid RFC 8259 JSON. |
| `json.loads` | Intermediate | `json.loads(raw, parse_float=Decimal)` | Deserialize JSON string; `parse_float=Decimal` preserves financial precision. | Parsing currency JSON numbers as binary float. |
| `yaml.safe_load` | Intermediate | `yaml.safe_load(text)` | Safely parse YAML into basic Python types. | Calling `yaml.load()` without `SafeLoader` (arbitrary code execution!). |
| `yaml.safe_dump` | Intermediate | `yaml.safe_dump(data, sort_keys=False)` | Serialize Python dicts/lists to clean YAML. | Emitting Python-specific YAML tags with `yaml.dump`. |
| `tomllib.loads` | Intermediate | `tomllib.loads(text)` | Stdlib read-only TOML parser (Python 3.11+). | Opening TOML file in text mode for `tomllib.load(fp)` (requires binary `'rb'`). |
| `base64.urlsafe_b64encode` | Intermediate | `base64.urlsafe_b64encode(raw).decode('ascii')` | URL-safe Base64 encoding for JWTs and opaque cursors. | Treating Base64 as encryption (it is plain reversible encoding!). |
| `pyarrow.parquet.write_table` | Intermediate | `pq.write_table(tbl, path, compression='zstd')` | Write columnar Arrow table to Parquet with ZSTD/Snappy compression. | Writing thousands of tiny 10 KB Parquet files (small-files problem). |
| `pyarrow.parquet.read_table` | Intermediate | `pq.read_table(path, columns=['id', 'amt'])` | Read Parquet with column pruning and row-group predicate pushdown. | Reading all 100 columns when only 3 are needed. |
| `pyarrow.ipc` | Intermediate | `pa.ipc.new_stream(sink, schema)` | Zero-copy Arrow IPC wire/disk serialization. | Using CSV instead of Arrow IPC for inter-process columnar transfer. |
| `pickle (security caution)` | Intermediate | `pickle.loads(data)  # TRUSTED ONLY` | Python-specific object serializer — NEVER unpickle untrusted bytes. | Unpickling network/user data enables immediate Remote Code Execution. |
| `csv.writer` | Intermediate | `csv.writer(f, quoting=csv.QUOTE_MINIMAL)` | Stream structured rows to RFC 4180 CSV. | Exporting unsanitized leading `=`, `+`, `-`, `@` cells (Excel CSV formula injection). |
| `struct.pack` | Intermediate | `struct.pack('>I', length)` | Pack/unpack fixed-width binary network frames. | Omitting explicit endianness (`>` big-endian) causing arch mismatches. |
| `zlib.compress` | Intermediate | `zlib.compress(data, level=6)` | Fast stdlib DEFLATE compression for payloads. | Decompressing untrusted input without size cap (zip-bomb DoS). |
| `dataclass.asdict` | Intermediate | `dataclasses.asdict(obj)` | Recursively convert dataclass instance to nested dicts. | `asdict()` deep-copies every field, which can be slow in hot loops. |
| `Pydantic model_dump_json` | Intermediate | `model.model_dump_json()` | Rust-accelerated JSON serialization directly from Pydantic v2. | Calling `json.dumps(model.model_dump())` when `model_dump_json()` is faster. |
| `Pydantic TypeAdapter` | Intermediate | `TypeAdapter(list[Payment]).validate_json(raw)` | Validate/serialize arbitrary Python types without a wrapper `BaseModel`. | Instantiating `TypeAdapter` inside a tight loop instead of once at module level. |

## `database_api` (16)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `DB-API 2.0 connect` | Intermediate | `conn = driver.connect(dsn)` | Standard Python database connection factory (PEP 249). | Hardcoding plaintext DB passwords in DSN strings. |
| `cursor.execute (parameterized)` | Intermediate | `cur.execute('SELECT * FROM t WHERE id = ?', (id,))` | Execute SQL safely with bound parameters preventing SQL injection. | Using `%` or f-string interpolation for SQL parameters. |
| `cursor.executemany` | Intermediate | `cur.executemany(sql, rows)` | Batch-execute parameterized DML statements. | Running 10,000 individual `execute()` + `commit()` calls. |
| `cursor.fetchmany` | Intermediate | `cur.fetchmany(size=1000)` | Stream query results in bounded batches. | Calling `fetchall()` on an unbounded multi-million-row table. |
| `conn.commit` | Intermediate | `conn.commit()` | Durably commit the current ACID transaction. | Leaving open idle-in-transaction sessions holding row locks. |
| `conn.rollback` | Intermediate | `conn.rollback()` | Abort and undo uncommitted changes on error. | Catching an exception without rolling back, leaving a poisoned connection. |
| `SAVEPOINT` | Intermediate | `SAVEPOINT sp1; ROLLBACK TO sp1;` | Nested partial rollback within a larger database transaction. | Assuming `ROLLBACK` only undoes the inner step without a savepoint. |
| `SELECT ... FOR UPDATE` | Intermediate | `SELECT balance FROM accts WHERE id = :id FOR UPDATE` | Pessimistic row-level lock preventing double-spend races. | Locking rows in inconsistent account ID order causing deadlocks. |
| `Optimistic concurrency (version)` | Intermediate | `UPDATE accts SET bal=:b, ver=ver+1 WHERE id=:id AND ver=:v` | Lock-free conflict detection via monotonic version column. | Ignoring `rowcount == 0` and silently losing updates. |
| `UPSERT (ON CONFLICT)` | Intermediate | `INSERT INTO t ... ON CONFLICT (id) DO UPDATE SET ...` | Idempotent insert-or-update enforcing exactly-once writes. | Retrying plain `INSERT` without idempotency key causing duplicate postings. |
| `B-Tree Index` | Intermediate | `CREATE INDEX idx_tx_acct_ts ON tx(acct_id, created_at)` | Balanced tree index accelerating equality and range predicates. | Indexing low-cardinality booleans or wrong leading column order. |
| `Keyset Pagination` | Intermediate | `WHERE (created_at, id) < (:ts, :id) ORDER BY created_at DESC, id DESC LIMIT 50` | Constant-time cursor pagination avoiding slow `OFFSET` scans. | Using `OFFSET 100000` which forces the DB to scan and discard 100k rows. |
| `Connection Pool` | Intermediate | `pool_size=10, max_overflow=20, pool_pre_ping=True` | Reuse TCP/TLS DB connections safely across concurrent requests. | Opening a fresh DB connection on every HTTP request. |
| `Read-Committed vs Serializable` | Intermediate | `SET TRANSACTION ISOLATION LEVEL SERIALIZABLE` | Control visibility of concurrent transactions and anomaly prevention. | Assuming default Read Committed prevents phantom reads in balance checks. |
| `EXPLAIN (ANALYZE, BUFFERS)` | Intermediate | `EXPLAIN (ANALYZE, BUFFERS) SELECT ...` | Inspect actual query runtime, index usage, and disk buffer hits. | Optimizing queries by guesswork instead of reading the execution plan. |
| `Zero-downtime expand/contract DDL` | Intermediate | `ADD COLUMN -> backfill -> switch reads -> DROP old` | Safe backward-compatible schema migrations for live APIs. | Running `ALTER TABLE ... ADD COLUMN ... NOT NULL` without default on huge tables. |

## `fastapi_api` (24)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `FastAPI` | Intermediate | `app = FastAPI(title='Banking API', lifespan=lifespan)` | Main ASGI application instance with OpenAPI and middleware. | Creating global DB engines at import time instead of inside `lifespan`. |
| `APIRouter` | Intermediate | `router = APIRouter(prefix='/v1/payments', tags=['payments'])` | Modularize endpoints by domain bounded context. | Putting all 50 endpoints inside a single monolithic `main.py`. |
| `Depends` | Intermediate | `def route(repo: Repo = Depends(get_repo)):` | Declarative dependency injection for auth, DB sessions, and config. | Calling heavy I/O dependencies repeatedly without caching per request. |
| `HTTPException` | Intermediate | `raise HTTPException(status_code=403, detail='Forbidden')` | Return structured HTTP error responses cleanly. | Leaking internal stack traces or SQL errors in `detail`. |
| `status` | Intermediate | `status.HTTP_201_CREATED` | Readable HTTP status code constants. | Returning HTTP 200 for validation failures or newly created resources. |
| `Query` | Intermediate | `limit: Annotated[int, Query(ge=1, le=200)] = 50` | Validate and bound URL query parameters. | Accepting unbounded `limit` allowing clients to request 10M rows. |
| `Path (FastAPI)` | Intermediate | `account_id: Annotated[str, Path(pattern='^[A-Z0-9-]{6,32}$')]` | Validate URL path parameters with regex/bounds. | Trusting raw path strings in downstream file or SQL queries. |
| `Header` | Intermediate | `x_idempotency_key: Annotated[str, Header()]` | Extract and validate HTTP request headers. | Forgetting FastAPI converts underscores to hyphens in header names. |
| `Body` | Intermediate | `payload: Annotated[PaymentCreate, Body()]` | Parse and validate JSON request bodies against Pydantic models. | Accepting untyped `dict` bodies bypassing schema validation. |
| `response_model` | Intermediate | `@router.get('/me', response_model=UserPublic)` | Filter and validate outbound JSON to prevent accidental PII leaks. | Returning raw ORM models directly, leaking password hashes or internal flags. |
| `BackgroundTasks` | Intermediate | `background_tasks.add_task(send_audit, event)` | Schedule lightweight post-response tasks inside the same process. | Using `BackgroundTasks` for critical durable workflows (lost on pod restart!). |
| `lifespan` | Intermediate | `@asynccontextmanager async def lifespan(app): yield` | Manage async startup/shutdown of DB pools and HTTP clients. | Using deprecated `@app.on_event('startup')`. |
| `CORSMiddleware` | Intermediate | `app.add_middleware(CORSMiddleware, allow_origins=[...])` | Enforce explicit cross-origin browser access policies. | Combining `allow_origins=['*']` with `allow_credentials=True`. |
| `Request` | Intermediate | `request.state.correlation_id` | Access raw ASGI request metadata, headers, and per-request state. | Reading `await request.body()` in middleware without re-exposing stream. |
| `JSONResponse` | Intermediate | `JSONResponse(status_code=429, content={'detail': 'Rate limited'})` | Return custom JSON response with explicit status and headers. | Bypassing `response_model` validation unintentionally. |
| `StreamingResponse` | Intermediate | `StreamingResponse(csv_generator(), media_type='text/csv')` | Stream large exports chunk-by-chunk without buffering in RAM. | Materializing full export list before passing to `StreamingResponse`. |
| `Security / HTTPBearer` | Intermediate | `scheme = HTTPBearer(auto_error=True)` | Extract Bearer JWT tokens and document OpenAPI security schemes. | Validating only token presence without verifying signature, `iss`, `aud`, and `exp`. |
| `app.exception_handler` | Intermediate | `@app.exception_handler(DomainError)` | Translate domain exceptions into consistent RFC 7807 error payloads. | Catching `Exception` without logging correlation ID and traceback. |
| `app.dependency_overrides` | Intermediate | `app.dependency_overrides[get_repo] = lambda: fake_repo` | Swap dependencies cleanly in pytest integration tests. | Forgetting `app.dependency_overrides.clear()` in test teardown. |
| `UploadFile` | Intermediate | `file: UploadFile` | Spooled async file upload preventing memory exhaustion. | Reading unbounded uploads without enforcing max size and MIME allow-list. |
| `WebSocket` | Intermediate | `@app.websocket('/ws/alerts')` | Full-duplex real-time event streaming to dashboards. | Not authenticating WebSocket handshake or handling `WebSocketDisconnect`. |
| `Middleware (BaseHTTPMiddleware)` | Intermediate | `@app.middleware('http')` | Cross-cutting correlation ID, timing, and security header injection. | Doing heavy blocking work in middleware affecting every route. |
| `OpenAPI schema customization` | Intermediate | `app.openapi()` | Expose versioned machine-readable OpenAPI 3.1 contract. | Exposing `/docs` and `/openapi.json` unauthenticated on public internet APIs. |
| `sync def vs async def routes` | Intermediate | `def sync_route() vs async def async_route()` | FastAPI runs sync `def` routes in a threadpool and `async def` on the event loop. | Using `async def` with synchronous blocking DB drivers, freezing all requests! |

## `pydantic_api` (20)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `BaseModel` | Beginner | `class Payment(BaseModel): ...` | Typed runtime-validated data model powered by `pydantic-core`. | Mutating models freely when `frozen=True` is safer for domain events. |
| `Field` | Beginner | `amount: Decimal = Field(gt=0, max_digits=18, decimal_places=2)` | Attach validation constraints, defaults, aliases, and OpenAPI metadata. | Using `default=[]` instead of `default_factory=list`. |
| `ConfigDict` | Beginner | `model_config = ConfigDict(extra='forbid', frozen=True)` | Configure strictness, immutability, ORM mode, and extra-field policy. | Leaving `extra='ignore'` on security-sensitive payloads silently dropping typos. |
| `@field_validator` | Beginner | `@field_validator('currency') @classmethod` | Custom validation/normalization for one or more fields. | Forgetting `@classmethod` under `@field_validator`. |
| `@model_validator` | Beginner | `@model_validator(mode='after')` | Cross-field invariant validation after all fields are parsed. | Trying to access raw unparsed dict in `mode='after'`. |
| `model_validate` | Beginner | `Payment.model_validate(raw_dict)` | Validate and construct model from a Python dict or ORM object. | Using legacy v1 `.parse_obj()` in Pydantic v2. |
| `model_validate_json` | Beginner | `Payment.model_validate_json(raw_bytes)` | Parse and validate JSON directly in Rust in a single pass. | Calling `json.loads()` first then `model_validate()`, doing double work. |
| `model_dump` | Beginner | `tx.model_dump(mode='json', exclude_none=True)` | Export model to plain Python dict (or JSON-safe primitives). | Using `model_dump()` without `mode='json'` when passing to plain `json.dumps`. |
| `model_dump_json` | Beginner | `tx.model_dump_json(by_alias=True)` | Serialize model directly to JSON string in Rust. | Using legacy v1 `.json()` method. |
| `model_copy` | Beginner | `tx.model_copy(update={'status': 'APPROVED'})` | Create a copy of a frozen model with targeted updates. | Remembering `model_copy(update=...)` does NOT re-run validators! |
| `model_json_schema` | Beginner | `Payment.model_json_schema()` | Generate standard JSON Schema 2020-12 from a Pydantic model. | Hand-writing separate JSON Schema files that drift from Python models. |
| `SecretStr` | Beginner | `api_key: SecretStr` | Mask sensitive string values in `repr()`, logs, and plain dumps. | Logging `get_secret_value()` accidentally. |
| `ValidationError` | Beginner | `except ValidationError as exc:` | Structured exception carrying exact field paths and error codes. | Returning raw internal exception strings instead of sanitized `exc.errors()`. |
| `computed_field` | Beginner | `@computed_field @property` | Include derived read-only properties in serialization and JSON Schema. | Doing side-effecting I/O inside a `@computed_field`. |
| `BaseSettings` | Beginner | `class Settings(BaseSettings):` | Load and validate typed configuration from environment and `.env`. | Committing real `.env` secrets instead of `.env.example`. |
| `StrictStr / StrictInt` | Beginner | `StrictInt / ConfigDict(strict=True)` | Disable implicit type coercion (e.g., `'123'` -> `123`). | Enabling `strict=True` on query params (HTTP query strings are always `str`). |
| `Discriminated Union` | Beginner | `Annotated[SepaTx \| SwiftTx, Field(discriminator='rail')]` | Fast $O(1)$ union dispatch using a literal tag field. | Using plain untagged unions that try every variant and produce noisy errors. |
| `from_attributes=True` | Beginner | `ConfigDict(from_attributes=True)` | Construct Pydantic DTOs directly from SQLAlchemy ORM objects. | Triggering N+1 lazy-loaded SQLAlchemy relationships during validation. |
| `AliasChoices` | Beginner | `Field(validation_alias=AliasChoices('tx_id', 'transactionId'))` | Accept multiple input key names during schema migrations. | Confusing `validation_alias` with `serialization_alias`. |
| `HttpUrl / AnyUrl` | Beginner | `endpoint: HttpUrl` | Validate well-formed HTTP/HTTPS URLs. | Assuming `HttpUrl` blocks internal SSRF IP addresses (add explicit host check!). |

## `sqlalchemy_api` (20)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `create_engine` | Intermediate | `engine = create_engine(url, pool_pre_ping=True)` | Create a pooled database engine factory. | Creating a new `Engine` per HTTP request instead of once per process. |
| `create_async_engine` | Intermediate | `engine = create_async_engine('postgresql+asyncpg://...')` | Create an asyncio-native pooled SQLAlchemy engine. | Using sync `psycopg2` URL with `create_async_engine`. |
| `DeclarativeBase` | Intermediate | `class Base(DeclarativeBase): pass` | SQLAlchemy 2.0 typed base class for ORM models. | Mixing legacy 1.x `declarative_base()` with 2.0 `Mapped` types. |
| `Mapped & mapped_column` | Intermediate | `id: Mapped[str] = mapped_column(String(36), primary_key=True)` | PEP 484 typed ORM column declarations. | Using `Float` column type for currency instead of `Numeric(18, 2)`. |
| `Session` | Intermediate | `with Session(engine) as session:` | Unit-of-work identity map managing ORM objects and transactions. | Sharing one `Session` across concurrent threads or async tasks. |
| `AsyncSession` | Intermediate | `async with async_sessionmaker(engine)() as session:` | Async unit-of-work session for FastAPI endpoints. | Triggering implicit sync lazy loads on `AsyncSession` (`MissingGreenlet` error). |
| `select` | Intermediate | `stmt = select(Ledger).where(Ledger.account_id == acct_id)` | SQLAlchemy 2.0 unified composable SELECT construct. | Using legacy 1.x `session.query()` style in new code. |
| `session.scalars` | Intermediate | `rows = session.scalars(stmt).all()` | Return unpacked ORM instances or single column values. | Forgetting `.unique()` when using `joinedload` on collections. |
| `session.scalar` | Intermediate | `total = session.scalar(select(func.sum(Ledger.amount)))` | Return single scalar value or `None`. | Assuming `func.sum()` returns `0` on empty table (returns `None`). |
| `insert / on_conflict_do_update` | Intermediate | `pg_insert(Tbl).values(...).on_conflict_do_nothing()` | Dialect-specific idempotent bulk UPSERT. | Ignoring unique constraint conflicts in retryable ETL jobs. |
| `update` | Intermediate | `update(Account).where(Account.id == id).values(status='CLOSED')` | Core bulk UPDATE statement without loading rows into Python. | Forgetting `.where()` clause and updating every row in the table! |
| `delete` | Intermediate | `delete(SessionToken).where(SessionToken.expires_at < now)` | Core bulk DELETE statement. | Hard-deleting immutable banking audit rows instead of append-only reversal. |
| `text (parameterized)` | Intermediate | `text('SELECT * FROM ledger WHERE id = :id')` | Safely embed raw SQL with `:param` bindings. | Interpolating f-strings inside `text(f'...')` (SQL injection!). |
| `relationship` | Intermediate | `entries: Mapped[list['Entry']] = relationship(back_populates='account')` | Declare ORM parent-child associations. | Leaving default `lazy='select'` causing N+1 query storms. |
| `selectinload` | Intermediate | `select(Account).options(selectinload(Account.entries))` | Eager-load collections in 2 clean queries avoiding N+1. | Not inspecting emitted SQL with `echo=True` during dev. |
| `func` | Intermediate | `func.coalesce(func.sum(Ledger.amount), 0)` | Invoke SQL database functions cleanly in Core/ORM. | Using Python `sum()` over fetched rows instead of SQL `func.sum()`. |
| `Index / UniqueConstraint` | Intermediate | `Index('idx_acct_dt', 'account_id', 'value_date')` | Declare composite indexes and uniqueness directly on models. | Adding constraints only in Python validators without DB-level enforcement. |
| `session.flush` | Intermediate | `session.flush()` | Send pending SQL to DB inside transaction to populate PKs without committing. | Assuming `flush()` commits the transaction durably. |
| `session.begin_nested` | Intermediate | `with session.begin_nested(): ...` | Issue a SQL `SAVEPOINT` for recoverable sub-operations. | Not catching `IntegrityError` around the nested savepoint. |
| `expire_on_commit=False` | Intermediate | `async_sessionmaker(engine, expire_on_commit=False)` | Prevent post-commit attribute expiration in async services. | Accessing ORM attributes after `await session.commit()` with expiration enabled. |

## `pandas_polars_api` (26)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `pl.DataFrame` | Intermediate | `pl.DataFrame({'id': [1, 2], 'amt': [10.0, 20.0]})` | Eager columnar Rust-backed Polars DataFrame. | Iterating row-by-row over a DataFrame with `for row in df.iter_rows()` when expressions exist. |
| `pl.LazyFrame / scan_parquet` | Intermediate | `pl.scan_parquet('bronze/*.parquet')` | Lazy query plan enabling predicate and projection pushdown. | Calling `.collect()` too early before filters and projections. |
| `pl.col` | Intermediate | `pl.col('amount')` | Expression referencing one or more columns. | Mixing Python `and`/`or` instead of `&`/`\|` in Polars expressions. |
| `pl.DataFrame.with_columns` | Intermediate | `df.with_columns((pl.col('qty') * pl.col('px')).alias('notional'))` | Add or transform columns in parallel. | Mutating columns in place (Polars DataFrames are functionally transformed). |
| `pl.DataFrame.filter` | Intermediate | `df.filter(pl.col('amount') > 0)` | Filter rows using vectorized boolean expressions. | Forgetting parentheses around bitwise `&` / `\|` predicates. |
| `pl.DataFrame.group_by` | Intermediate | `df.group_by('ccy').agg(pl.col('amt').sum())` | Multithreaded hash aggregation. | Assuming `group_by` preserves input row order without `maintain_order=True`. |
| `pl.when / then / otherwise` | Intermediate | `pl.when(cond).then(a).otherwise(b)` | Vectorized conditional branching expression. | Using Python `apply`/`map_elements` for simple conditionals. |
| `pl.Expr.over` | Intermediate | `pl.col('amt').sum().over('account_id')` | Window function computed per partition without collapsing rows. | Using slow self-joins instead of `.over()` window expressions. |
| `pl.DataFrame.join` | Intermediate | `left.join(right, on='account_id', how='left')` | Fast parallel hash/sort-merge join. | Omitting `validate='m:1'` and silently causing row explosion on duplicate keys! |
| `pl.LazyFrame.sink_parquet` | Intermediate | `lf.sink_parquet('gold.parquet')` | Streaming execution writing directly to Parquet without full RAM materialization. | Calling `.collect().write_parquet()` on datasets larger than RAM. |
| `pl.DataFrame.to_arrow` | Intermediate | `tbl = df.to_arrow()` | Zero-copy export to PyArrow Table for DuckDB or Delta Lake. | Converting Polars -> Pandas -> Arrow unnecessarily. |
| `pl.Decimal` | Intermediate | `pl.Decimal(precision=18, scale=2)` | Fixed-point decimal column dtype in Polars. | Leaving monetary columns as `Float64` introducing rounding drift. |
| `pl.Expr.is_null / fill_null` | Intermediate | `pl.col('fee').fill_null(0)` | Handle missing values explicitly in expressions. | Confusing Polars `null` with IEEE floating-point `NaN`. |
| `pl.DataFrame.sort` | Intermediate | `df.sort('created_at', descending=True)` | Multithreaded sort over one or more columns. | Sorting before filtering, doing wasted work. |
| `pl.DataFrame.unique` | Intermediate | `df.unique(subset=['tx_id'], keep='last')` | Deduplicate rows by key columns. | Using `unique()` without `maintain_order` when deterministic tie-breaking matters. |
| `pd.read_parquet` | Intermediate | `pd.read_parquet(path, columns=[...])` | Load Parquet into Pandas DataFrame via PyArrow. | Using CSV for large intermediate files instead of Parquet. |
| `pd.DataFrame.loc` | Intermediate | `df.loc[df['amount'] > 0, ['id', 'amount']]` | Label-based selection and assignment. | Chained indexing `df[mask]['tier'] = 'HIGH'` causing `SettingWithCopyWarning`. |
| `pd.DataFrame.iloc` | Intermediate | `df.iloc[:10, :3]` | Integer-position-based indexing. | Confusing inclusive `.loc[0:5]` with exclusive `.iloc[0:5]`. |
| `pd.DataFrame.assign` | Intermediate | `df.assign(net=lambda d: d['cr'] - d['dr'])` | Functional method-chaining column creation. | Mutating input DataFrames passed into pure helper functions. |
| `pd.DataFrame.groupby` | Intermediate | `df.groupby('ccy', as_index=False)['amt'].sum()` | Split-apply-combine aggregation in Pandas. | Forgetting `dropna=False` silently dropping null group keys. |
| `pd.merge` | Intermediate | `pd.merge(a, b, on='id', how='left', validate='many_to_one')` | Relational join between two Pandas DataFrames. | Omitting `validate=` and silently multiplying rows on non-unique keys. |
| `pd.to_datetime` | Intermediate | `pd.to_datetime(s, utc=True, errors='coerce')` | Vectorized timestamp parsing. | Parsing mixed date formats without explicit `format=` or `utc=True`. |
| `pd.concat` | Intermediate | `pd.concat(frames, ignore_index=True)` | Concatenate a list of DataFrames in one allocation. | Appending DataFrames one-by-one inside a `for` loop ($O(n^2)$ copies). |
| `pd.DataFrame.memory_usage` | Intermediate | `df.memory_usage(deep=True).sum()` | Measure actual DataFrame RAM consumption including Python strings. | Omitting `deep=True` which vastly underreports `object` string columns. |
| `pd.DataFrame.query` | Intermediate | `df.query('amount > 1000 and status == "SETTLED"')` | Readable string expression filtering. | Interpolating untrusted user strings into `.query()`. |
| `pd.DataFrame.pipe` | Intermediate | `df.pipe(clean_ccy).pipe(validate_schema)` | Compose clean readable DataFrame transformation pipelines. | Writing 200-line monolithic notebook cells instead of composable functions. |

## `duckdb_api` (18)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `duckdb.connect` | Intermediate | `con = duckdb.connect(':memory:')` | Open in-memory or file-backed analytical DuckDB database. | Opening one persistent `.duckdb` file for concurrent writes from multiple processes. |
| `con.execute` | Intermediate | `con.execute('SELECT * FROM t WHERE ccy = ?', ['USD'])` | Execute parameterized analytical SQL query. | Concatenating SQL strings instead of `?` bind parameters. |
| `con.sql` | Intermediate | `rel = con.sql('SELECT * FROM df WHERE amount > 0')` | Build a lazy DuckDB Relation queryable via SQL or relational API. | Forgetting `con.sql()` is lazy until `.pl()`, `.df()`, or `.fetchall()` is called. |
| `read_parquet` | Intermediate | `SELECT * FROM read_parquet('data/**/*.parquet', hive_partitioning=true)` | Query partitioned Parquet files directly with predicate pushdown. | Loading Parquet into Pandas first just to query it in DuckDB. |
| `read_csv` | Intermediate | `SELECT * FROM read_csv('raw.csv', auto_detect=true)` | Parallel C++ CSV sniffer and reader. | Relying on auto-detect for leading-zero account IDs (force `types={'acct_id': 'VARCHAR'}`). |
| `COPY ... TO (FORMAT PARQUET)` | Intermediate | `COPY (SELECT ...) TO 'out.parquet' (FORMAT PARQUET, COMPRESSION ZSTD)` | Stream query output directly to compressed Parquet files. | Exporting large tables via Python loops instead of native `COPY TO`. |
| `rel.pl()` | Intermediate | `polars_df = con.sql('...').pl()` | Zero-copy export of DuckDB query result to Polars DataFrame via Arrow. | Exporting via `.fetchall()` into Python tuples when `.pl()`/`.arrow()` is zero-copy. |
| `rel.arrow()` | Intermediate | `arrow_tbl = con.sql('...').arrow()` | Zero-copy export to PyArrow Table. | Materializing huge result sets instead of `.fetch_arrow_reader()`. |
| `con.register` | Intermediate | `con.register('ledger_view', polars_df)` | Expose an in-memory Polars/Pandas/Arrow table to SQL with zero copy. | Assuming `register()` copies data (it references the in-memory object). |
| `QUALIFY` | Intermediate | `SELECT *, row_number() OVER (PARTITION BY id ORDER BY ts DESC) rn FROM t QUALIFY rn = 1` | Filter window function results without an outer CTE. | Writing verbose nested subqueries where `QUALIFY` is cleaner. |
| `ASOF JOIN` | Intermediate | `SELECT * FROM trades t ASOF JOIN quotes q ON t.sym = q.sym AND t.ts >= q.ts` | Match each event to the latest preceding timestamp in another table. | Using a Cartesian range join that blows up memory. |
| `PIVOT / UNPIVOT` | Intermediate | `PIVOT ledger ON ccy USING sum(amount) GROUP BY account_id` | Native SQL pivoting for cross-currency summary matrices. | Manually writing 20 `CASE WHEN` pivot expressions. |
| `SUMMARIZE` | Intermediate | `SUMMARIZE SELECT * FROM read_parquet('tx.parquet')` | Instant column-level profiling (min, max, approx_unique, null%). | Writing ad-hoc profiling queries before checking `SUMMARIZE`. |
| `DECIMAL(18, 2)` | Intermediate | `CAST(amount AS DECIMAL(18, 2))` | Exact fixed-point SQL decimal arithmetic in DuckDB. | Summing `DOUBLE` columns in regulatory reconciliations. |
| `PRAGMA threads / memory_limit` | Intermediate | `SET memory_limit = '2GB'; SET threads = 4;` | Bound DuckDB resource consumption inside containers. | Running unbounded DuckDB inside a 1 GiB container triggering OOMKill. |
| `EXPLAIN ANALYZE (DuckDB)` | Intermediate | `EXPLAIN ANALYZE SELECT ...` | Inspect DuckDB vectorized pipeline operators and actual timings. | Ignoring filter pushdown verification on Parquet scans. |
| `CREATE MACRO` | Intermediate | `CREATE MACRO net_bps(a, b) AS ((a - b) / NULLIF(b, 0)) * 10000` | Reusable parameterized SQL expression macros. | Dividing without `NULLIF(b, 0)` causing division-by-zero errors. |
| `fetch_arrow_reader` | Intermediate | `reader = con.execute(sql).fetch_arrow_reader(batch_size=10000)` | Stream Arrow RecordBatches for out-of-core processing. | Calling `.fetchall()` on millions of rows. |

## `pyspark_ref` (18)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `SparkSession.builder` | Advanced | `SparkSession.builder.appName('lakehouse').getOrCreate()` | Entry point for Spark SQL, DataFrames, and Structured Streaming. | Creating multiple SparkSessions in one driver JVM. |
| `F.col / F.lit` | Advanced | `F.col('amount') * F.lit(100)` | Column references and literal expressions compiled by Catalyst. | Using Python UDFs instead of built-in `pyspark.sql.functions`. |
| `F.broadcast` | Advanced | `txs.join(F.broadcast(ccy_dim), on='ccy', how='left')` | Hint Catalyst to broadcast small dimension tables avoiding shuffle. | Broadcasting a 10 GB table causing Driver OOM (137). |
| `Window.partitionBy` | Advanced | `Window.partitionBy('acct_id').orderBy(F.desc('ts'))` | Distributed window specification for ranking and running totals. | Using `Window.orderBy(...)` without `partitionBy()` forcing all data onto 1 partition! |
| `df.repartition vs coalesce` | Advanced | `df.repartition(64, 'value_date') / df.coalesce(8)` | Control partition count; `repartition` shuffles, `coalesce` avoids full shuffle. | Calling `repartition(1)` on a 100 GB dataset causing OOM. |
| `Adaptive Query Execution (AQE)` | Advanced | `spark.sql.adaptive.enabled = true` | Runtime shuffle partition coalescing and skew-join splitting. | Disabling AQE or hardcoding 200 shuffle partitions for tiny tables. |
| `pandas_udf (Arrow UDF)` | Advanced | `@F.pandas_udf('decimal(18,2)')` | Vectorized Python UDF transferring Arrow batches instead of row-by-row pickle. | Writing row-at-a-time `@F.udf` incurring massive JVM-Python serialization overhead. |
| `Delta MERGE INTO` | Advanced | `DeltaTable.forName(spark, 'silver.tx').alias('t').merge(...)` | ACID idempotent upsert/SCD2 merge on Delta Lake tables. | Running `MERGE` without partition/clustering predicate causing full table rewrite. |
| `Liquid Clustering (CLUSTER BY)` | Advanced | `CREATE TABLE gold.tx (...) USING DELTA CLUSTER BY (value_date, account_id)` | Incremental data layout clustering replacing rigid Hive partitioning and Z-ORDER. | Combining legacy `PARTITIONED BY` with `CLUSTER BY` (mutually exclusive). |
| `Deletion Vectors` | Advanced | `TBLPROPERTIES ('delta.enableDeletionVectors' = 'true')` | Merge-on-read soft deletes avoiding full Parquet file rewrites on `MERGE`/`DELETE`. | Forgetting `OPTIMIZE` / `REORG` to compact deletion vectors periodically. |
| `Change Data Feed (CDF)` | Advanced | `spark.read.option('readChangeData', 'true').table('silver.tx')` | Stream row-level inserts/updates/deletes downstream from Delta tables. | Reading CDF without specifying starting version or timestamp. |
| `Auto Loader (cloudFiles)` | Advanced | `spark.readStream.format('cloudFiles').option('cloudFiles.format', 'json')` | Incremental exactly-once file ingestion from ADLS Gen2 / S3. | Omitting `cloudFiles.schemaLocation` or `_rescued_data` column. |
| `writeStream + trigger(availableNow=True)` | Advanced | `df.writeStream.trigger(availableNow=True).option('checkpointLocation', chk).toTable('bronze.tx')` | Cost-efficient incremental batch execution using Structured Streaming checkpoints. | Using deprecated `trigger(once=True)` which ignores `maxFilesPerTrigger`. |
| `withWatermark` | Advanced | `df.withWatermark('event_time', '10 minutes')` | Bound late-arriving event state in streaming aggregations and joins. | Running stateful streaming aggregations without a watermark (unbounded state OOM). |
| `df.explain('formatted')` | Advanced | `df.explain(mode='formatted')` | Inspect Catalyst logical and physical plans (broadcasts, exchanges, pushdowns). | Tuning Spark jobs without checking `Exchange` and `BroadcastHashJoin` nodes. |
| `spark.sql` | Advanced | `spark.sql('SELECT * FROM main.banking.ledger WHERE dt = :dt', args={'dt': '2026-12-09'})` | Execute parameterized Spark SQL queries (Spark 3.4+). | Interpolating f-strings into `spark.sql()`. |
| `StructType / StructField` | Advanced | `StructType([StructField('tx_id', StringType(), False)])` | Explicit schema definition avoiding expensive schema inference scans. | Using `inferSchema=True` on production CSV/JSON landing zones. |
| `df.cache() / unpersist()` | Advanced | `df.persist(StorageLevel.MEMORY_AND_DISK); ...; df.unpersist()` | Cache reused DataFrames across multiple actions and release promptly. | Caching a DataFrame that is only used once (adds serialization overhead). |

## `azure_databricks_sdk` (18)

| Symbol | Difficulty | Syntax | Explanation | Common Mistake |
| :--- | :--- | :--- | :--- | :--- |
| `DefaultAzureCredential` | Intermediate | `cred = DefaultAzureCredential()` | Unified Azure credential chain (Managed Identity in prod, CLI in dev). | Hardcoding client secrets instead of Managed Identity / OIDC. |
| `ManagedIdentityCredential` | Intermediate | `cred = ManagedIdentityCredential(client_id=uami_id)` | Explicit User-Assigned Managed Identity auth with zero secrets. | Using `DefaultAzureCredential` in latency-sensitive prod loops without narrowing. |
| `SecretClient (Key Vault)` | Intermediate | `client = SecretClient(vault_url=url, credential=cred)` | Retrieve and rotate secrets from Azure Key Vault. | Fetching secrets on every HTTP request instead of caching with TTL. |
| `BlobServiceClient` | Intermediate | `svc = BlobServiceClient(account_url=url, credential=cred)` | Read/write blobs in Azure Storage over HTTPS/Private Link. | Using shared account keys instead of Entra ID RBAC (`Storage Blob Data Contributor`). |
| `DataLakeServiceClient` | Intermediate | `dl = DataLakeServiceClient(account_url=url, credential=cred)` | Hierarchical namespace (ADLS Gen2) filesystem and POSIX ACL operations. | Confusing `.blob.core.windows.net` with `.dfs.core.windows.net` endpoints. |
| `EventHubProducerClient` | Intermediate | `producer = EventHubProducerClient(fqns, hub, credential=cred)` | Batch-publish events to Azure Event Hubs. | Sending one network call per single event instead of using `EventDataBatch`. |
| `EventHubConsumerClient` | Intermediate | `consumer = EventHubConsumerClient(fqns, hub, group, credential=cred)` | Consume partitioned Event Hubs streams with checkpoint store. | Using `$Default` consumer group for multiple independent downstream apps. |
| `WorkspaceClient (Databricks SDK)` | Intermediate | `w = WorkspaceClient()` | Typed Python SDK for Databricks Jobs, Unity Catalog, SQL, and Clusters. | Hardcoding PAT tokens instead of OAuth M2M Service Principal credentials. |
| `w.jobs.run_now` | Intermediate | `run = w.jobs.run_now(job_id=123, job_parameters={'dt': '2026-12-09'})` | Trigger a Lakeflow Job programmatically and wait for completion. | Triggering jobs without idempotency parameters or timeout bounds. |
| `w.statement_execution` | Intermediate | `w.statement_execution.execute_statement(warehouse_id=wid, statement=sql)` | Execute DBSQL queries over REST without ODBC/JDBC drivers. | Forgetting to check `res.status.state == StatementState.SUCCEEDED`. |
| `w.tables.get (Unity Catalog)` | Intermediate | `tbl = w.tables.get('main.banking.ledger')` | Inspect Unity Catalog table metadata, columns, and owner. | Using legacy `hive_metastore` two-level names instead of 3-level UC namespaces. |
| `w.grants.update` | Intermediate | `w.grants.update(SecurableType.TABLE, full_name, changes=[...])` | Manage Unity Catalog RBAC grants programmatically. | Granting `ALL PRIVILEGES` to broad groups instead of least-privilege `SELECT`. |
| `w.files.upload / download` | Intermediate | `w.files.upload('/Volumes/main/banking/landing/tx.parquet', bio)` | Read/write governed non-tabular files in Unity Catalog Volumes. | Writing files to legacy `/dbfs/mnt/` instead of Unity Catalog Volumes. |
| `w.secrets.put_secret` | Intermediate | `w.secrets.put_secret(scope='kv-banking', key='api_key', string_value=...)` | Manage Databricks secret scopes (prefer Azure Key Vault-backed scopes). | Printing `dbutils.secrets.get()` transformations that bypass redaction. |
| `dbutils.widgets` | Intermediate | `dbutils.widgets.get('business_date')` | Parameterize Databricks notebooks cleanly for Lakeflow Jobs. | Hardcoding environment catalog names inside notebook cells. |
| `databricks-sql-connector` | Intermediate | `with sql.connect(server_hostname=..., http_path=..., credentials_provider=...) as conn:` | DB-API 2.0 Python connector for Databricks SQL Warehouses with Arrow fetch. | Leaving SQL Warehouse connections open without `with` context. |
| `Azure Monitor OpenTelemetry` | Intermediate | `configure_azure_monitor(connection_string=...)` | Export OpenTelemetry traces, metrics, and logs to Application Insights. | Enabling verbose body logging that captures customer PII in telemetry. |
| `DABs databricks.yml` | Intermediate | `databricks bundle validate -t prod && databricks bundle deploy -t prod` | Declarative CI/CD bundle packaging notebooks, jobs, and `run_as` SPs. | Deploying prod jobs with `run_as` set to a human user instead of a Service Principal. |
