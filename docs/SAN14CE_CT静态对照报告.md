# 三国志14 CT 静态对照

旧表：`C:\Users\dell\Desktop\yx\看海及所有修改.CT`
新表：`C:\Users\dell\Desktop\yx\SAN14CE传承版_实用修改合集_1.0.2.0.CT`

仅解析磁盘 XML，未访问游戏进程、内存或执行任何 CT。下列地址和值来自文件，LastState 是保存状态，不能证明当前游戏行为。A/B 为新表标注的结构候选副本，尚未验证实际使用者。

## 后续验收进展

- 府加成沿用用户和论坛玩家的实测结果。专家模式“设定 1”的自势力及他势力邻接效果也有用户实测记录，对应新 ID 1、2。
- 难度、寿命、战死、女性武将、在野武将登场城市、恢复伤兵、灾害和提案，已在临时局通过界面差分确认 A 在提交开局设定时更新，B 进入地图后同步。局内单改 A 或 B 的难度字段未改变确认页，两个测试值均已恢复。历史事件的两次读数存在差异，字段编码待独立复核。详见[开局规则阶段验收](SAN14_camera_work/开局规则阶段验收.md)。
- 旧 ID 32 的“俘虏”在专家模式中有自势力、他势力两个独立滑块。两轮提交不同设置后，自势力 `+1A4C074`、他势力 `+1A4C08C` 分别与界面值对应，进入游戏后对应副本 `+1A4C764`、`+1A4C77C` 也同步。这支持字段对应；第二轮两项在一次提交中同时改变，尚未通过仅提交其中一项来排除所有混淆。均为 4 字节，实际俘虏效果未验收。详见[专家俘虏差分记录](SAN14_camera_work/专家俘虏差分记录.md)。
- 在临时局的专家设定确认页，分别对自势力 A、B 候选做单次 48→75 写入，页面均保持显示 48；两个值分别恢复并读回 48。页面可能缓存数据，且截图未记录精确时间，不能据此判断俘虏效果或否定地址对应。
- 新临时局专家模式设定交易为 114、运输机动为 133，确认后 `+1A4C02C`、`+1A4C05C` 分别匹配这两个值，进入地图后 `+1A4C71C`、`+1A4C74C` 同步。两项在同一次确认中提交；其实际交易天数及运输移动速度仍未验证。详见[交易运输差分记录](SAN14_camera_work/交易运输差分记录.md)。
- 运送目标预览中，固定任峻、1000 士兵、陈留至官渡，预览为 4 天。分别单次把运输 A 或 B 候选从 133 改成 100 并重新选择目标，预览仍为 4 天；采样确认期间写入值，测试后独立读回两处均为 133。单个短路线可能有缓存或天数取整，不能据此断定实际速度效果。未确认运送命令或推进回合。
- 按用户建议改用较远路线后，固定任峻、1000 士兵及陈留至考城以东同一平地，运输 A `+1A4C05C` 从 133 临时改为 100，并重建预览，预计天数由 9 变 13；恢复 133 后重建预览回到 9。截图附近的连续只读采样确认 A/B 为 100/133，测试后独立读回 133/133。这支持 A 影响该路线的预计天数，尚未验证实际进行阶段的移动速度。详见[交易运输差分记录](SAN14_camera_work/交易运输差分记录.md)。
- 后续对 B 候选再次单次写入 75，退出并重开专家设定4后，恢复前截图仍显示自势力 48。测试结束独立读回原值 48。截图时刻的内存值未同步采样，因此不能排除游戏提前覆盖了写入；俘虏概率效果仍待验证。
- CT 类型静态核验显示，新表 69 个可解析的模块直接标量条目之间没有已列范围重叠；旧表的 ID 6 和 38 共用一字节地址。此检查不涵盖 CT 未列出的游戏字段，不能证明写入后安全或生效。详见[CT 数据宽度静态核验](SAN14_camera_work/CT数据宽度静态核验.md)。
- 三个地图滤镜浮点在游戏中的读数为 4.5、5.5、6.0，与静态匹配相符。当前会话中该内存区域为只读，写入验证未成功。详见[地图滤镜候选验证记录](SAN14_camera_work/地图滤镜候选验证记录.md)。
- 视角远近和上限相关的旧 ID 2、5、41 尚无已验证的新地址。已观察到四处整数随滚轮同步变化，测试未观察到实际控制作用，测试值已恢复。详见[运行时验证记录](SAN14_camera_work/运行时验证记录.md)和[缩放边界复核](SAN14_camera_work/缩放边界复核.md)。
- 两轮只读往返采样均显示 `+1B67938` 在向外缩放时领先约 106–128 毫秒，在向内缩放时落后约 23–44 毫秒。测试最终读回全部初值。自动审批先拒绝了循环写入，随后用户明确授权单次测试，经正式审批执行。最多 8 秒的测试期间，游戏反复将目标从 1 写回 0，截图也无法精确对应锁定时段，因此视角控制作用仍未验证。测试后独立读回原值 0。详见[缩放只读时序报告](SAN14_camera_work/缩放只读时序报告.md)和[短时锁定验证记录](SAN14_camera_work/短时锁定验证记录.md)。

桌面根目录未发现同名 CT；桌面递归搜索发现上述两份 CT 文件。

- 旧表 SHA256 `5D686E3474E2A989B4B9AFC1341B7787171A0C491FEAED212C9529D6D8D53E99`
- 新表 SHA256 `1F749733315C60A4BBD7950809EB6D9D52A2B5C18D71694E5D3D9B6589CEE9A5`

## 逐项对照

|旧 ID / 名称|旧地址 / 类型 / 保存值|新 ID / 地址 / 类型 / 保存值|判断|
|---|---|---|---|
|0 最大府加成时加成比例|SAN14PK_SC.exe+18EBE84  / Byte / 140|6 / SAN14CE_SC.exe+1A4CD14 / 4 Bytes / 140|名称及字段排列相符，静态候选，未验证生效。|
|7 超级难度每府额外加成|SAN14Pk_sc.exe+18EBE7C / Byte / 16|7 / SAN14CE_SC.exe+1A4CCFC / 4 Bytes / 16|名称及字段排列相符，静态候选，未验证生效。|
|3 顶级难度（不对的地址)|7FF765F5BE8C / Byte / —|5 / SAN14CE_SC.exe+1A4CD20 / 4 Bytes / 19|旧表明确标为错误地址，且为绝对地址。按名称及旧 ID 8 的值 24，候选 ID 5；无法将旧绝对地址视为有效地址。|
|4 游戏难度|SAN14PK_SC.EXE+18EA648 / Byte / 4|10 / SAN14CE_SC.exe+1A4BCC8 / Byte / 4<br>41 / SAN14CE_SC.exe+1A4C3B8 / Byte / 4|名称及字段排列相符，静态候选，未验证生效。|
|6 区域附加成大小|SAN14PK_SC.EXE+18EA6E4 / Byte / 0|1 / SAN14CE_SC.exe+1A4BEF4 / 4 Bytes / 150<br>2 / SAN14CE_SC.exe+1A4BF0C / 4 Bytes / 100<br>22 / SAN14CE_SC.exe+1A4BD64 / Byte / 0<br>53 / SAN14CE_SC.exe+1A4C454 / Byte / 0|旧 ID 6 与 38 地址相同。ID 1/2 是专家模式数值候选，ID 22/53 是开关候选，语义和宽度不同，需区分。|
|8 顶级难度每府额外加成|SAN14PK_SC.exe+18EBE8C / Byte / 24|5 / SAN14CE_SC.exe+1A4CD20 / 4 Bytes / 19|旧值 24；新 ID 5 保存值 19，名称仍写 24，数值含义需核实。|
|9 自己每府加成大小|SAN14PK_SC.EXE+18EBD84 / Byte / 24|4 / SAN14CE_SC.exe+1A4CCF8 / 4 Bytes / 4|旧值 24，新 ID 4 保存值 4，基准值与每府加成未证实等价。|
|10 自动发生历史事件|SAN14PK_SC.exe+18EA65C / 4 Bytes / 1|13 / SAN14CE_SC.exe+1A4BCDC / 4 Bytes / 0<br>44 / SAN14CE_SC.exe+1A4C3CC / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|11 恢复伤兵|SAN14PK_SC.exe+18EA6A0 / 4 Bytes / 1|16 / SAN14CE_SC.exe+1A4BD20 / 4 Bytes / 1<br>47 / SAN14CE_SC.exe+1A4C410 / 4 Bytes / 1|名称及字段排列相符，静态候选，未验证生效。|
|16 提案|SAN14PK_SC.exe+18EA6A8 / 4 Bytes / 1|18 / SAN14CE_SC.exe+1A4BD28 / 4 Bytes / 1<br>49 / SAN14CE_SC.exe+1A4C418 / 4 Bytes / 1|名称及字段排列相符，静态候选，未验证生效。|
|15 灾害|SAN14PK_SC.exe+18EA6A4 / 4 Bytes / 1|17 / SAN14CE_SC.exe+1A4BD24 / 4 Bytes / 1<br>48 / SAN14CE_SC.exe+1A4C414 / 4 Bytes / 1|名称及字段排列相符，静态候选，未验证生效。|
|17 战死|SAN14PK_SC.exe+18EA650 / 4 Bytes / 2|12 / SAN14CE_SC.exe+1A4BCD0 / 4 Bytes / 1<br>43 / SAN14CE_SC.exe+1A4C3C0 / 4 Bytes / 1|名称及字段排列相符，静态候选，未验证生效。|
|12 寿命|SAN14PK_SC.exe+18EA64C / 4 Bytes / 0|11 / SAN14CE_SC.exe+1A4BCCC / 4 Bytes / 0<br>42 / SAN14CE_SC.exe+1A4C3BC / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|35 女性武将|SAN14PK_SC.exe+18EA698 / Byte / 0|14 / SAN14CE_SC.exe+1A4BD18 / Byte / 0<br>45 / SAN14CE_SC.exe+1A4C408 / Byte / 0|名称及字段排列相符，静态候选，未验证生效。|
|36 在野武将登场城市|SAN14PK_SC.exe+18EA699 / Byte / 0|15 / SAN14CE_SC.exe+1A4BD19 / Byte / 0<br>46 / SAN14CE_SC.exe+1A4C409 / Byte / 0|名称及字段排列相符，静态候选，未验证生效。|
|18 战法伤害|SAN14PK_SC.exe+18EA6D8 / 4 Bytes / 1|19 / SAN14CE_SC.exe+1A4BD58 / 4 Bytes / 1<br>50 / SAN14CE_SC.exe+1A4C448 / 4 Bytes / 1|名称及字段排列相符，静态候选，未验证生效。|
|19 单挑|SAN14PK_SC.exe+18EA6DC / 4 Bytes / 0|20 / SAN14CE_SC.exe+1A4BD5C / 4 Bytes / 0<br>51 / SAN14CE_SC.exe+1A4C44C / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|37 包围占领|SAN14PK_SC.exe+18EA6E0 / 4 Bytes / 0|21 / SAN14CE_SC.exe+1A4BD60 / 4 Bytes / 0<br>52 / SAN14CE_SC.exe+1A4C450 / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|38 邻接区域效果（府加成）|SAN14PK_SC.EXE+18EA6E4 / Byte / 0|22 / SAN14CE_SC.exe+1A4BD64 / Byte / 0<br>53 / SAN14CE_SC.exe+1A4C454 / Byte / 0<br>1 / SAN14CE_SC.exe+1A4BEF4 / 4 Bytes / 150<br>2 / SAN14CE_SC.exe+1A4BF0C / 4 Bytes / 100|旧 ID 6 同址；ID 22/53 为开关，1/2 为专家数值，不能直接等同。|
|20 恢复耐久|SAN14PK_SC.exe+18EA6E8 / 4 Bytes / 1|23 / SAN14CE_SC.exe+1A4BD68 / 4 Bytes / 1<br>54 / SAN14CE_SC.exe+1A4C458 / 4 Bytes / 1|名称及字段排列相符，静态候选，未验证生效。|
|13 伤兵|SAN14PK_SC.exe+18EA6EC / 4 Bytes / 0|24 / SAN14CE_SC.exe+1A4BD6C / 4 Bytes / 0<br>55 / SAN14CE_SC.exe+1A4C45C / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|21 武将负伤|SAN14PK_SC.exe+18EA6F0 / 4 Bytes / 0|25 / SAN14CE_SC.exe+1A4BD70 / 4 Bytes / 0<br>56 / SAN14CE_SC.exe+1A4C460 / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|22 显示敌部队情报|SAN14PK_SC.exe+18EA6F4 / 4 Bytes / 1|26 / SAN14CE_SC.exe+1A4BD74 / 4 Bytes / 1<br>57 / SAN14CE_SC.exe+1A4C464 / 4 Bytes / 1|名称及字段排列相符，静态候选，未验证生效。|
|23 合作效果|SAN14PK_SC.exe+18EA6F8 / 4 Bytes / 1|27 / SAN14CE_SC.exe+1A4BD78 / 4 Bytes / 1<br>58 / SAN14CE_SC.exe+1A4C468 / 4 Bytes / 1|名称及字段排列相符，静态候选，未验证生效。|
|24 武将的血缘关系|SAN14PK_SC.exe+18EA6FC / 4 Bytes / 0|28 / SAN14CE_SC.exe+1A4BD7C / 4 Bytes / 0<br>59 / SAN14CE_SC.exe+1A4C46C / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|39 截断兵线效果（断粮影响）|SAN14PK_SC.exe+18EA700 / Byte / 1|29 / SAN14CE_SC.exe+1A4BD80 / Byte / 1<br>60 / SAN14CE_SC.exe+1A4C470 / Byte / 1|名称及字段排列相符，静态候选，未验证生效。|
|25 自动占领范围|SAN14PK_SC.exe+18EA704 / 4 Bytes / 0|30 / SAN14CE_SC.exe+1A4BD84 / 4 Bytes / 0<br>61 / SAN14CE_SC.exe+1A4C474 / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|26 燃烧伤害|SAN14PK_SC.exe+18EA708 / 4 Bytes / 0|31 / SAN14CE_SC.exe+1A4BD88 / 4 Bytes / 0<br>62 / SAN14CE_SC.exe+1A4C478 / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|27 士气影响|SAN14PK_SC.exe+18EA70C / 4 Bytes / 0|32 / SAN14CE_SC.exe+1A4BD8C / 4 Bytes / 0<br>63 / SAN14CE_SC.exe+1A4C47C / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|28 合并势力|SAN14PK_SC.exe+18EA718 / 4 Bytes / 1|33 / SAN14CE_SC.exe+1A4BD98 / 4 Bytes / 1<br>64 / SAN14CE_SC.exe+1A4C488 / 4 Bytes / 1|名称及字段排列相符，静态候选，未验证生效。|
|29 交易的移动天数|SAN14PK_SC.exe+18EA71C / 4 Bytes / 0|34 / SAN14CE_SC.exe+1A4BD9C / 4 Bytes / 1<br>65 / SAN14CE_SC.exe+1A4C48C / 4 Bytes / 1|名称及字段排列相符，静态候选，未验证生效。|
|30 来自异民族势力攻击|SAN14PK_SC.exe+18EA720 / 4 Bytes / 1|35 / SAN14CE_SC.exe+1A4BDA0 / 4 Bytes / 0<br>66 / SAN14CE_SC.exe+1A4C490 / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|31 输送部队机动|SAN14PK_SC.exe+18EA724 / 4 Bytes / 0|36 / SAN14CE_SC.exe+1A4BDA4 / 4 Bytes / 0<br>67 / SAN14CE_SC.exe+1A4C494 / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|32 俘虏|SAN14PK_SC.exe+18EA728 / 4 Bytes / 0|37 / SAN14CE_SC.exe+1A4BDA8 / 4 Bytes / 0<br>68 / SAN14CE_SC.exe+1A4C498 / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|33 敌势力的计略执行|SAN14PK_SC.exe+18EA72C / 4 Bytes / 0|38 / SAN14CE_SC.exe+1A4BDAC / 4 Bytes / 0<br>69 / SAN14CE_SC.exe+1A4C49C / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|34 敌势力的解除执行|SAN14PK_SC.exe+18EA730 / 4 Bytes / 0|39 / SAN14CE_SC.exe+1A4BDB0 / 4 Bytes / 0<br>70 / SAN14CE_SC.exe+1A4C4A0 / 4 Bytes / 0|名称及字段排列相符，静态候选，未验证生效。|
|2 视角远近，全景用5，显示部队用4，勾选锁定|SAN14PK_SC.exe+19E68E0 / 4 Bytes / 1|无|未发现视角距离对应项。|
|5 视角上限cmp，看海用5|SAN14PK_SC.exe+D146+3 / Byte / 6|无|未发现视角上限指令字节对应项。|
|40 地图滤镜相关，看海用5|SAN14PK_SC.exe+123EA38 / Float / 6|74 / SAN14CE_SC.exe+1347C28 / Float / 6|名称及字段排列相符，静态候选，未验证生效。|
|41 mov，看海用5|SAN14PK_SC.exe+D154+2 / Byte / 6|无|未发现 mov 指令字节对应项。|
|42 影响滤镜2.5|SAN14PK_SC.exe+123EA2C / Float / 4.5|72 / SAN14CE_SC.exe+1347C1C / Float / 4.5|名称及字段排列相符，静态候选，未验证生效。|
|43 影响滤镜3.5|SAN14PK_SC.exe+123EA34  / Float / 5.5|73 / SAN14CE_SC.exe+1347C24 / Float / 5.5|名称及字段排列相符，静态候选，未验证生效。|

## 新表额外内容

新 ID 1/2 将旧邻接效果细分为自势力和他势力，保存值分别 150、100，均为 4 Bytes。ID 4/5/6/7 为府加成相关字段，其中 ID 4 缺少直接等价性证据，ID 5 的标签与保存值存在差异。

新 ID 8/9/40 为分组，A/B 各 30 个规则字段。两组对应地址差均为 0x6F0。规则字段名称和相对布局与旧表基本一致，但新表多数旧 Byte 字段改为 4 Bytes，尤其需要检查相邻字段宽度。

新 ID 71 为滤镜分组，72/73/74 为浮点字段，对应旧 42/43/40，保存值分别 4.5、5.5、6。新表未包含旧 2/5/41 的视角距离或指令字节项目。

## 证据与限制

旧表为 SAN14PK_SC.exe，新表为 SAN14CE_SC.exe。旧开局规则基址 +18EA648，新 A 为 +1A4BCC8，B 为 +1A4C3B8。字段偏移顺序支持结构对应；地址差异与保存值不能证明运行时生效。旧 ID 3 是错误绝对地址，不可直接重用。未发现新表中的汇编脚本。
