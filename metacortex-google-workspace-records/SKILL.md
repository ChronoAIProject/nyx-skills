---
name: metacortex-google-workspace-records
description: 通过 NyxID 的 Google Workspace 连接读取和建立客户自己的档案、表格与结果文档；不访问其他客户资料。
version: '1.0'
metadata:
  category: tool-based
  tool-list:
  - nyx__list_connected_services
  - nyx__search_tools
  - nyx__call_tool
  tag:
  - ai-employee
  - capability
  depends-on: []
---

## Overview

把公司档案和员工工作记录放在你自己的 Google Drive，读写后都核对结果。

需要你连接自己的 Google 账号并确认操作；只处理这次选定的资料。

## Approach

1. **确认位置** 核对当前账号和获准处理的文件。
   Asks you
2. **完成读写** 通过已连接的服务执行当前任务。
3. **核对结果** 读回文件、表头或新增记录，返回可打开的链接。

## Needs and produces

Needs: Google Workspace 连接、获准目录或文件、确认过的读写任务。
Produces: 读回核验的内容、文件链接和证据；没有核验时标记未完成。

## Details

只通过 NyxID 使用一个服务：api-google-workspace。先用 nyx__list_connected_services 核对连接，用 nyx__search_tools 获取实际操作 schema，再 nyx__call_tool；不猜工具名或凭据。没有连接时由 metacortex-nyxid-employee-setup 提供现有托管链接。
先读 Drive about / files 的真实身份信息；向客户说明“资料会放在 <客户本人邮箱> 的 Google Drive”。只在本次客户上下文显示客户邮箱，不把邮箱写进公开技能包。
读文档使用 drive_export_file / drive_get_file，读表使用 sheets_get_values；枚举操作和分页全部读完。返回截断时按 next_offset/next_cursor 或 read_tool_result 读完，不重复已完成的写操作取回输出。
建根目录叫“AI 员工 · <公司名>”；档案为“00 说明/说明｜公司档案”。按 references/specs/*.json 建表，不复制维护者的表 ID。表格调用 POST /v4/spreadsheets，一次放入分页、表头、公式、列宽、隐藏列；时区来自客户。按 Drive 返回的真实 parents 移动文件，文档按规格上传并转换为 Google 文档。
使用包内 references/build_spec.py 渲染请求体时，只在调用者自己的运行环境执行；它不联网，也不是 NyxBot 服务器端工具。NyxBot 没有代码运行工具时直接读规格构建同样请求，不建议客户执行脚本。
工作流指定的每次写入后回读，核对文件归属、关键字段与新增记录。只创建或更新已获准内容；无权读时停下给一条补救步骤，不以新建副本绕过拒绝。
常用操作白名单按角色分别选择：drive_list_files、drive_get_file、drive_export_file、drive_create_file、drive_update_file、docs_batch_update_document、sheets_get_values、sheets_append_values、sheets_update_values。这里只是候选，具体名称与输入以当前 search_tools 返回为准。
