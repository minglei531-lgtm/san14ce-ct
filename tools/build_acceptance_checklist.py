import pathlib, re, collections, xml.etree.ElementTree as ET

work=pathlib.Path('SAN14_camera_work')
root=pathlib.Path.home()/'Desktop'/'yx'
def table(name):
    return {int(e.findtext('ID')):e for e in ET.parse(root/name).iter('CheatEntry')}
old=table('看海及所有修改.CT')
new=table('SAN14CE传承版_实用修改合集_1.0.2.0.CT')
mapping={}
for line in pathlib.Path('SAN14CE_CT静态对照报告.md').read_text(encoding='utf-8-sig').splitlines():
    m=re.match(r'\|(\d+) [^|]+\|[^|]+\|([^|]+)\|',line)
    if m: mapping[int(m[1])]=[int(n) for n in re.findall(r'(?:^|<br>)(\d+) / ',m[2])]

status={}
def assign(ids,category,detail):
    for i in ids:status[i]=(category,detail)
assign([0,7,8,9],'用户实测（府加成组）','府加成沿用用户及论坛既有验证；各新字段的等价性仍依原报告限制。')
assign([3],'旧表原标错误','旧表明确标注不对的绝对地址；新5仅为名称相关候选。')
assign([6,38],'用户实测（邻接组）','用户确认专家自/他邻接有效。旧6/38同址，新1/2为分项，22/53开关未单独确认。')
assign([4,11,12,15,16,17,35,36],'界面变化对应','开局规则阶段验收记录支持设置值映射，未验证实际游戏行为。')
assign([10],'只读相关（编码未定）','历史事件 UI 与候选读数存在矛盾，不能确定枚举编码。')
assign([29],'界面变化对应','交易 UI 100→114 后确认 A=+1A4C02C，开场 B=+1A4C71C 同步。原静态34/65不代表该百分比，实际交易耗时未验证。')
assign([31],'界面变化对应','运输 UI 100→133 后确认 A=+1A4C05C，开场 B=+1A4C74C 同步。原静态36/67不代表该百分比，实际速度未验证。')
assign([32],'界面变化对应','自/他俘虏独立选值后 +1A4C074/+1A4C764 与 +1A4C08C/+1A4C77C 对应，实际概率未验证；原静态37/68不是这两个百分比。')
assign([40,42,43],'只读相关','滤镜候选读数分别为6.0、4.5、5.5，未取得有效视觉写入对照。')
assign([2],'未找到','未找到可靠的视角远近对应；滚轮相关整数变化不能证明控制作用。')
assign([5,41],'未找到','旧指令字节尚无可靠传承版对应。')
counts=collections.Counter()
lines=['# 旧表逐项验收状态','','依据既有静态对照、开局规则阶段验收、专家俘虏差分、交易运输差分、地图滤镜与缩放报告。此清单只汇总既有证据，不操作游戏。新 ID 是旧静态映射，若有更强候选见备注。类别按每个旧 ID 的主要证据计数。','',
       '|旧 ID / 名称|原静态新 ID|主要状态|证据与限制|','|---|---|---|---|']
for i,e in sorted(old.items()):
    cat,detail=status.get(i,('静态候选','仅名称、布局或保存值相关，未验证实际效果。'))
    counts[cat]+=1
    name=e.findtext('Description','').strip('"')
    ids='/'.join(str(j) for j in mapping.get(i,[])) or '无'
    lines.append(f'|{i} {name}|{ids}|{cat}|{detail}|')
lines+=['','## 计数','']+[f'- {k}：{v}' for k,v in counts.items()]+[f'- 合计：{sum(counts.values())} 个旧条目。','',
 '用户实测类别包含府加成组和专家邻接组，具体子项证据以原报告为准。界面变化对应只表示设置字段关联。此次未执行 CT 脚本、访问游戏内存或修改 CT、游戏文件和存档。']
(work/'旧表逐项验收状态.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(len(old),dict(counts),sum(counts.values()))
