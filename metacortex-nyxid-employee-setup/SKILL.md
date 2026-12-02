---
name: metacortex-nyxid-employee-setup
description: 通过 NyxID 现有工具连接服务、创建个人专员并安装已核验技能，验收后按负责人确认的时间排班。
version: '1.0'
metadata:
  category: tool-based
  tool-list:
  - nyxid__list_subagents
  - nyxid__spawn_subagent
  - nyxid__update_subagent
  - nyxid__message_subagent
  - nyxid__wait_for_subagents
  - nyxid__grant_subagent
  - nyxid__search_agent_skills
  - nyxid__preview_agent_skill
  - nyxid__get_agent_skills
  - nyxid__set_agent_skills
  - nyxid__get_agent_operations
  - nyxid__set_agent_operations
  - nyxid__settings_link
  - nyxid__create_schedule
  - nyxid__list_schedules
  - nyxid__update_schedule
  - nyx__connect_service
  - nyx__wait_for_connection
  - nyx__list_connected_services
  - nyx__search_tools
  - nyx__call_tool
  - nyxid__skill_read
  tag:
  - ai-employee
  - capability
  depends-on: []
---

## Overview

把选定的工作方法装到你自己的员工上，连接你授权的账号，并核对保存的设置。

连接、创建和排班仍按你的 NyxID 权限确认；不会替你注册外部账号。

## Approach

1. **连接所需服务** 给出当前任务需要的授权链接，等你完成并验证。
   Asks you
2. **配置一位员工** 核验技能后创建个人专员，保留已有配置并核对保存结果。
   Asks you
3. **安排日常工作** 成果通过验收后，按你确认的时区和时间安排任务。
   Asks you

## Needs and produces

Needs: 负责人确认、岗位配置、公司事实包链接和已发布技能的精确版本。
Produces: 已验证的连接、专员与技能清单，或明确未完成项；获准后建立的日程。

## Details

这是一个服务的能力层：NyxID 自身的现有 nyxid__/nyx__ 工具。只由用户个人 NyxBot 执行管理动作，不建组织、不索取新权限、不借用维护者身份。
开场只解释选中的工作，问最少输入；用户答复前不创建或改动资源。图库已经装好主技能，不再次要求安装，不使用 latest，不替换已装的不同 pin。
技能读取：从 nyxid__skill_read(path=/) 开始，后续文件和依赖都携带 source_fingerprint；按 next_offset 读到 complete=true，核对 total_bytes/sha256。source_changed 时丢弃旧内容重读；不完成读取不创建员工。
连接：nyx__connect_service(service_slug=实际目录 slug)，立即把返回的 hosted link 发给客户；页面里填凭据，聊天里不收。nyx__wait_for_connection 完成后，用该服务的一次只读操作验证客户账号。已有连接同样验证，不单看连接状态。需要自定义服务时按 settings_link(area=services) 返回的现有页面一步步填；没有托管目录条目时不虚构预填链接。
X 使用 connect_service(service_slug=api-twitter) 的当前托管流程，客户按页面授权；不默认要求自建开发者 App。Tavily、twitterapi.io 的配置说明见相应能力。每次只接一项，未通过不说已接好。渠道机器人需要绑定实际员工：第3步只准备已有机器人和目标群，不把绑定当成创建员工的前置条件；第4步员工建立并装好技能后再调用对应渠道能力完成绑定、范围回读，第5步验证真实来宾成果。不能向尚不存在的员工发托管设置链接。
创建前：list_subagents 读取完整结果并核对是否已有本次公司/岗位实例；同名不能当作同一员工。保存有 resource ID 的续办记录并回读该对象；丢失创建响应先查询资源，不盲目重建。核对当前平台名额，余额或名额不足就停，不能停用无关员工腾空间。
每轮最多创建一位。spawn_subagent 的 description 是岗位职责和必要运行绑定，persona 是说话方式，不塞整份流程或公司资料，不传 task；description ≤2048 字符，persona ≤2000。事实包 ID 与工作表 ID 是运行绑定，客户业务事实仍在事实包。来宾的必要规则投影另见 metacortex-telegram-reception-channel。
安装前逐个 preview_agent_skill(精确名称/GUID, version=配置里的 major.minor)，取得完整 source/skill_id/name/version/sha256/dependencies；公开依赖必须全可读。get_agent_skills 取目标当前 revision。set_agent_skills(agent=目标, selection={expected_revision, skills=完整清单}) 是整表替换，必须合并保留其他 pin；每 agent 根 pin ≤16。更新冲突先回读，不盲目覆盖；普通权限下等用户点现有确认卡。
不给 set_agent_skills 传 preload，它没有这个字段。预加载只是可选的人类 Skills 编辑器设置，不能承诺由对话设置；不依赖预加载才可正确执行。给员工的首次任务和每条日程明确要求先读取已装岗位主技能。
安装到员工的是同一个岗位主技能（主技能引用流程成员），不是把整个依赖闭包装成多个根 pin。在专员上下文跳过开通管理步骤，只执行该主技能 Details 指定的“员工执行入口”；不让专员再建自己。
用 grant_subagent 只授予已验证、该岗位需要的服务；not_granted 留作待办。先用 get_agent_operations 不加 effect_class 过滤读完分页，以实际 service_id、operations[].endpoint_id 和 revision 构建 set_agent_operations 的完整选择；不要把调用工具的 operation_id 当成权限 endpoint_id。按当前 schema 收紧到岗位操作，再回读所有页核对没有多余操作。技能和依赖不会带来服务授权。
每次配置后 get_agent_skills(skill_id=已知GUID) 逐个核对 pin/effective/provenance 和 revision；列员工、回读操作白名单、渠道映射。安装失败就停在该员工，不一边报完成一边建下一位。
message_subagent 只返回 started/busy/pool_full，不是工作结果。发送后用 wait_for_subagents 等本次 assignment 的结果，或结束本轮等平台完成事件；busy/pool_full 不当作已执行，也不重复派同一任务。取得真实结果并回读后才让客户验收；未通过不创建日程。create_schedule 没有 paused 字段，不能靠“创建即暂停”防首跑；只有成果已通过、时区与下一次执行时间获确认后才调用。工具返回后回读 list_schedules（所有 next_cursor），核对 agent、instruction、时区、schedule、启用状态与下一次执行。客户只要手动使用时不建日程。
失败最多修复两次，仍失败停下给客户一个明确下一步。“这一步还没完成，请打开这个链接重新授权”即可，不输出内部故障、其他客户或版本号。所有完成状态以回读证据为准。
