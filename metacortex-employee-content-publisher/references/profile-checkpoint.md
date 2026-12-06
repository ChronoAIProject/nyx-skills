# 内容团队的设定写入凭据（v0.78 / 898fdf24）

本文件是完整、精简、增长和兼容入口的唯一Role/Persona核对规则，优先于通用employee-upgrade的完整名单要求。创建/更新时核对本次写入返回；彩排前只核对checkpoint、精确skill pin、完整授权证明的snapshot/revision和员工日程。list_subagents名单截断、缺少Role/Persona全文不是失败门禁，不让老板回“更新”来重复这个读取。

## 创建或更新时

1. 按岗位employee.md渲染完整description（Role，≤2048字符）和persona（Persona，≤2000字符），替换当前商户事实；校验文本完整且无占位。每次写同时传两项。新建用spawn_subagent，services=[]、account_read=false、不传task；升级用update_subagent(subagent=真实ID,description=渲染全文,persona=渲染全文)，不改姓名、model等其他字段。
2. 完整读取这次工具返回的真实分片（仅有真实ref才用read_tool_result），每片一次。核对成功、无error/isError/拒绝/不确定结果、真实员工ID；创建还核对name、services=[]、account_read=false及task.status=idle；更新核对id与persona回显。返回有description/persona就逐字与平台规范化后的提交值比对（trim；persona的三个双引号变一个），不一致停止本岗，不报成功。
3. 线上spawn不回传description/persona，update不回传description。保存实际提交全文、真实成功返回、员工ID、工具名、平台版本、哪些字段实际回显、目标根pin与技能revision至owner现有build/upgrade checkpoint，保存后读回确认。核对结论明确为“提交全文已由成功写入确认”，不能记成“从名单全文读回”。content_profiles.py离线验证这个证据结构。只保存解码后证据，不存过期ref，不写员工业务Doc/表。
4. 结果丢失、不确定、拒绝或字段矛盾照常保留断点并停止。已取得真实创建ID先保存，后续修复用该ID；不重复spawn。确定的成功写入保存后复用；升级确需新设定时写入目标全文并保存新凭据。重试从失败岗续做，成功岗不重复写。

## 保存就绪checkpoint

每个真实员工必须有上述写入凭据，绑定当前团队/资源映射、目标根精确pin和技能revision；operations仍需完整分页逐项核对全部12槽、端点及输入限制，常规日程仍需真实读回。校验并保存到同一份就绪checkpoint。通用的profiles_verified=true或“已经写过”不足以构成证据；不能猜ID、补造返回值或只存提交值。已有旧checkpoint缺写入凭据时，在第一阶段用当前模板完整更新一次并保存，不能在彩排阶段补写设定。

## 彩排前

读取已保存的checkpoint并核对成员/资源/目标pin绑定；get_agent_skills(agent,skill_id)限定读取精确pin与revision；get_agent_operations(limit=1)核已完整验证的snapshot与revision；完整list_schedules核员工常规日程，随后清理和建两轮at。这里不读Role/Persona全文、不调用不存在的get_agent、不重试截断名单；read_subagent只是聊天记录。所有可读门禁通过即按one-shot-shifts安排，结束只回“彩排已经安排好，团队会接着做，结果会写进日报”。真正的pin、授权、日程或checkpoint变化仍按phases.md拦住。

开通全部可用门禁通过后，固定只回“团队已经就绪，回我「彩排」就开始”，立即结束。不能附“待复核”“职责/语气还无法核对”“名单截断”等过程说明，也不能让老板为平台读不全文反复更新。

## 平台能力与局限

898fdf24的原生工具表没有nyxid__get_agent/get_subagent；read_subagent只读聊天；list_subagents无单ID过滤，通用输出可能截断。GET /api/v1/assistant/nyxagent/agents/{id}是HTTP资料页接口，不等于聊天工具，也不能借维护者凭证。当前流程使用线上已有写入工具，不要求新连接。

写入成功凭据证明当时提交的设定已被平台接受，不能检测之后人工在Profile改动且没有同步checkpoint的设定；线上无完整单员工读取工具时，这是明确的能力局限。主动更新重新写入和保存凭据；skill pin、operations及日程变化照常用各自真实接口检查，不因本规则降低授权门禁。源码依据见仓库research/profile-readback-1.37.md。
