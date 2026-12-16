#!/usr/bin/python3
"""Count esc_errorcount increments while armed on the driver-fed esc_status instance (multi_id 0).

Usage: esc_errcount_scan.py [--selftest] LOG_OR_STATUS_FILE...
  .ulg arguments are scanned directly; any other file is read as text and every token ending in .ulg is scanned
  (p12_refly status.txt files). Instance 1 is the truth instance (SIM_GZ_ESC_FB 2) and is ignored.
One line per log: path armed_s samples incr_total incr_per_motor [first_incr_t_s]
"""
import sys


def count_increments(esc_t, esc_err, arm_intervals):
    """esc_t: [s]; esc_err: list of per-sample lists (per motor); arm_intervals: [(t0, t1)].
    Returns (per-motor increments while armed, first increment time or None, armed samples)."""
    n = len(esc_err[0]) if esc_err else 0
    inc = [0] * n
    first = None
    armed_samples = 0
    j = 0
    for i in range(1, len(esc_t)):
        t = esc_t[i]
        while j < len(arm_intervals) and t > arm_intervals[j][1]:
            j += 1
        if j >= len(arm_intervals) or t < arm_intervals[j][0]:
            continue
        armed_samples += 1
        for m in range(n):
            d = (esc_err[i][m] - esc_err[i - 1][m]) & 0xFFFFFFFF
            if 0 < d < 0x80000000:
                inc[m] += d
                if first is None:
                    first = t
    return inc, first, armed_samples


def arm_intervals_from(vs_t, vs_arm, t_end):
    out, start = [], None
    for t, a in zip(vs_t, vs_arm):
        if a == 2 and start is None:
            start = t
        elif a != 2 and start is not None:
            out.append((start, t))
            start = None
    if start is not None:
        out.append((start, t_end))
    return out


def scan_ulog(path):
    from pyulog import ULog
    ul = ULog(path, ['esc_status', 'vehicle_status'])
    esc = [d for d in ul.data_list if d.name == 'esc_status' and d.multi_id == 0]
    vs = [d for d in ul.data_list if d.name == 'vehicle_status']
    if not esc:
        return None
    e = esc[0]
    cnt = int(max(e.data['esc_count'])) if 'esc_count' in e.data else 4
    cnt = max(1, min(cnt, 8))
    t = [x * 1e-6 for x in e.data['timestamp']]
    err = [[int(e.data['esc[%d].esc_errorcount' % m][i]) for m in range(cnt)] for i in range(len(t))]
    vt = [x * 1e-6 for x in vs[0].data['timestamp']] if vs else []
    va = [int(x) for x in vs[0].data['arming_state']] if vs else []
    iv = arm_intervals_from(vt, va, t[-1] if t else 0)
    inc, first, ns = count_increments(t, err, iv)
    return sum(b - a for a, b in iv), ns, inc, first


def selftest():
    iv = arm_intervals_from([0, 1, 5], [1, 2, 1], 9)
    assert iv == [(1, 5)], iv
    t = [0, 1, 2, 3, 4, 6]
    err = [[0, 0], [3, 0], [3, 0], [5, 1], [5, 1], [9, 1]]  # 0->1 before arm? t=1 is armed start (inclusive)
    inc, first, ns = count_increments(t, err, iv)
    assert inc == [2 + 0, 1] or inc == [5, 1], inc  # t=1 counts (+3), t=3 (+2,+1); t=6 disarmed
    assert inc == [5, 1] and first == 1 and ns == 4, (inc, first, ns)
    inc, first, ns = count_increments([0, 1], [[0], [4]], [])
    assert inc == [0] and first is None
    inc, _, _ = count_increments([1, 2], [[0xFFFFFFFF], [1]], [(0, 3)])  # wrap = +2
    assert inc == [2], inc
    print('selftest OK')


def main(argv):
    if '--selftest' in argv:
        selftest()
        argv = [a for a in argv if a != '--selftest']
    paths = []
    for a in argv:
        if a.endswith('.ulg'):
            paths.append(a)
        else:
            for line in open(a):
                paths += [w for w in line.split() if w.endswith('.ulg')]
    for p in paths:
        try:
            r = scan_ulog(p)
        except Exception as ex:  # keep scanning
            print('%s ERROR %s' % (p, ex))
            continue
        if r is None:
            print('%s NO_ESC_STATUS_INSTANCE0' % p)
            continue
        armed_s, ns, inc, first = r
        print('%s armed_s=%.1f samples=%d incr_total=%d per_motor=%s first_t=%s' % (
            p, armed_s, ns, sum(inc), inc, '%.1f' % first if first is not None else '-'))


if __name__ == '__main__':
    main(sys.argv[1:])
