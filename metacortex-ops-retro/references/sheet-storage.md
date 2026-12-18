# 第二代存储与写权限

复用specs/retro-metrics.json：唯一文件“经营分析｜指标表”。原页指标字典A:H、来源A:F、结果A:I不移动；扩展周指标A:N、收数记录A:H、覆盖A:F。数据分析员写BusinessResults/BusinessSources，复盘只读它们；复盘写RetroWeekly/RetroRuns，指标字典和覆盖由owner配置。

复用specs/retro-suggestions.json：“运营复盘｜建议表”。建议A:R（RetroSuggestions）、报告A:L（RetroReports）、日志A:G（RetroLogs）。建议状态仅人改；本岗只追加提议和效果说明，不执行改岗/改排班。报告Doc保存正文；端点不可用可用报告K正文备份保存精简报告并明确无Doc。

内容配方仍写内容团队同表Recipe/Performance/RecipeCalc；ContentGate/A:P不变。复盘只能写指定94个配方/收数/分组键A1块，不能改工作单、成员/班次或公式。使用RAW，每块5行/13格/128字符，单次body≤65536；写回执与最终命名范围读回校验，原始opaque值不截断。

固定Doc/表ID只从同一档案索引取，任何新资源由owner先登记和配置。不复制维护者文件，不固定组织Drive ID，不读私人仓库。
