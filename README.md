# huffpack

Huffman coding in pure Python with a small command-line tool. No dependencies.

## Use

```
python huffpack.py encode notes.txt notes.hfp
python huffpack.py decode notes.hfp notes.out
```

As a library:

```python
import huffpack
blob = huffpack.encode(b"abracadabra")
assert huffpack.decode(blob) == b"abracadabra"
```

## How it works

- `build_codes` builds a Huffman tree with a heap. Ties break by byte value, so output is deterministic.
- `encode` writes a magic header, the symbol frequency table, the exact bit length, then the packed bits.
- `decode` rebuilds the same tree from the table, so the code table itself is not stored.
- Malformed input (bad header, truncated payload) raises `ValueError`; the CLI exits with code 1.

## Test

```
python -m unittest test_huffpack
```
