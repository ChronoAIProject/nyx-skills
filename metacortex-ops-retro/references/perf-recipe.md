# 下周内容配方（Google，复盘 1.6）

每周一除原周报再产出配方，也可单独跑一次配方验收。既有复盘分析员承担，不向内容团队加人。存储全在商户Google，绝不读个人Auto-X/GitHub作为商户数据；程序参考不包含个人账号或固定商户ID。配方自动生效；改技能、流程、权限、配额、排班等仍只记建议表交老板。不得改建议状态。

## 开通绑定

用老板已同意组队及明确接账号的记录，在已有内容团队Sheet填真实ID；owner核对ContentRecipe、ContentPerformance、ContentRecipeCalc、ContentRecipeKeys。现有团队无页时由owner独立资源初始化回合创建，不让分析员改表结构。复盘员Google operations：读指标表/建议表既有范围，另只读内容团队ContentArchive、ContentEvents、ContentRecipe、ContentPerformance、ContentRecipeCalc、ContentRecipeKeys；团队表PUT只能ContentRecipe、ContentPerformanceLeft、ContentPerformanceRight、ContentRecipeKeys。不得授ContentGate、ContentOrder*、ContentControl、ContentMembers、ContentSchedules的写权限，不授sheets_batch_update_spreadsheet给员工。X只给已有连接的公开GET /users/{id}/tweets（get_user_tweets，id固定为控制记录已核账号ID），query tweet.fields=public_metrics,created_at、max_results=100，按pagination_token翻页；仅在实际目录存在时才可选批量GET /tweets；不授发帖/上传。无X就写缺口，不要申请个人凭证。

## 收数

1. 从发布员的真实发布事件与归档链接去重，绑定同一账号/商户；只选run_mode=production且done:published，排除彩排/测试/unknown。先读固定范围索引，必要时只补对应回执行；不读全文稿件来猜属性。收集过去30天、至少3天的已发帖，最多200条，每页最多100条账号时间线的公开指标，按发布回执ID过滤；不把未记录的帖子纳入。原始字段impression_count及like/retweet/reply/quote/bookmark_count缺任一个就记gap，绝不当零；只用累计公开值，不碰账单或私有分析。互动为五项之和，由Sheets公式SUM计算，不手算。字段路径以连接真实目录为准，查不到或不可用如实留缺口。
2. 按PERFORMANCE_COLUMNS写ContentPerformanceLeft（A:I）及ContentPerformanceRight（K:T），两者固定同200行；J的SUM(P:T)由owner预建，员工不覆盖。逻辑列：post_id/published_at/pillar/hook/image_format/art_style/slot/hashtag/impressions/events/source/collected_at/gap/run_mode/work_id。属性取发布回执actual，未知写unknown，不从正文猜支柱，不把photo当画风。缺数的行保留gap；空白行清空旧数据以免混周。时段按回执商户时区，不能把时段建议改成排班。全部文本RAW，指标取工具原值；互动列用开通预建SUM公式；员工只填P:T的五项原始返回值，不覆盖J。每个左右半行独立写，每次≤5行×10格，每格≤128字符，最坏5×10×128×6=38400字节+结构，发送前按实际JSON确认≤65536。真实URL超192不截断，独立source格可至512且相应降低批行；不写正文。
3. 把六维度中已有合规值填ContentRecipeKeys，最多32组，其余记录缺口；采样/截断会使own依据失效。配方计算页公式由owner预建，读ContentRecipeCalc拿数。不要用模型算区间或补数字。同维本组vs其余可比帖，双方n≥5、有曝光且无缺失，平均曝光或互动率95%区间严格分离才按own；两信号相反conflict保持。公式含Poisson区间并按帖子离散度扩宽，与参考compute.py离线复算一致。零曝光ER为空。
4. own不成立，才考虑已核实同行高表现类型：同行成熟样本≥5、相对该同行中位数lift>1、互动率不低于其自身中位数；只对真正可观察的属性给peer先验并附普通来源链接。不能读取同行数据时neutral保持，不能捏造。各值权重1.5/1/0.5/0；0仅禁选的降级卡等，不停支柱。explore=0.2。无需老板改状态，约束不变。

## 写配方

ContentRecipe A2:F2写schema=content-perf-recipe/v1、适用周一、周日、账号、采集时刻、0.2；第3行空；第4–35行按COLUMNS写最多32组。第36行留空。n/impressions/events/imp95/er/er95只复制Google计算结果，basis区分own/peer/neutral/conflict/missing/excluded，附来源/不足说明。分组和配方不含正文或客户原话。先读旧week，禁止回滚较新周；同周原范围更新不追加副本，清空尾部旧组；写入使用RAW，每次最多5行×13格，按实际JSON≤65536，组文本≤128、标签≤48，区间原值不改精度。最后完整读回核对schema/周/账号和所有组，失败不宣称出配方。

**原生工具没有Python执行器**：content_recipe.py是公开离线复算辅助，不得假称已经运行。生产数值来自开通时预建的Google公式；公式缺失或Google返回错误就记缺口，保持原策略，不改写公式、不用模型冒算。每周配方独立于原周报收数是否成功；周报某岗位缺数不阻止有真实内容指标的配方。

预算（固定200帖/32组，含结果分片和有限重试）见recipe-budgets.json。超过构造场景按真实待取页重算；中断沿用同周/同ID断点，写超时先读回，不盲重复。根SKILL.md≤65536字节，其余按需读，不预载整本指标表或参考脚本。

### 原生写入辅助与精确权限

生产更新分块只用content_resources.recipe_write_ranges生成的94个**完整A1字符串**，其值同时进入复盘员operations.path.range.one_of；不把固定命名范围反复当分页起点。单次5行、最多13格、每格≤128字符，最坏转义49920字节+结构<65536。ContentRecipe七块、表现左/右各40块、分组键七块，每块核Google返回的updatedRange/updatedCells，最后完整读取对应固定命名范围核对原值；不逐块重读整页。producer_write_plan生成同一映射，员工不能自行拼列或偏移；来源用规范X链接≤128，长理由留原周报Doc，不能截断ID。读取仍用ContentRecipe等命名范围。94值按平台真实100上限校验，不另设余量。严禁授权ContentGate或ContentOrder/控制/成员/班次的写路径。

技术分页名固定为Recipe、Performance、RecipeCalc，避免原生路径值拒绝中文A1；中文说明只在页内。更新偏移按resource-table.json的recipeProducerWriteRanges原值，读用固定命名范围，operations配置和调用字符串必须逐字相同。

mc-test实际X目录依据：GET /users/{id}/tweets= get_user_tweets，支持id、max_results、pagination_token、tweet.fields；目录无批量GET /tweets。owner用producer_x_rules生成已核账号的精确只读规则，完整服务selection合并原有指标/报告规则后逐项读回。同行先验复用既有X对标表，不因此开放个人账号时间线或发帖端点。若分页/缺指标超过已构造场景，按实际片数重算并保存断点，不在200上限处硬冲。
