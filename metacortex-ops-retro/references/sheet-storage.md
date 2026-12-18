# 第二代存储与写权限

复用specs/retro-metrics.json：唯一文件“经营分析｜指标表”。原页指标字典A:H、来源A:F、结果A:I不移动；扩展周指标A:N、收数记录A:H、覆盖A:F。数据分析员写BusinessResults/BusinessSources，复盘只读它们；复盘写RetroWeekly/RetroRuns，指标字典和覆盖由owner配置。

复用specs/retro-suggestions.json：“运营复盘｜建议表”。建议A:R（RetroSuggestions）、报告A:L（RetroReports）、日志A:G（RetroLogs）。建议状态仅人改；本岗只追加提议和效果说明，不执行改岗/改排班。完整报告用report-storage.md的固定工作位及归档Doc；报告K只存短摘要，不冒称全文备份。

内容配方仍写内容团队同表Recipe/Performance/RecipeCalc；ContentGate/A:P不变。复盘只能写指定94个配方/收数/分组键A1块，不能改工作单、成员/班次或公式。使用RAW，每块5行/13格/128字符，单次body≤65536；写回执与最终命名范围读回校验，原始opaque值不截断。

固定Doc/表ID只从同一档案索引取，任何新资源由owner先登记和配置。不复制维护者文件，不固定组织Drive ID，不读私人仓库。

同行与报告权限是本岗包references/workspace_operations.py，列来自peer_schema.py、report_storage.py。XBench/Calc扩展仍在同一指标文件，四范围RetroXBench/Stats/State/Current按spec原值；完整报告Doc/运行checkpoint都是开通预建固定ID，不授任意创建或发现。追加最多3行×18格×192字符，最坏转义62208字节加JSON结构仍≤65536；全文只在≤3072字符的报告Doc。
