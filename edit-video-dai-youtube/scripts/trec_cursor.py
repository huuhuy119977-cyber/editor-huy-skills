"""Read Camtasia .trec cursor/click metadata (TSCM box at end of file).
GUID 2b7b6af2: records <double t_seconds_from_video_start, int32 x, int32 y> (event-driven, t may be negative = countdown)
GUID 2b7b6af5: records <double t, int32 a, int32 b>  (clicks? unverified)
usage: python trec_cursor.py file.trec -> prints summary; import read_cursor(path)"""
import struct, sys, os


def read_tscm(path):
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        f.seek(max(0, size - 8 * 1024 * 1024))
        tail = f.read()
    j = tail.rfind(b"TSCM")
    if j < 0:
        return None
    sz = struct.unpack(">Q", tail[j + 4:j + 12])[0]
    return tail[j + 12:j - 4 + sz]


def chunks(body):
    off = 0
    while off + 16 <= len(body) and body[off + 4:off + 8] == b"DATA":
        sz = struct.unpack(">Q", body[off + 8:off + 16])[0]
        b = body[off + 16:off + sz]
        guid = b[:16].hex()
        ver, rsz = struct.unpack("<II", b[16:24])
        yield guid[:8], rsz, b[24:]
        off += sz


def read_cursor(path):
    body = read_tscm(path)
    ev, clicks = [], []
    if body is None:
        return ev, clicks
    for g, rsz, data in chunks(body):
        n = len(data) // rsz if rsz else 0
        if g == "2b7b6af2" and rsz == 16:
            for i in range(n):
                t, x, y = struct.unpack("<dii", data[i * 16:i * 16 + 16])
                if -10 < t < 1e5:
                    ev.append((t, x, y))
        elif g == "2b7b6af5" and rsz == 16:
            for i in range(n):
                t, a, b_ = struct.unpack("<dii", data[i * 16:i * 16 + 16])
                clicks.append((t, a, b_))
    return ev, clicks


if __name__ == "__main__":
    ev, cl = read_cursor(sys.argv[1])
    print(len(ev), "cursor events", len(cl), "click-ish records")
    if ev:
        ts = [e[0] for e in ev]
        print("t range", min(ts), max(ts), "monotonic:", all(ts[i] <= ts[i + 1] + 1e-9 for i in range(len(ts) - 1)))
        print("first", ev[:2], "last", ev[-2:])
    print("clicks", cl[:6])
