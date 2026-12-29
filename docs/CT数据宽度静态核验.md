# CT 数据类型与相邻地址静态核验

仅解析磁盘 XML。主对照为旧表“看海及所有修改”与 SAN14CE 1.0.2.0 表。映射沿用既有静态对照报告，部分映射为候选。范围为包含末字节的模块相对偏移。不同模块不可直接比较绝对位置。未运行脚本或访问游戏内存。

## 每项对照

|旧 ID / 名称|旧类型与范围|旧最近后继字段|新 ID / 类型与范围|类型变化|新范围与其他直接条目交集|
|---|---|---|---|---|---|
|0 最大府加成时加成比例|Byte +18EBE84..+18EBE84|ID 8 顶级难度每府额外加成 +18EBE8C（起点差 8）|6 4 Bytes +1A4CD14..+1A4CD17|Byte → 4 Bytes|无已列条目交集|
|2 视角远近，全景用5，显示部队用4，勾选锁定|4 Bytes +19E68E0..+19E68E3|无可比后继|无映射|未比较|—|
|3 顶级难度（不对的地址)|Byte 7FF765F5BE8C|无可比后继|5 4 Bytes +1A4CD20..+1A4CD23|Byte → 4 Bytes|无已列条目交集|
|4 游戏难度|Byte +18EA648..+18EA648|ID 12 寿命 +18EA64C（起点差 4）|10 Byte +1A4BCC8..+1A4BCC8|Byte → Byte|无已列条目交集|
|4 游戏难度|Byte +18EA648..+18EA648|ID 12 寿命 +18EA64C（起点差 4）|41 Byte +1A4C3B8..+1A4C3B8|Byte → Byte|无已列条目交集|
|5 视角上限cmp，看海用5|Byte SAN14PK_SC.exe+D146+3|无可比后继|无映射|未比较|—|
|6 区域附加成大小|Byte +18EA6E4..+18EA6E4|ID 20 恢复耐久 +18EA6E8（起点差 4）|1 4 Bytes +1A4BEF4..+1A4BEF7|Byte → 4 Bytes|无已列条目交集|
|6 区域附加成大小|Byte +18EA6E4..+18EA6E4|ID 20 恢复耐久 +18EA6E8（起点差 4）|2 4 Bytes +1A4BF0C..+1A4BF0F|Byte → 4 Bytes|无已列条目交集|
|6 区域附加成大小|Byte +18EA6E4..+18EA6E4|ID 20 恢复耐久 +18EA6E8（起点差 4）|22 Byte +1A4BD64..+1A4BD64|Byte → Byte|无已列条目交集|
|6 区域附加成大小|Byte +18EA6E4..+18EA6E4|ID 20 恢复耐久 +18EA6E8（起点差 4）|53 Byte +1A4C454..+1A4C454|Byte → Byte|无已列条目交集|
|7 超级难度每府额外加成|Byte +18EBE7C..+18EBE7C|ID 0 最大府加成时加成比例 +18EBE84（起点差 8）|7 4 Bytes +1A4CCFC..+1A4CCFF|Byte → 4 Bytes|无已列条目交集|
|8 顶级难度每府额外加成|Byte +18EBE8C..+18EBE8C|ID 2 视角远近，全景用5，显示部队用4，勾选锁定 +19E68E0（起点差 1026644）|5 4 Bytes +1A4CD20..+1A4CD23|Byte → 4 Bytes|无已列条目交集|
|9 自己每府加成大小|Byte +18EBD84..+18EBD84|ID 7 超级难度每府额外加成 +18EBE7C（起点差 248）|4 4 Bytes +1A4CCF8..+1A4CCFB|Byte → 4 Bytes|无已列条目交集|
|10 自动发生历史事件|4 Bytes +18EA65C..+18EA65F|ID 35 女性武将 +18EA698（起点差 60）|13 4 Bytes +1A4BCDC..+1A4BCDF|4 Bytes → 4 Bytes|无已列条目交集|
|10 自动发生历史事件|4 Bytes +18EA65C..+18EA65F|ID 35 女性武将 +18EA698（起点差 60）|44 4 Bytes +1A4C3CC..+1A4C3CF|4 Bytes → 4 Bytes|无已列条目交集|
|11 恢复伤兵|4 Bytes +18EA6A0..+18EA6A3|ID 15 灾害 +18EA6A4（起点差 4）|16 4 Bytes +1A4BD20..+1A4BD23|4 Bytes → 4 Bytes|无已列条目交集|
|11 恢复伤兵|4 Bytes +18EA6A0..+18EA6A3|ID 15 灾害 +18EA6A4（起点差 4）|47 4 Bytes +1A4C410..+1A4C413|4 Bytes → 4 Bytes|无已列条目交集|
|12 寿命|4 Bytes +18EA64C..+18EA64F|ID 17 战死 +18EA650（起点差 4）|11 4 Bytes +1A4BCCC..+1A4BCCF|4 Bytes → 4 Bytes|无已列条目交集|
|12 寿命|4 Bytes +18EA64C..+18EA64F|ID 17 战死 +18EA650（起点差 4）|42 4 Bytes +1A4C3BC..+1A4C3BF|4 Bytes → 4 Bytes|无已列条目交集|
|13 伤兵|4 Bytes +18EA6EC..+18EA6EF|ID 21 武将负伤 +18EA6F0（起点差 4）|24 4 Bytes +1A4BD6C..+1A4BD6F|4 Bytes → 4 Bytes|无已列条目交集|
|13 伤兵|4 Bytes +18EA6EC..+18EA6EF|ID 21 武将负伤 +18EA6F0（起点差 4）|55 4 Bytes +1A4C45C..+1A4C45F|4 Bytes → 4 Bytes|无已列条目交集|
|15 灾害|4 Bytes +18EA6A4..+18EA6A7|ID 16 提案 +18EA6A8（起点差 4）|17 4 Bytes +1A4BD24..+1A4BD27|4 Bytes → 4 Bytes|无已列条目交集|
|15 灾害|4 Bytes +18EA6A4..+18EA6A7|ID 16 提案 +18EA6A8（起点差 4）|48 4 Bytes +1A4C414..+1A4C417|4 Bytes → 4 Bytes|无已列条目交集|
|16 提案|4 Bytes +18EA6A8..+18EA6AB|ID 18 战法伤害 +18EA6D8（起点差 48）|18 4 Bytes +1A4BD28..+1A4BD2B|4 Bytes → 4 Bytes|无已列条目交集|
|16 提案|4 Bytes +18EA6A8..+18EA6AB|ID 18 战法伤害 +18EA6D8（起点差 48）|49 4 Bytes +1A4C418..+1A4C41B|4 Bytes → 4 Bytes|无已列条目交集|
|17 战死|4 Bytes +18EA650..+18EA653|ID 10 自动发生历史事件 +18EA65C（起点差 12）|12 4 Bytes +1A4BCD0..+1A4BCD3|4 Bytes → 4 Bytes|无已列条目交集|
|17 战死|4 Bytes +18EA650..+18EA653|ID 10 自动发生历史事件 +18EA65C（起点差 12）|43 4 Bytes +1A4C3C0..+1A4C3C3|4 Bytes → 4 Bytes|无已列条目交集|
|18 战法伤害|4 Bytes +18EA6D8..+18EA6DB|ID 19 单挑 +18EA6DC（起点差 4）|19 4 Bytes +1A4BD58..+1A4BD5B|4 Bytes → 4 Bytes|无已列条目交集|
|18 战法伤害|4 Bytes +18EA6D8..+18EA6DB|ID 19 单挑 +18EA6DC（起点差 4）|50 4 Bytes +1A4C448..+1A4C44B|4 Bytes → 4 Bytes|无已列条目交集|
|19 单挑|4 Bytes +18EA6DC..+18EA6DF|ID 37 包围占领 +18EA6E0（起点差 4）|20 4 Bytes +1A4BD5C..+1A4BD5F|4 Bytes → 4 Bytes|无已列条目交集|
|19 单挑|4 Bytes +18EA6DC..+18EA6DF|ID 37 包围占领 +18EA6E0（起点差 4）|51 4 Bytes +1A4C44C..+1A4C44F|4 Bytes → 4 Bytes|无已列条目交集|
|20 恢复耐久|4 Bytes +18EA6E8..+18EA6EB|ID 13 伤兵 +18EA6EC（起点差 4）|23 4 Bytes +1A4BD68..+1A4BD6B|4 Bytes → 4 Bytes|无已列条目交集|
|20 恢复耐久|4 Bytes +18EA6E8..+18EA6EB|ID 13 伤兵 +18EA6EC（起点差 4）|54 4 Bytes +1A4C458..+1A4C45B|4 Bytes → 4 Bytes|无已列条目交集|
|21 武将负伤|4 Bytes +18EA6F0..+18EA6F3|ID 22 显示敌部队情报 +18EA6F4（起点差 4）|25 4 Bytes +1A4BD70..+1A4BD73|4 Bytes → 4 Bytes|无已列条目交集|
|21 武将负伤|4 Bytes +18EA6F0..+18EA6F3|ID 22 显示敌部队情报 +18EA6F4（起点差 4）|56 4 Bytes +1A4C460..+1A4C463|4 Bytes → 4 Bytes|无已列条目交集|
|22 显示敌部队情报|4 Bytes +18EA6F4..+18EA6F7|ID 23 合作效果 +18EA6F8（起点差 4）|26 4 Bytes +1A4BD74..+1A4BD77|4 Bytes → 4 Bytes|无已列条目交集|
|22 显示敌部队情报|4 Bytes +18EA6F4..+18EA6F7|ID 23 合作效果 +18EA6F8（起点差 4）|57 4 Bytes +1A4C464..+1A4C467|4 Bytes → 4 Bytes|无已列条目交集|
|23 合作效果|4 Bytes +18EA6F8..+18EA6FB|ID 24 武将的血缘关系 +18EA6FC（起点差 4）|27 4 Bytes +1A4BD78..+1A4BD7B|4 Bytes → 4 Bytes|无已列条目交集|
|23 合作效果|4 Bytes +18EA6F8..+18EA6FB|ID 24 武将的血缘关系 +18EA6FC（起点差 4）|58 4 Bytes +1A4C468..+1A4C46B|4 Bytes → 4 Bytes|无已列条目交集|
|24 武将的血缘关系|4 Bytes +18EA6FC..+18EA6FF|ID 39 截断兵线效果（断粮影响） +18EA700（起点差 4）|28 4 Bytes +1A4BD7C..+1A4BD7F|4 Bytes → 4 Bytes|无已列条目交集|
|24 武将的血缘关系|4 Bytes +18EA6FC..+18EA6FF|ID 39 截断兵线效果（断粮影响） +18EA700（起点差 4）|59 4 Bytes +1A4C46C..+1A4C46F|4 Bytes → 4 Bytes|无已列条目交集|
|25 自动占领范围|4 Bytes +18EA704..+18EA707|ID 26 燃烧伤害 +18EA708（起点差 4）|30 4 Bytes +1A4BD84..+1A4BD87|4 Bytes → 4 Bytes|无已列条目交集|
|25 自动占领范围|4 Bytes +18EA704..+18EA707|ID 26 燃烧伤害 +18EA708（起点差 4）|61 4 Bytes +1A4C474..+1A4C477|4 Bytes → 4 Bytes|无已列条目交集|
|26 燃烧伤害|4 Bytes +18EA708..+18EA70B|ID 27 士气影响 +18EA70C（起点差 4）|31 4 Bytes +1A4BD88..+1A4BD8B|4 Bytes → 4 Bytes|无已列条目交集|
|26 燃烧伤害|4 Bytes +18EA708..+18EA70B|ID 27 士气影响 +18EA70C（起点差 4）|62 4 Bytes +1A4C478..+1A4C47B|4 Bytes → 4 Bytes|无已列条目交集|
|27 士气影响|4 Bytes +18EA70C..+18EA70F|ID 28 合并势力 +18EA718（起点差 12）|32 4 Bytes +1A4BD8C..+1A4BD8F|4 Bytes → 4 Bytes|无已列条目交集|
|27 士气影响|4 Bytes +18EA70C..+18EA70F|ID 28 合并势力 +18EA718（起点差 12）|63 4 Bytes +1A4C47C..+1A4C47F|4 Bytes → 4 Bytes|无已列条目交集|
|28 合并势力|4 Bytes +18EA718..+18EA71B|ID 29 交易的移动天数 +18EA71C（起点差 4）|33 4 Bytes +1A4BD98..+1A4BD9B|4 Bytes → 4 Bytes|无已列条目交集|
|28 合并势力|4 Bytes +18EA718..+18EA71B|ID 29 交易的移动天数 +18EA71C（起点差 4）|64 4 Bytes +1A4C488..+1A4C48B|4 Bytes → 4 Bytes|无已列条目交集|
|29 交易的移动天数|4 Bytes +18EA71C..+18EA71F|ID 30 来自异民族势力攻击 +18EA720（起点差 4）|34 4 Bytes +1A4BD9C..+1A4BD9F|4 Bytes → 4 Bytes|无已列条目交集|
|29 交易的移动天数|4 Bytes +18EA71C..+18EA71F|ID 30 来自异民族势力攻击 +18EA720（起点差 4）|65 4 Bytes +1A4C48C..+1A4C48F|4 Bytes → 4 Bytes|无已列条目交集|
|30 来自异民族势力攻击|4 Bytes +18EA720..+18EA723|ID 31 输送部队机动 +18EA724（起点差 4）|35 4 Bytes +1A4BDA0..+1A4BDA3|4 Bytes → 4 Bytes|无已列条目交集|
|30 来自异民族势力攻击|4 Bytes +18EA720..+18EA723|ID 31 输送部队机动 +18EA724（起点差 4）|66 4 Bytes +1A4C490..+1A4C493|4 Bytes → 4 Bytes|无已列条目交集|
|31 输送部队机动|4 Bytes +18EA724..+18EA727|ID 32 俘虏 +18EA728（起点差 4）|36 4 Bytes +1A4BDA4..+1A4BDA7|4 Bytes → 4 Bytes|无已列条目交集|
|31 输送部队机动|4 Bytes +18EA724..+18EA727|ID 32 俘虏 +18EA728（起点差 4）|67 4 Bytes +1A4C494..+1A4C497|4 Bytes → 4 Bytes|无已列条目交集|
|32 俘虏|4 Bytes +18EA728..+18EA72B|ID 33 敌势力的计略执行 +18EA72C（起点差 4）|37 4 Bytes +1A4BDA8..+1A4BDAB|4 Bytes → 4 Bytes|无已列条目交集|
|32 俘虏|4 Bytes +18EA728..+18EA72B|ID 33 敌势力的计略执行 +18EA72C（起点差 4）|68 4 Bytes +1A4C498..+1A4C49B|4 Bytes → 4 Bytes|无已列条目交集|
|33 敌势力的计略执行|4 Bytes +18EA72C..+18EA72F|ID 34 敌势力的解除执行 +18EA730（起点差 4）|38 4 Bytes +1A4BDAC..+1A4BDAF|4 Bytes → 4 Bytes|无已列条目交集|
|33 敌势力的计略执行|4 Bytes +18EA72C..+18EA72F|ID 34 敌势力的解除执行 +18EA730（起点差 4）|69 4 Bytes +1A4C49C..+1A4C49F|4 Bytes → 4 Bytes|无已列条目交集|
|34 敌势力的解除执行|4 Bytes +18EA730..+18EA733|ID 9 自己每府加成大小 +18EBD84（起点差 5716）|39 4 Bytes +1A4BDB0..+1A4BDB3|4 Bytes → 4 Bytes|无已列条目交集|
|34 敌势力的解除执行|4 Bytes +18EA730..+18EA733|ID 9 自己每府加成大小 +18EBD84（起点差 5716）|70 4 Bytes +1A4C4A0..+1A4C4A3|4 Bytes → 4 Bytes|无已列条目交集|
|35 女性武将|Byte +18EA698..+18EA698|ID 36 在野武将登场城市 +18EA699（起点差 1）|14 Byte +1A4BD18..+1A4BD18|Byte → Byte|无已列条目交集|
|35 女性武将|Byte +18EA698..+18EA698|ID 36 在野武将登场城市 +18EA699（起点差 1）|45 Byte +1A4C408..+1A4C408|Byte → Byte|无已列条目交集|
|36 在野武将登场城市|Byte +18EA699..+18EA699|ID 11 恢复伤兵 +18EA6A0（起点差 7）|15 Byte +1A4BD19..+1A4BD19|Byte → Byte|无已列条目交集|
|36 在野武将登场城市|Byte +18EA699..+18EA699|ID 11 恢复伤兵 +18EA6A0（起点差 7）|46 Byte +1A4C409..+1A4C409|Byte → Byte|无已列条目交集|
|37 包围占领|4 Bytes +18EA6E0..+18EA6E3|ID 6 区域附加成大小 +18EA6E4（起点差 4）|21 4 Bytes +1A4BD60..+1A4BD63|4 Bytes → 4 Bytes|无已列条目交集|
|37 包围占领|4 Bytes +18EA6E0..+18EA6E3|ID 6 区域附加成大小 +18EA6E4（起点差 4）|52 4 Bytes +1A4C450..+1A4C453|4 Bytes → 4 Bytes|无已列条目交集|
|38 邻接区域效果（府加成）|Byte +18EA6E4..+18EA6E4|ID 20 恢复耐久 +18EA6E8（起点差 4）|22 Byte +1A4BD64..+1A4BD64|Byte → Byte|无已列条目交集|
|38 邻接区域效果（府加成）|Byte +18EA6E4..+18EA6E4|ID 20 恢复耐久 +18EA6E8（起点差 4）|53 Byte +1A4C454..+1A4C454|Byte → Byte|无已列条目交集|
|38 邻接区域效果（府加成）|Byte +18EA6E4..+18EA6E4|ID 20 恢复耐久 +18EA6E8（起点差 4）|1 4 Bytes +1A4BEF4..+1A4BEF7|Byte → 4 Bytes|无已列条目交集|
|38 邻接区域效果（府加成）|Byte +18EA6E4..+18EA6E4|ID 20 恢复耐久 +18EA6E8（起点差 4）|2 4 Bytes +1A4BF0C..+1A4BF0F|Byte → 4 Bytes|无已列条目交集|
|39 截断兵线效果（断粮影响）|Byte +18EA700..+18EA700|ID 25 自动占领范围 +18EA704（起点差 4）|29 Byte +1A4BD80..+1A4BD80|Byte → Byte|无已列条目交集|
|39 截断兵线效果（断粮影响）|Byte +18EA700..+18EA700|ID 25 自动占领范围 +18EA704（起点差 4）|60 Byte +1A4C470..+1A4C470|Byte → Byte|无已列条目交集|
|40 地图滤镜相关，看海用5|Float +123EA38..+123EA3B|ID 4 游戏难度 +18EA648（起点差 6994960）|74 Float +1347C28..+1347C2B|Float → Float|无已列条目交集|
|41 mov，看海用5|Byte SAN14PK_SC.exe+D154+2|无可比后继|无映射|未比较|—|
|42 影响滤镜2.5|Float +123EA2C..+123EA2F|ID 43 影响滤镜3.5 +123EA34（起点差 8）|72 Float +1347C1C..+1347C1F|Float → Float|无已列条目交集|
|43 影响滤镜3.5|Float +123EA34..+123EA37|ID 40 地图滤镜相关，看海用5 +123EA38（起点差 4）|73 Float +1347C24..+1347C27|Float → Float|无已列条目交集|

## 全表直接条目交集

旧表：1 对。
- ID 6 区域附加成大小 Byte +18EA6E4..+18EA6E4 与 ID 38 邻接区域效果（府加成） Byte +18EA6E4..+18EA6E4
传承版 1.0.2.0：0 对。

## 类型边界与风险

Byte 为 1 字节，4 Bytes 和 Float 为 4 字节。新表 14/15 分别位于 +1A4BD18 和 +1A4BD19，均为 Byte。若把 14 擅自改成 4 Bytes，范围 +1A4BD18..+1A4BD1B 将覆盖 15 的 +1A4BD19。当前表本身没有这样写。B 副本 45/46 的 +1A4C408/+1A4C409 同理。
旧 6/38 为同址别名。旧 Byte 与新 4 Bytes 的变化应逐项看新范围；旧版邻距不能直接推断新版布局。未列入 CT 的游戏字段仍可能相邻，无法仅据 XML 判断真实数据结构或写入安全性。新表 29/60 的 Byte 与后一项起点相差 4，当前范围不交集。
脚本、指针、绝对地址、分组和不同模块无法据此推断运行时覆盖。v1.5 表包含脚本，未执行；无模块加固定偏移形式的普通直接条目时无法纳入此交集统计。脚本内部地址和版本适用性需单独审阅。

## 审阅摘要

旧表 39 个、新表 69 个可解析的模块直接标量条目。旧表唯一已列范围交集为 ID 6/38 同址 Byte。新表没有已列直接标量条目的实际范围交集。此结论不涵盖未列游戏字段。

旧 Byte 对应新 4 Bytes 的映射包括旧 0→新6、旧7→新7、旧3/8→新5、旧9→新4、旧6/38→新1/2。旧3本身标注错误绝对地址，旧6/38同址且新映射具有不同语义。新4、7、6 的范围分别为 +1A4CCF8..+1A4CCFB、+1A4CCFC..+1A4CCFF、+1A4CD14..+1A4CD17。前两者首尾相接，没有重叠。新6与新5 +1A4CD20..+1A4CD23 也没有重叠。

真实紧邻例子为旧35/36 +18EA698/+18EA699，均 Byte，对应新14/15 +1A4BD18/+1A4BD19，及新45/46 +1A4C408/+1A4C409，均 Byte。若误把前者当 4 Bytes，分别覆盖后者所在字节；这是改宽后的假设风险，现有 CT 未如此声明。原表的 4 Bytes 类型变化本身不能证明游戏字段实际宽度。

复现脚本为 audit_ct_widths.py，从游戏目录运行。脚本只读 CT 和既有静态对照报告，写入本报告。未执行任何 CT 脚本。v1.5 含符号地址与汇编脚本，无法按该直接地址方法比较。
