# Repair scenarios

The original demos are checkout discount, token expiry and leap day. The table lists the 40 additional cases returned by `GET /scenarios`. Run one with `POST /cases/csv`, replacing csv with the desired ID. Each entry has three controls in [the catalog](../app/catalog.py).

| Group | Scenario | ID | Regression input | Expected |
|---|---|---|---|---|
| Numbers | Even median | `median` | `[9, 3, 5, 1]` | `4.0` |
| Numbers | Empty average | `mean` | `[]` | `None` |
| Numbers | Negative rounding | `floor` | `-0.3` | `-1` |
| Numbers | Zero denominator | `ratio` | `(5, 0)` | `None` |
| Numbers | Progress limits | `clamp` | `-3` | `0` |
| Text | Repeated spaces | `spaces` | `' a  b '` | `['a', 'b']` |
| Text | Unicode search | `casefold` | `'Straße'` | `'strasse'` |
| Text | Exact prefix | `prefix` | `'pre_price'` | `'price'` |
| Text | Windows newlines | `lines` | `'a\r\nb'` | `['a', 'b']` |
| Text | Combining accents | `normalize` | `'é'` | `'é'` |
| Collections | Stable duplicates | `dedupe` | `[3, 1, 3]` | `[3, 1]` |
| Collections | Empty queue | `first` | `[]` | `None` |
| Collections | Zero tail length | `tail` | `([1, 2], 0)` | `[]` |
| Collections | Nested lists | `flatten` | `([1], [2], [3], [])` | `[1, 2, 3]` |
| Collections | Numeric ordering | `sort` | `['10', '2']` | `['2', '10']` |
| Time and dates | Leap centuries | `century` | `1900` | `False` |
| Time and dates | Month length | `month` | `(2024, 2)` | `29` |
| Time and dates | Midnight rollover | `midnight` | `23` | `0` |
| Time and dates | Multi-day duration | `duration` | `25` | `90000` |
| Time and dates | Saturday cutoff | `weekend` | `5` | `True` |
| Web and API | Partial final page | `pages` | `21` | `3` |
| Web and API | HTTP status range | `success` | `204` | `True` |
| Web and API | Retry policy | `retry` | `429` | `True` |
| Web and API | Query encoding | `query` | `'a+b'` | `'a%2Bb'` |
| Web and API | Host with port | `host` | `'https://a.test:8080'` | `'a.test'` |
| Commerce | Half-cent rounding | `currency` | `'1.005'` | `101` |
| Commerce | Refund cap | `refund` | `(10, 6)` | `6` |
| Commerce | Last item | `stock` | `(1, 1)` | `True` |
| Commerce | Free shipping | `shipping` | `500` | `0` |
| Commerce | Bundle remainder | `bundle` | `5` | `4` |
| Data formats | Quoted CSV | `csv` | `'"a,b",c'` | `['a,b', 'c']` |
| Data formats | Configuration equals | `config` | `'token=a=b'` | `['token', 'a=b']` |
| Data formats | Explicit zero | `missing` | `{'limit': 0}` | `0` |
| Data formats | JSON booleans | `json` | `False` | `'false'` |
| Data formats | Multiple extensions | `suffix` | `'log.1.txt'` | `'log.1'` |
| Validation | Whitespace-only name | `blank` | `'  '` | `False` |
| Validation | Boolean as integer | `integer` | `True` | `False` |
| Validation | Infinite input | `finite` | `'inf'` | `False` |
| Validation | ASCII digits | `digits` | `'²'` | `False` |
| Validation | Port bounds | `port` | `65536` | `False` |

## Extend a trusted checkout

For an integer comparison, use **Custom rule** in the browser. For a new built-in example, review and add a fixture to `app/catalog.py` in your own clone. Expressions here are executable Python. Only use code you trust. Never paste a report or an unreviewed model response into the catalog.

```python
group = "Measurements"
add("celsius", "Temperature conversion", "Keep fractional Celsius values.",
    "float((x - 32) * 5 // 9)", "(x - 32) * 5 / 9",
    (32, 0.0), (212, 100.0), (-40, -40.0), (36.5, 2.5))
```

Use a unique lowercase Python identifier and a single argument x. The first three expected values must match both versions, including types. The last must fail before repair and pass afterward. For a crashing case, also register its expected exception in app/library.py. Run `python -m pytest tests/test_library.py -q` and restart the server. Discovery, filtering, history and the full benchmark pick up catalog entries automatically.
