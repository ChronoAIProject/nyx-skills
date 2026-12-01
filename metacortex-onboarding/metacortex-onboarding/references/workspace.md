# 第 1、4 步：公司档案和 Drive 工作台

## 目录和命名

用户 Drive 里建一个根目录 `Metacortex · <公司名>`，下面按 `drive-layout.md` 分 00 说明、01 资料库、02 社群与客户、03 市场与品牌、04 经营管理、99 归档。只建用户勾选的岗位需要的文件夹（各岗位 `drive.folders` 的并集）。文件名一律 `<岗位或模块>｜<内容>（状态）`，不写公司名。

## 公司档案

一份 Google 文档 `00 说明/说明｜公司档案`，结构按技能 metacortex-company-profile 的 references/profile-doc.md：开头「0. 索引」一行一个 `键: 值`，后面按节写公司、品牌语气、人和角色、对外渠道、知识资源、官方来源、共享工作台、当前活动、社媒、视频、口碑监测、复盘、版本和变更。

- 第 1 步问完就建这份文档（模板规格 `templates/profile-doc.json`），把回答填进对应节；没问到的节写「无」或「待定」。
- 第 4 步每建一个文件夹或表，就把 ID 写进「0. 索引」（键名照各岗位 `drive.index_keys`）。
- 档案改动后，在「版本和变更」节记一行日期和改了什么。

## 建表的两种做法

1. **按规格建（默认，表格都用这个）**：读 `templates/<模板>.json`，用用户的 Google 连接调一次 `POST /v4/spreadsheets`，分页、表头、公式、冻结行、列宽、隐藏列、只提醒保护放在同一个请求体里，`properties.timeZone` 写公司时区；建好后用 `PATCH /drive/v3/files/<ID>?addParents=<文件夹>&removeParents=<原父目录>` 挪进对应文件夹。**不要用 `:batchUpdate`**（会触发审批）。
2. **文档**（kind=doc）：`POST /upload/drive/v3/files?uploadType=multipart`，把规格里的正文以 `text/markdown` 上传并转成 Google 文档，`parents` 写目标文件夹。
3. **复制公开模板**（备选）：公开模板文件夹 `1bidBOgWGCdY1NSiCtdTDslqqi1-DV62k`，各模板文件 ID 在 `conventions.md`「模板文件登记」。`POST /drive/v3/files/<模板 ID>/copy`，`parents`、`name` 按上面的规则。复制来的表时区是 Asia/Singapore；公司时区不同时用做法 1。读不到模板文件（没公开）就用做法 1。

规格里的 `row_formulas` 不建进表：员工每追加一行数据，按那一行的行号把公式写进同一行。`time_zone: "{公司时区}"` 建表时换成档案里的时区。

建完每张表回读一次：分页名、表头行、公式都在，才算建好；在开通记录里写文件 ID。

## 开通记录

`00 说明/说明｜开通记录`（规格 `templates/onboarding-record.json`）第一个建，之后每一小步追加一行。员工不读这张表。
