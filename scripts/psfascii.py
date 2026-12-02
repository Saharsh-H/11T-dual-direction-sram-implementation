#!/usr/bin/env python3
"""Reader and helpers for Spectre psfascii transient files (psf/tran.tran.tran, 'save allpub').
Run with the conda python3 from plain bash (not inside the csh Cadence env)."""
import re

def read_tran(path, names=None):
    """-> dict name -> list of floats; key 'time' is the time axis. names=None keeps all signals."""
    data, inval = {}, False
    want = None if names is None else set(names) | {"time"}
    with open(path, errors="replace") as fh:
        for line in fh:
            if not inval:
                inval = line.startswith("VALUE")
                continue
            if line.startswith("END"):
                break
            f = line.split()
            if len(f) < 2 or not f[0].startswith('"'):
                continue
            k = f[0].strip('"')
            if want is not None and k not in want:
                continue
            try:
                data.setdefault(k, []).append(float(f[1]))
            except ValueError:
                pass
    return data

def at(t, y, tx):
    """linear interpolation of y(t) at tx"""
    import bisect
    i = bisect.bisect_left(t, tx)
    if i <= 0: return y[0]
    if i >= len(t): return y[-1]
    return y[i-1] + (y[i] - y[i-1]) * (tx - t[i-1]) / (t[i] - t[i-1])

def crossings(t, y, level, rising=True, t0=None, t1=None):
    out = []
    for i in range(1, len(t)):
        a, b = y[i-1] - level, y[i] - level
        if (rising and a < 0 <= b) or (not rising and a > 0 >= b):
            tc = t[i-1] + (t[i] - t[i-1]) * (-a) / (b - a)
            if (t0 is None or tc >= t0) and (t1 is None or tc <= t1):
                out.append(tc)
    return out
