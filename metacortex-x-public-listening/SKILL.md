---
name: metacortex-x-public-listening
description: 通过 NyxID 中客户自己的 twitterapi.io 服务读取获准 X 公开讨论；不发帖、不私信。
version: '1.0'
metadata:
  category: tool-based
  tool-list:
  - nyxid__settings_link
  - nyx__search_tools
  - nyx__call_tool
  tag:
  - ai-employee
  - capability
  depends-on: []
---

## Overview

查你关心的公开讨论，给出可回看的原帖和时间。

只读客户允许的公开来源，不把缺失结果解释成没有讨论。

## Approach

1. **确定查询** 确认关键词、账号和时间窗口。
   Asks you
2. **核对连接** 验证客户自己的公开查询连接。
3. **回读来源** 取原帖、去重并保留时间与查询范围。

## Needs and produces

Needs: 客户的 twitterapi.io 连接、获准关键词、账号和时间范围。
Produces: 带原帖链接的公开讨论清单及覆盖缺口。

## Details

单服务 twitterapi.io。目录未收录时 settings_link(area=services)：服务名 twitterapi.io、地址 https://api.twitterapi.io、Header 认证键 x-api-key；key 只填 NyxID 页面。按实际 schema 使用已验证连接，不复制内部账号或示例用户。
用 nyx__search_tools 找实际 request，先 GET /twitter/user/info?userName=<客户指定公开账号> 验证，再按当前服务 schema 查询公开帖子。保留作者、时间、原链接和查询条件，按原帖 ID 去重。禁止发帖、私信、登录抓取或绕过访问限制。
