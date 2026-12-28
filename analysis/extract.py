"""Recover Appendix B and Table 14 from the published report using Poppler."""
import csv
import re
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
pdf = root / 'docs/report.pdf'
text = subprocess.check_output(['pdftotext','-layout',str(pdf),'-']).decode()
ids = 'NB PR FT HY CR MM SS BS DC EB HP QT QM QS QR'.split()
cases = ['Constant 1 A','Pulsed','Urban','Highway','Transfer 0.3 W','Transfer 1 W',
         'Efficiency 65%','Efficiency 95%','Capacity mismatch','Resistance mismatch',
         'Combined mismatch','SOC bias','FTP-75 derived']

def table(n, width):
    block = text.split(f'TABLE {n}.')[-1].split(f'TABLE {n+1}.')[0]
    rows = {}
    for line in block.splitlines():
        cells = line.split()
        if len(cells) == width+1 and cells[0] in ids and all(
                re.fullmatch(r'\d+(\.\d+)?', x) for x in cells[1:]):
            assert cells[0] not in rows
            rows[cells[0]] = cells[1:]
    assert list(rows) == ids, (n, rows.keys())
    return rows

def write(name, header, rows):
    with (root/'data'/name).open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)

blocks = [table(n,7 if n%2 else 6) for n in range(27,33)]
write('cases.csv','id scenario condition energy_Wh spread_pp pair_changes',
      ([c,j+1,label]+[blocks[k+int(j>=7)][c][j%7] for k in (0,2,4)]
       for c in ids for j,label in enumerate(cases)))
ref = table(14,5)
write('reference.csv','id primary_pct all_pct worst_pct spread_pp mean_changes',
      ([c]+ref[c] for c in ids))
