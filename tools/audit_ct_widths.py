import collections
import itertools
import pathlib
import re
import xml.etree.ElementTree as ET

import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from repo_paths import DOCS_DIR, REPO_ROOT, TABLES_DIR

root = TABLES_DIR
work = DOCS_DIR
widths = {'Byte': 1, '2 Bytes': 2, '4 Bytes': 4, '8 Bytes': 8, 'Float': 4, 'Double': 8}
def entries(filename):
    result = {}
    for e in ET.parse(root / filename).iter('CheatEntry'):
        a = e.findtext('Address', '').strip()
        t = e.findtext('VariableType', '')
        m = re.fullmatch(r'([\w.]+)\+([0-9a-fA-F]+)', a)
        result[int(e.findtext('ID'))] = dict(name=e.findtext('Description', '').strip('"'), type=t,
            address=a, module=m[1].lower() if m else None, offset=int(m[2], 16) if m else None,
            width=widths.get(t), direct=bool(m and t in widths and e.find('Offsets') is None))
    return result

old = entries('reference/看海及所有修改.CT')
new = entries('reference/SAN14CE传承版_实用修改合集_1.0.2.0.CT')
_extra_ct = TABLES_DIR / 'reference' / '三国志14威力加强传承版_种田狂喜_v1.5.CT'
extra = entries(f'reference/{_extra_ct.name}') if _extra_ct.exists() else {}
text = (DOCS_DIR / 'SAN14CE_CT静态对照报告.md').read_text(encoding='utf-8-sig')
mapping = {}
for line in text.splitlines():
    m = re.match(r'\|(\d+) [^|]+\|[^|]+\|([^|]+)\|', line)
    if m:
        mapping[int(m[1])] = [int(n) for n in re.findall(r'(?:^|<br>)(\d+) / ', m[2])]

def neighbors(table, key):
    a = table[key]
    if not a['direct']:
        return []
    return [(i, b) for i,b in table.items() if i != key and b['direct']
            and b['module'] == a['module']]
def span(e):
    return f"+{e['offset']:X}..+{e['offset']+e['width']-1:X}" if e['direct'] else e['address'] or '无直接地址'
def overlap(a,b):
    return max(a['offset'],b['offset']) < min(a['offset']+a['width'],b['offset']+b['width'])
def all_overlaps(table):
    return [(i,j) for i,a in table.items() for j,b in neighbors(table,i) if i<j and overlap(a,b)]

lines = ['# CT 数据类型与相邻地址静态核验', '',
    '仅解析磁盘 XML。主对照为旧表“看海及所有修改”与 SAN14CE 1.0.2.0 表。映射沿用既有静态对照报告，部分映射为候选。范围为包含末字节的模块相对偏移。不同模块不可直接比较绝对位置。未运行脚本或访问游戏内存。', '',
    '## 每项对照', '', '|旧 ID / 名称|旧类型与范围|旧最近后继字段|新 ID / 类型与范围|类型变化|新范围与其他直接条目交集|',
    '|---|---|---|---|---|---|']
for i, a in sorted(old.items()):
    if not a['direct'] and i not in mapping: continue
    n = sorted(((j,b) for j,b in neighbors(old,i) if b['offset'] >= a['offset'] and b['offset'] != a['offset']), key=lambda x:x[1]['offset']) if a['direct'] else []
    near = f"ID {n[0][0]} {n[0][1]['name']} +{n[0][1]['offset']:X}（起点差 {n[0][1]['offset']-a['offset']}）" if n else '无可比后继'
    ids = mapping.get(i, [])
    if not ids:
        lines.append(f"|{i} {a['name']}|{a['type']} {span(a)}|{near}|无映射|未比较|—|")
    for j in ids:
        if j not in new: continue
        b = new[j]
        hits = [f"ID {k} {c['name']} {span(c)}" for k,c in neighbors(new,j) if overlap(b,c)] if b['direct'] else []
        lines.append(f"|{i} {a['name']}|{a['type']} {span(a)}|{near}|{j} {b['type']} {span(b)}|{a['type']} → {b['type']}|{'；'.join(hits) or '无已列条目交集'}|")
lines += ['', '## 全表直接条目交集', '']
for label, table in [('旧表',old),('传承版 1.0.2.0',new)]:
    pairs=all_overlaps(table)
    lines.append(f'{label}：{len(pairs)} 对。')
    for i,j in pairs:
        a,b=table[i],table[j]
        lines.append(f"- ID {i} {a['name']} {a['type']} {span(a)} 与 ID {j} {b['name']} {b['type']} {span(b)}")
lines += ['', '## 类型边界与风险', '',
    'Byte 为 1 字节，4 Bytes 和 Float 为 4 字节。新表 14/15 分别位于 +1A4BD18 和 +1A4BD19，均为 Byte。若把 14 擅自改成 4 Bytes，范围 +1A4BD18..+1A4BD1B 将覆盖 15 的 +1A4BD19。当前表本身没有这样写。B 副本 45/46 的 +1A4C408/+1A4C409 同理。',
    '旧 6/38 为同址别名。旧 Byte 与新 4 Bytes 的变化应逐项看新范围；旧版邻距不能直接推断新版布局。未列入 CT 的游戏字段仍可能相邻，无法仅据 XML 判断真实数据结构或写入安全性。新表 29/60 的 Byte 与后一项起点相差 4，当前范围不交集。',
    '脚本、指针、绝对地址、分组和不同模块无法据此推断运行时覆盖。v1.5 表包含脚本，未执行；无模块加固定偏移形式的普通直接条目时无法纳入此交集统计。脚本内部地址和版本适用性需单独审阅。']
(work / 'CT数据宽度静态核验.md').write_text('\n'.join(lines)+'\n', encoding='utf-8')
print('old/new direct',sum(e['direct'] for e in old.values()),sum(e['direct'] for e in new.values()))
print('overlaps old/new',all_overlaps(old),all_overlaps(new))
print('report',work / 'CT数据宽度静态核验.md')
