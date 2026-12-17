"""Reviewed Python fixtures. The first three rows are controls, the last is the regression."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    group: str
    title: str
    description: str
    broken: str
    fixed: str
    rows: tuple


CATALOG: dict[str, Scenario] = {}


def add(key, title, description, broken, fixed, *rows):
    if key in CATALOG or len(rows) != 4:
        raise ValueError(key)
    CATALOG[key] = Scenario(group, title, description, broken, fixed, rows)


group = "Numbers"
add("median", "Even median", "Average the two middle values of an even sample.",
    "sorted(x)[len(x)//2]", "statistics.median(x)",
    ([1], 1), ([3, 1, 2], 2), ([2, 2, 2], 2), ([9, 3, 5, 1], 4.0))
add("mean", "Empty average", "An empty sample has no mean. Return None.",
    "sum(x) / len(x)", "sum(x) / len(x) if x else None",
    ([1], 1.0), ([1, 2], 1.5), ([-1, 1], 0.0), ([], None))
add("floor", "Negative rounding", "Round toward negative infinity.",
    "int(x)", "math.floor(x)", (2.5, 2), (-1, -1), (0, 0), (-0.3, -1))
add("ratio", "Zero denominator", "A missing denominator makes a ratio undefined.",
    "x[0] / x[1]", "x[0] / x[1] if x[1] else None",
    ((1, 2), 0.5), ((0, 3), 0.0), ((3, -1), -3.0), ((5, 0), None))
add("clamp", "Progress limits", "Keep progress between 0 and 100 inclusive.",
    "min(x, 100)", "max(0, min(x, 100))", (0, 0), (50, 50), (103, 100), (-3, 0))

group = "Text"
add("spaces", "Repeated spaces", "Split words on runs of whitespace.",
    "x.split(' ')", "x.split()", ("one", ["one"]), ("a b", ["a", "b"]),
    ("x y z", ["x", "y", "z"]), (" a  b ", ["a", "b"]))
add("casefold", "Unicode search", "Use Unicode case folding for lookup keys.",
    "x.lower()", "x.casefold()", ("Hello", "hello"), ("", ""), ("ABC", "abc"), ("Straße", "strasse"))
add("prefix", "Exact prefix", "Remove the literal prefix pre_ once.",
    "x.lstrip('pre_')", "x.removeprefix('pre_')",
    ("pre_a", "a"), ("z", "z"), ("", ""), ("pre_price", "price"))
add("lines", "Windows newlines", "Read lines without retaining carriage returns.",
    "x.split('\\n')", "x.splitlines()", ("a", ["a"]), ("a\nb", ["a", "b"]),
    ("x\ny\nz", ["x", "y", "z"]), ("a\r\nb", ["a", "b"]))
add("normalize", "Combining accents", "Normalize equivalent text to Unicode NFC.",
    "x", "unicodedata.normalize('NFC', x)", ("a", "a"), ("", ""), ("é", "é"), ("e\u0301", "é"))

group = "Collections"
add("dedupe", "Stable duplicates", "Remove duplicates while keeping first-seen order.",
    "sorted(set(x))", "list(dict.fromkeys(x))",
    ([], []), ([1], [1]), ([1, 1, 2], [1, 2]), ([3, 1, 3], [3, 1]))
add("first", "Empty queue", "Return None if the queue has no first item.",
    "x[0]", "x[0] if x else None", ([0], 0), ([False], False), (["a", "b"], "a"), ([], None))
add("tail", "Zero tail length", "Return the last n items. A zero count returns no items.",
    "x[0][-x[1]:]", "x[0][-x[1]:] if x[1] else []",
    (([1, 2], 1), [2]), (([], 2), []), (([1], 3), [1]), (([1, 2], 0), []))
add("flatten", "Nested lists", "Flatten exactly one level, including a final empty list.",
    "x[0] + x[1]", "[v for row in x for v in row]",
    (([], []), []), (([1], [2]), [1, 2]), (([0], []), [0]), (([1], [2], [3], []), [1, 2, 3]))
add("sort", "Numeric ordering", "Order numeric strings by value.",
    "sorted(x)", "sorted(x, key=int)", ([], []), (["2"], ["2"]),
    (["3", "1"], ["1", "3"]), (["10", "2"], ["2", "10"]))

group = "Time and dates"
add("century", "Leap centuries", "Apply the Gregorian century exception.",
    "x % 4 == 0", "calendar.isleap(x)", (2000, True), (2024, True), (2023, False), (1900, False))
add("month", "Month length", "Use year and month to find the final day.",
    "30 if x[1] in (4, 6, 9, 11) else 31", "calendar.monthrange(*x)[1]",
    ((2023, 1), 31), ((2024, 4), 30), ((2025, 12), 31), ((2024, 2), 29))
add("midnight", "Midnight rollover", "Advance one hour on a 24-hour clock.",
    "x + 1", "(x + 1) % 24", (0, 1), (11, 12), (22, 23), (23, 0))
add("duration", "Multi-day duration", "Preserve whole days when converting to seconds.",
    "timedelta(hours=x).seconds", "int(timedelta(hours=x).total_seconds())",
    (0, 0), (1, 3600), (23, 82800), (25, 90000))
add("weekend", "Saturday cutoff", "Saturday and Sunday are weekends. Monday is day zero.",
    "x > 5", "x >= 5", (0, False), (4, False), (6, True), (5, True))

group = "Web and API"
add("pages", "Partial final page", "Count a partial page of ten results.",
    "x // 10", "(x + 9) // 10", (0, 0), (10, 1), (20, 2), (21, 3))
add("success", "HTTP status range", "Accept all 2xx statuses.",
    "x == 200", "200 <= x < 300", (200, True), (300, False), (404, False), (204, True))
add("retry", "Retry policy", "Retry server errors and rate-limited requests.",
    "500 <= x < 600", "x == 429 or 500 <= x < 600",
    (500, True), (401, False), (200, False), (429, True))
add("query", "Query encoding", "Encode a literal plus separately from spaces.",
    "x.replace(' ', '+')", "quote_plus(x)", ("x", "x"), ("a b", "a+b"), ("", ""), ("a+b", "a%2Bb"))
add("host", "Host with port", "Extract the hostname without the port.",
    "urlsplit(x).netloc", "urlsplit(x).hostname",
    ("https://a.test", "a.test"), ("http://b.test/a", "b.test"), ("//c.test", "c.test"),
    ("https://a.test:8080", "a.test"))

group = "Commerce"
add("currency", "Half-cent rounding", "Round positive currency ties up to a cent.",
    "round(float(x) * 100)", "int((Decimal(x) * 100).quantize(Decimal('1'), rounding=ROUND_HALF_UP))",
    ("1.00", 100), ("0", 0), ("1.239", 124), ("1.005", 101))
add("refund", "Refund cap", "Cap the requested refund at the paid amount.",
    "x[0]", "min(x)", ((0, 10), 0), ((3, 4), 3), ((5, 5), 5), ((10, 6), 6))
add("stock", "Last item", "Allow the order to consume the full available stock.",
    "x[0] < x[1]", "x[0] <= x[1]", ((1, 2), True), ((3, 2), False), ((1, 0), False), ((1, 1), True))
add("shipping", "Free shipping", "Waive shipping at ₹500 and above.",
    "0 if x > 500 else 50", "0 if x >= 500 else 50", (1, 50), (499, 50), (501, 0), (500, 0))
add("bundle", "Bundle remainder", "Charge for all items except every third one.",
    "2 * (x // 3)", "x - x // 3", (0, 0), (3, 2), (6, 4), (5, 4))

group = "Data formats"
add("csv", "Quoted CSV", "Keep a quoted comma inside its field.",
    "x.split(',')", "next(csv.reader([x]))", ("a", ["a"]), ("a,b", ["a", "b"]),
    ("a,", ["a", ""]), ('"a,b",c', ["a,b", "c"]))
add("config", "Configuration equals", "Split a setting at just the first equals sign.",
    "x.split('=')", "x.split('=', 1)", ("a=b", ["a", "b"]), ("k=", ["k", ""]),
    ("k", ["k"]), ("token=a=b", ["token", "a=b"]))
add("missing", "Explicit zero", "Use the default only when the limit key is missing.",
    "x.get('limit') or 10", "x.get('limit', 10)",
    ({}, 10), ({"limit": 4}, 4), ({"limit": 10}, 10), ({"limit": 0}, 0))
add("json", "JSON booleans", "Serialize booleans using JSON spelling.",
    "str(x)", "json.dumps(x)", (1, "1"), (0, "0"), (-2, "-2"), (False, "false"))
add("suffix", "Multiple extensions", "Remove only the last file extension.",
    "x.split('.')[0]", "x.rsplit('.', 1)[0]",
    ("a.txt", "a"), ("file", "file"), ("a.", "a"), ("log.1.txt", "log.1"))

group = "Validation"
add("blank", "Whitespace-only name", "Require at least one non-space character.",
    "bool(x)", "bool(x.strip())", ("", False), ("a", True), (" a ", True), ("  ", False))
add("integer", "Boolean as integer", "Reject booleans in an integer field.",
    "isinstance(x, int)", "type(x) is int", (0, True), (-1, True), ("1", False), (True, False))
add("finite", "Infinite input", "Reject infinite numbers as sensor readings.",
    "float(x) == float(x)", "math.isfinite(float(x))",
    ("0", True), ("-2", True), ("nan", False), ("inf", False))
add("digits", "ASCII digits", "Restrict an identifier to nonempty ASCII digits.",
    "x.isdigit()", "x.isascii() and x.isdigit()",
    ("012", True), ("", False), ("12a", False), ("²", False))
add("port", "Port bounds", "Accept only ports from 1 through 65535.",
    "x > 0", "1 <= x <= 65535", (0, False), (1, True), (65535, True), (65536, False))
