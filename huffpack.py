"""huffpack: Huffman coding in pure Python, with a small CLI.

Encode bytes into a compact bitstream and decode them back. The code table
is deterministic: ties are broken by byte value, so the same input always
produces the same output.
"""
import heapq
import struct
import sys

MAGIC = b"HFP1"


def build_codes(data):
    """Return {byte: bitstring} for the bytes in data."""
    freq = {}
    for b in data:
        freq[b] = freq.get(b, 0) + 1
    if not freq:
        return {}
    if len(freq) == 1:
        return {next(iter(freq)): "0"}
    heap = [(n, b, b, None, None) for b, n in sorted(freq.items())]
    heapq.heapify(heap)
    order = 256
    while len(heap) > 1:
        a = heapq.heappop(heap)
        c = heapq.heappop(heap)
        heapq.heappush(heap, (a[0] + c[0], order, None, a, c))
        order += 1
    codes = {}
    stack = [(heap[0], "")]
    while stack:
        node, prefix = stack.pop()
        if node[2] is not None:
            codes[node[2]] = prefix
        else:
            stack.append((node[3], prefix + "0"))
            stack.append((node[4], prefix + "1"))
    return codes


def encode(data):
    """Compress bytes. Output: magic, symbol count, table, bit length, payload."""
    codes = build_codes(data)
    freq = {}
    for b in data:
        freq[b] = freq.get(b, 0) + 1
    out = bytearray(MAGIC)
    out += struct.pack(">H", len(freq))
    for b, n in sorted(freq.items()):
        out += struct.pack(">BI", b, n)
    bits = "".join(codes[b] for b in data)
    out += struct.pack(">Q", len(bits))
    padded = bits + "0" * (-len(bits) % 8)
    for i in range(0, len(padded), 8):
        out.append(int(padded[i:i + 8], 2))
    return bytes(out)


def decode(blob):
    """Invert encode(). Raises ValueError on malformed input."""
    if blob[:4] != MAGIC:
        raise ValueError("not a huffpack stream")
    pos = 4
    (k,) = struct.unpack_from(">H", blob, pos)
    pos += 2
    freq = {}
    for _ in range(k):
        b, n = struct.unpack_from(">BI", blob, pos)
        pos += 5
        freq[b] = n
    (nbits,) = struct.unpack_from(">Q", blob, pos)
    pos += 8
    payload = blob[pos:]
    if nbits > len(payload) * 8:
        raise ValueError("truncated payload")
    # rebuild codes from the table by re-running the same deterministic build
    rebuilt = []
    for b, n in sorted(freq.items()):
        rebuilt.extend([b] * n)
    codes = build_codes(rebuilt)
    rev = {v: k for k, v in codes.items()}
    bits = "".join(format(x, "08b") for x in payload)[:nbits]
    out = bytearray()
    cur = ""
    for ch in bits:
        cur += ch
        if cur in rev:
            out.append(rev[cur])
            cur = ""
    if cur:
        raise ValueError("trailing bits do not form a code")
    return bytes(out)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 3 or argv[0] not in ("encode", "decode"):
        print("usage: huffpack.py encode|decode IN OUT", file=sys.stderr)
        return 2
    with open(argv[1], "rb") as f:
        data = f.read()
    try:
        result = encode(data) if argv[0] == "encode" else decode(data)
    except ValueError as e:
        print("error:", e, file=sys.stderr)
        return 1
    with open(argv[2], "wb") as f:
        f.write(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
