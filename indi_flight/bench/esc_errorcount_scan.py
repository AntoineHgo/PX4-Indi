#!/usr/bin/python3
"""Total esc_errorcount increase per flight of the P16 chain (esc_status multi_id 0; instance 1 is truth).

Usage: nice -n 19 esc_errorcount_scan.py [--selftest]
Reads the flight ulg of each cell from results/p16_refly/{g2g4,g5,r6,step}_status.txt and writes ESC_ERRORCOUNT.csv.
The whole log is counted (not only armed). Other logs in a cell folder are compared byte-wise and scanned only if they differ.
Stdout also lists every SIM_GZ_ERPM_{LOSS,DRP,FRZ} value != 0 found in a log (initial or changed).
"""
import csv
import filecmp
import glob
import os
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RES = os.path.join(ROOT, 'indi_flight/results/p16_refly')


def count_increase(series):
    """series: per motor, the sampled uint32 counter. Sum of the positive modular steps (a reset is not counted)."""
    total = 0
    for s in series:
        for a, b in zip(s, s[1:]):
            d = (int(b) - int(a)) & 0xFFFFFFFF
            if d < 0x80000000:
                total += d
    return total


def selftest():
    assert count_increase([[0, 0, 0]]) == 0
    assert count_increase([[5, 6, 6, 9], [0, 1]]) == 5
    assert count_increase([[0xFFFFFFFF, 1]]) == 2  # wrap
    assert count_increase([[10, 0, 1]]) == 1       # reset
    print('selftest ok')


def flights():
    for group in ('g2g4', 'g5', 'r6', 'step'):
        with open(os.path.join(RES, group + '_status.txt')) as f:
            for line in f:
                t = line.split()
                if group == 'r6':
                    if len(t) < 5 or not t[2].startswith('rc='):
                        continue
                    name, ulg = t[1], os.path.join(ROOT, t[4][4:])
                    cell = os.path.join(ROOT, 'build/p16_refly/r6/work', name)
                else:
                    if len(t) < 3 or not t[1].isdigit():
                        continue
                    name, ulg = t[0], t[2]
                    cell = os.path.dirname(ulg)
                yield group + '/' + name, ulg, cell


def scan(path):
    from pyulog import ULog
    tmp = None
    if path.endswith('.zst'):
        tmp = tempfile.NamedTemporaryFile(suffix='.ulg', dir='/tmp')
        subprocess.run(['zstd', '-dcq', path], stdout=tmp, check=True)
        path = tmp.name
    ul = ULog(path, message_name_filter_list=['esc_status'])
    params = [(k, v) for k, v in ul.initial_parameters.items()] + [(k, v) for _, k, v in ul.changed_parameters]
    erpm = sorted({f'{k}={v:g}' for k, v in params if k.startswith('SIM_GZ_ERPM_')
                   and k.rsplit('_', 1)[1] in ('LOSS', 'DRP', 'FRZ') and v != 0})
    e = [d for d in ul.data_list if d.name == 'esc_status' and d.multi_id == 0]
    if not e:
        return None, erpm
    d = e[0].data
    motors = int(max(d['esc_count']))
    inc = count_increase([d[f'esc[{i}].esc_errorcount'].tolist() for i in range(motors)])
    types = '/'.join(str(v) for v in sorted({int(v) for v in d['esc_connectiontype']}))
    return (types, inc, len(d['timestamp'])), erpm


def main():
    selftest()
    if '--selftest' in sys.argv:
        return
    rows = list(flights())
    print(len(rows), 'flights', flush=True)
    with open(os.path.join(RES, 'ESC_ERRORCOUNT.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['flight', 'esc_connectiontype', 'errorcount_increase', 'samples'])
        for name, ulg, cell in rows:
            others = [p for p in glob.glob(cell + '/**/*.ulg*', recursive=True)
                      if os.path.realpath(p) != os.path.realpath(ulg) and not filecmp.cmp(p, ulg, shallow=False)]
            for label, path in [(name, ulg)] + [(name + ':' + os.path.relpath(p, cell), p) for p in others]:
                try:
                    r, erpm = scan(path)
                except Exception as ex:  # report, keep scanning
                    r, erpm = None, []
                    print('ERROR', label, repr(ex), flush=True)
                w.writerow([label] + (list(r) if r else ['', '', 0]))
                f.flush()
                if erpm:
                    print('PARAM', label, *erpm, flush=True)
                if not r or r[1]:
                    print('NOTE', label, r, flush=True)
    print('done')


if __name__ == '__main__':
    main()
