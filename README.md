sec6-otp-replay
===============

迁移说明：旧实现把计数器直接取整，前导零、非 ASCII 数字与负数都能过；新要求计数器可为整数或十进制字符串，字符串须全为 ASCII 数字、长度至少一且为规范形式（不得有多余前导零，只有单个 0 例外），解析值限定 0 到 2147483647（含两端），负数与超界报 ValueError。旧实现就地改写状态；新要求状态含 last 与 resends 两个整数字段（last 为最近接受的计数器、resends 为该计数器已重发通过的次数，缺省时 last 视为负一、resends 视为零），返回含 ok、reason、state 的新状态。判定：小于 last 为 replay；等于 last 时 resends 已达 resend_limit 也判 replay，否则接受并让 resends 加一、reason 为 resend；大于 last 则接受、reason 空串、新状态把 last 置为该值并把 resends 清零；resend_limit 须为非负整数否则 ValueError。批量按顺序推进，前项成功后的状态作为后项输入，同批同一计数器只能成功一次；同一计数器与同一状态重复校验结论相同。

## 字段表

| 字段 | 取值 |
| --- | --- |
| 所属领域 | 安全 |
| 子方向 | 漏洞检测与攻防 |
| 任务类型 | Bugfix |
| 语言/框架 | Python 3, pytest |
| 环境可复现等级 | 无外部依赖 |