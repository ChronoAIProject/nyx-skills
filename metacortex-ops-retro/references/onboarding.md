# 开通或升级复盘分析员

先查本商户是否已有复盘分析员，有则复用原人。复用内容团队已保存的公司/工作区/Google/X记录；全新分析员需要老板同意建队与明确“把账号接给团队”，沿用content-team的两步，已有同意不重复问。不得碰任何其他商户、个人或组织员工。

只读公司档案、各岗位索引，按原sheet-storage.md建指标表、建议表和报告文件夹。由owner初始化内容团队的配方三页/精确命名范围及固定公式，来源为content_resources.py和work-orders.json；不改已有工作单列或ContentGate。把真实表ID和连接ID写进Role。Google grant→完整operations→分页读回；X仅公开指标GET端点，缺X记录gap不挡Google。配方写权限仅ContentRecipe/ContentPerformanceLeft/ContentPerformanceRight/ContentRecipeKeys，读ContentRecipeCalc与发布回执索引；不给内容状态或排班写权限。

按老板所选时区，每周一收数09:00、周报与配方09:30；已有时间保留。执行者是这位分析员本人，NyxBot不另排核对，不派活。配方自动采用，流程建议交老板。需要的原指标/建议结构以sheet-storage.md为准，不能只为验收省掉原周报功能。开通后让分析员单独产出配方一次，可无已发样本但必须如实neutral/peer并写缺口，不发真帖。

mc-test实际X目录依据：GET /users/{id}/tweets= get_user_tweets，支持id、max_results、pagination_token、tweet.fields；目录无批量GET /tweets。owner用producer_x_rules生成已核账号的精确只读规则，完整服务selection合并原有指标/报告规则后逐项读回。同行先验复用既有X对标表，不因此开放个人账号时间线或发帖端点。若分页/缺指标超过已构造场景，按实际片数重算并保存断点，不在200上限处硬冲。
