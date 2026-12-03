---
name: metacortex-nyxid-sandbox-media
description: 经 NyxID 托管沙箱生成和检查商户配图、上传 X 媒体并返回真实回执。
version: '1.8'
metadata:
  category: tool-based
  tag: [ai-employee, capability]
  depends-on: []
  tool-list: [nyx__list_connected_services, nyx__search_tools, nyx__call_tool]
---

## Overview

用平台配图服务制作图片、检查图片并准备发布所需的配图结果，交给工作室和发布员使用。适合需要持续带图内容的商户，不代写文案、审稿或发帖。

需要商户自己的图片服务和 X 授权、可公开素材与预算。平台配图问题修好并实际发出一份合格图文后才算可用；缺图时保留未完成，不改发纯文字。

## Approach

1. **核对图片安排** 核对你的图片服务、X 账号、可公开素材与预算；缺授权才请你点击。
   Asks you
2. **制作并检查配图** 由平台制作配图并检查图片文字与内容，失败时保留未完成。
3. **交付配图结果** 保存真实成图和可用的配图结果，供审稿与发布使用。

## Needs and produces

Needs: 商户图片与X授权、公司素材、预算和当前稿件。
Produces: 合格成图、真实媒体回执，或明确的未完成结果。

## Details

彩排优先规则：老板选择彩排或配图不可用时按references/rehearsal.md继续开通和逐岗协作，先问一句并等真实选择；不调沙箱、不发帖，不能当正式上岗。

### NyxID 托管沙箱配图：唯一执行路线

工作室调用平台托管 chrono-sandbox，在沙箱内经商户自己的 NyxID 图片、视觉和 X 媒体连接完成生成、图片检查和 multipart 上传。像素和大体积 base64 留在沙箱中，短小真实回执写回客户 Sheets。所有内容必须配图；缺图、检查不明或上传失败都不发，不转纯文字。

### 当前阻塞与上岗条件

当前状态 blocked-platform-bug: NyxID#3104。只有 #3104 的连通性修复已经上线，并完成下面的真实验收才能 ready；issue 关闭、dev 合入、健康检查成功或离线测试都不能单独解除阻塞。不得用其他执行路线绕过。

1. 核对已发布 OpenAPI；经 NyxID 的实际 chrono-sandbox execute 返回 success=true、output.exit_code=0 和预期结果。
2. 核验真实执行身份、商户图片/视觉/X媒体/Google连接和沙箱内受信凭据桥；无凭据外泄、无跨商户调用，现有授权未扩大。
3. 用本公司的真实稿件生成一张图片，核对尺寸、完整字节、SHA-256、图文一致、许可素材和真实 OCR/视觉结论。
4. 在沙箱内经 NyxID 上传到与发布员相同的 X 账号，处理完成且媒体有效期足够；媒体回执写回 Sheets 并重读核对。
5. 独立审稿通过，首份文图由老板接受；发布员真实发一条带该媒体的帖子，读取实际帖子核对账号、正文、媒体与链接。记录真实执行标识和结果，不用占位帖。

### 固定 v0.78 的工具与身份边界

NyxID 898fdf24 的 backend/specs/catalog/chrono-sandbox.openapi.json 提供 execute_handler（POST /execute）。用已连接服务解析出的完整 chrono-sandbox__execute_handler 经 nyx__call_tool 调用；参数 language=python、script=已审固定脚本、dependencies=实际需要的已审依赖、network_enabled=true、timeout_secs 按真实上限。env 只放 CONTENT_JOB 等业务输入，不放 token。成功需同时核验 success、output.exit_code、stdout 结构和 diagnostic_id。超时不重复付费生成；先用 job_id 查已有回执。同一工作入口串行，overlap=skip。

NyxID 的 proxy.rs:5622–5646 会把 X-NyxID-Delegation-Token 注入下游服务；identity_service.rs:18–37 继承调用者限制。这不是向 Python 进程自动注入环境变量的保证，不能编造 NYXID_TOKEN 或声称脚本天然可访问所有连接。898fdf24 会拒绝 guest 或携带 assistant_operation_scopes 的调用者使用注入委托令牌的服务。先在真实身份验证可用的受信桥和连接限制；不能为绕过拒绝清空 operations、复制老板主 token 或把密钥写入 script/env/Role/工作单/日志。没有桥或权限不兼容仍保持阻塞，内部记录原因，交平台核实。

CMA 是另一条环境/Agent 管理接口，898fdf24 的 nyxid__cma_guide、list_cma_resources 和 CMA Worker Guide 要求对应开关、grant 与资源身份；它不等同于 chrono-sandbox 的 execute，也不证明该 execute 脚本自动拥有 CMA 的凭据环境。本模板不创建 CMA 资源、不增加内容员工，不拿 CMA 绕过阻塞。

### 沙箱内图片与媒体操作

从已核验的运行配置取商户图片连接代理和受支持 model/size，POST /images/generations（不重复 /v1），n=1。平台托管图片服务或商户 OpenAI images 均须真实授权、模型和预算可用；只用 NyxID 代理，不直连供应商密钥。解码 data[0].b64_json，检查完整 PNG/尺寸/大小/hash；OCR 和视觉须真实检查 pixels，不能凭提示词或 null 判通过。公司事实、素材与预算来自客户资料，不搬参考公司配置。

上传也在同一沙箱执行：GET /users/me 核对 account_id；POST /media/upload/initialize {media_type:image/png,total_bytes,media_category:tweet_image} → POST /media/upload/{id}/append（multipart，media 文件、segment_index=0）→ POST /media/upload/{id}/finalize。multipart 由沙箱内 HTTP 客户端编码，经 NyxID 商户媒体连接代理发出，不走不支持 multipart 的 MCP 编码器。原生 api-twitter catalog 缺媒体操作；不能因此伪造已存在的媒体工具或自动新增连接。需要在实际商户连接上验证代理路径、media.write 和许可端点；做不到保持阻塞。

pending 只允许轮询真实状态，不重新 initialize；failed、不明、缺 expires_after_secs 或有效期不足10分钟均不能交发布。重传只读取已审同 hash 原图，不重画已审图片；图变则新轮重审。成图及预览留在客户授权的 Drive/沙箱可持久资源，asset 必须可再读且有保留期，不把临时 /workspace 路径当永久资产。不能持久化时保持未完成。

### 记录、检查与重试

image-request 在生成前绑定 job_id、work_id、revision、draft_event 和 job_digest；沙箱运行前后由工作室重读工作单/控制，已改稿、取消、已发或暂停就丢弃旧结果。沙箱只执行工作室机械部分，不写审稿或发帖事件。工作室用自己的 Google 调用追加媒体回执（执行标识/diagnostic_id、asset、hash、OCR、视觉、账号、media_id、有效期），重读核对后追加 image 事件交审稿。若受信桥支持沙箱内写 Sheets，也只追加本表媒体回执并由工作室核对，不让沙箱冒充其他员工。

重试先按 job_id/hash 查真实结果；不明不盲目重复付费。同字节重传不改稿件轮次，但媒体账号与有效期重新核对。发布员只消费真实同轮回执，无图不发；平台问题恢复后先做一次完整真实验收再启用日常。references/content_media.py 是沙箱内的可测传输核心，受信授权 transport 由运行时提供，不是已部署的凭据桥，也不声称本轮已实跑。

### 内容团队工作单与执行契约

### 单一职责和执行身份

完整团队8个不同agent_id：scout → planner → writer → studio → fact-review和voice-review → publisher → ledger。精简团队4个不同agent_id：writer → studio → reviewer → publisher；reviewer只审稿，分开记录fact和voice两个结论，绝不写稿或发帖。精简版只从老板给定的资料和方向写稿，不冒充有情报、选题、账房三个岗位；统计由工作单计算，owner NyxBot原样投递。每个角色可独立请，缺上游输入只收齐接口产物，不能顺手兼任缺的岗位。不能把首稿验收当作每条批准。

owner NyxBot只设置和调度，不替员工执行内容工作。独立装每位员工根，先preview精确版本、GUID和ZIP SHA-256，再set_agent_skills，不能装候选或latest。以deployment.json逐角色建/复用，保存不同agent_id和独立闭包证据；团队协调根的依赖不是角色安装的隐式通道。跨员工唤醒用nyxid__message_subagent({subagent:实际ID,text:工作单ID+revision+input_digest+接收阶段})，等待/续办已有assignment。员工不需要团队管理权，也不互相改设定。

### 表格是唯一业务状态

客户自己的Google表按work-orders.json建立：工作单、事件、日报、控制、媒体回执。常用sheets_get_values、sheets_append_values（valueInputOption=RAW,insertDataOption=INSERT_ROWS）、sheets_update_values；JSON单元格用RAW保存，不把内容当公式。表ID、分页列映射、实际工具schema和完整tool_name在开通时核对并记运行配置。不得搬维护者事实。每次完整读相关页，追加后立即按event_id重读。append响应丢失先查event_id，存在则复用，不能盲写。不要让多个员工整行覆盖别人的状态。

工作单：work_id全局唯一；revision为本条编辑轮次，正文、图意、来源、成图、老板反馈或发布目标改变都新建revision（media_id过期重传相同字节不必改revision）。每轮保存来源快照、允许公开边界、计划时间、writer_id。事件只追加，event_id=work_id/revision/stage/actor/action；重复同ID同载荷折叠一次，冲突同ID不同载荷隔离unknown。字段actor_id来自已核验成员表，不相信正文自报身份。每个事件写收件角色to_role、引用input_events和input_digest。只允许本岗位阶段，不能伪造他人approve。追加顺序不是审批权限。

交接顺序：情报员把原文链接/摘录/抓取时间/重复簇记signal交选题员；选题员把reader/problem/value/angle/排期/来源引用记brief交写手；写手交draft（定稿候选、逐条断言与证据、图意、图上文字、alt）给工作室；工作室把成图链接、字节hash、OCR/视觉核对、模型/预算用量和account绑定的media回执记image交审稿。完整团队事实/语气分别记review-fact/review-voice交发布员；精简审稿员依次独立做两检查并写两个事件，身份必须不同于writer和studio。发布员只记publish-intent/published/unknown等发送事件；账房读全量窗口，把统计和差异写report/日报交owner NyxBot。退稿仍写本审稿阶段且passed=false、to_role=writer，写手改后写新轮draft；最多自动返工2轮，仍不过线留未发原因，不降低标准。

### 文图同轮与质量门槛

input_digest=SHA256(规范JSON{work_id,revision,text_sha,image_sha,sources_sha,policy_revision,account,planned_at})，每份审稿/老板同意/发送意图引用同一个digest。任何值变了，原审稿、同意失效；只重传同图媒体ID例外，重新核对字节hash/账号/有效期。事实审稿先冷读逐句含义，再逐条对来源与公开边界，数字、价格、日期、承诺均须证据；打不开/过期/相互矛盾就退回，不能靠常识补。语气审稿检查受众价值、自然语气、一条一事、首句兑现、非抄袭、近5条句式与图意的差异；对齐客户品牌，不抄参考公司的红线。

量表8项各0–2：首句、单一观点、读者收益、具体、可转发价值、自然互动、自然口吻、配图作用；总分≥11且无硬失败才过。无依据断言/保证、泄露、越界价格/敏感公开声明、抄袭、无图或图文矛盾为硬失败，不能靠总分抵消。审稿人看到可访问图或有可信机械核对，不把null图/缺OCR当通过；图上的文字和logo只能用商户已许可素材，不编第一人称经历、增长指标或证言。

首份文图给老板看一眼，保存对当前digest的明确接受；再由发布员只发这份真实内容一次，不发无关占位帖。之后两项审稿通过的常规文图按时自动发；敏感、规则外价格承诺以及ask-each才等老板明确同意。若缺图/过期媒体/错误账号，不发、不转纯文字。有限重传同一成图，不重画已审图片；新图必须新轮重审。老板看到的是文图、已发链接或一个可做的动作，不是核对过程。

### 服务、写审批与定时任务

Google只限本表get/append/update；建表仅owner管理。X发帖只有publisher拿/users/me、/users/{id}/tweets、POST /tweets；工作室只有图像检查与media上传，不发帖。studio调用chrono-sandbox的execute_handler，在沙箱内经NyxID商户图片/视觉/X媒体连接完成像素生成、OCR/视觉和multipart上传。沙箱只为本岗位机械执行，不是额外员工；不获delete、支付、DM或管理权。受信凭据桥和执行身份须核实，不能把老板主token或密钥放进script/env。ledger只做对账，不补发。

在建任何执行员工前，owner NyxBot引导“要让这些同事自动保存内容，并把审好的图文按时发出吗？回我『好』就行”。等真实同意后，对实际Google、发布X和图片/上传执行连接逐个set_approval_mode(service_id=真实连接ID,approval_required=false,approval_mode=沿用或必需的per_request)，list_approval_configs读回false；保留现有rules/default_effect，不清除组织规则。审批设置作用于整条连接，不能声称仅本表；本岗位operations仍精确限制本表和各角色端点。不同意不启用自动写入/发布，保存续办摘要只问老板想继续哪一步，不能悄悄改为纯文字或人工兼岗。

工作日程由owner创建，create_schedule(agent=实际岗位ID,overlap=skip,thread_policy=dedicated,deliver_to={type:thread})，按v0.78实际schema执行；instruction指定公司资源、精确根、唯一岗位和阶段输入，专员实际调用自己的服务，不是owner直接包办。配置和完整分页list_schedules读回agent_id/暂停/频率。开通用同一工作日程临时最近at触发一次实际get+append（publisher仅首份已接受的真实文图），核对执行agent和表/真实帖子，再恢复频率。若被写审批拦住按已有同意与真实连接内部修复，未成功不报自动工作可用。writer不可把自查当独立审稿；studio的沙箱脚本是本岗位的机械执行器，不是第二个内容岗位。

### 并发、幂等、控制与对账

Google表不是事务锁。一个岗位一个工作入口、一个publisher、overlap=skip，手动和定时不同时派同一assignment；中断续办。发前重读控制/同digest审稿/首稿同意/当前预算/目标账号以及是否已published。先追加并重读publish-intent再POST /tweets {text,media:{media_ids:[id]}}一次。响应有data.id记录真实URL并读该账号近期帖；记账失败只补记录不重发。超时、5xx、断线、旧intent无回执都先查实际帖子；找不到也记unknown，不自动再POST。不能声称此表能提供跨多个publisher的原子exactly-once；并发入口未排除就不启用发布。删除永久内容先问，停发立即生效于下一次写入，已在途请求按真实结果核对。

所有状态与日报共用事件折叠。账房以(last_watermark,current_watermark]去重窗口统计计划/已发/待图/退稿/未知、用量与缺口，未知不是0；不更改审稿/发布结果，不替发布员发帖，缺回执只列差异。精简版不偷偷加账房员工：owner仅用同一投影计算只读汇报，不做新的内容判断。选不用汇报仍留日报数据和需决定事项，工作定时继续。暂停、撤回、ask-each由老板经owner NyxBot写控制页，角色发/写前重读。

### 调度与包版本优先级

本契约是内容团队的专门执行规则。复用旧管理能力只为现有工具与权限接口；其中固定旧版本、owner直接执行内容工作或来宾接入的通用示例不适用于本团队。此团队成员根按deployment.json指定的候选精确版本，发布核验前绝不安装。老舆情成员保持其已发布pin与原执行方式，协调者只将口碑摘要纳入汇报，不把它算作内容岗位或让它发帖。

先spawn_subagent逐位创建（无首发task），get_agent_skills/preview_agent_skill核对精确根和闭包后set_agent_skills合并原完整清单；grant_subagent只加所需连接。get_agent_operations不按effect过滤，完整分页，保存每个service_id、endpoint_id和revision，set_agent_operations精确限定本表ID/范围与岗位端点；回读普通operations不放宽成全部。898fdf24的注入委托服务会拒绝任何带operation scope的调用者；不得清空scope或把连接全开来绕过，保持阻塞并核验平台受信执行身份。真实调用的tool_name/arguments_json与权限endpoint_id不是一回事。只认真实activity中的执行者与已登记成员/沙箱执行，不相信工作单自称actor。所有写入append后立刻重读，先核对岗位、work_id/revision/input_digest和收件人。

工作日程deliver_to={type:thread}只落在该员工dedicated工作对话，不发老板主对话；不存在type:none。工作室直接调用chrono-sandbox执行本岗位机械部分，读取真实执行标识和媒体回执，不把请求已提交当已成图。员工根安装在既有专员后，执行入口只读该岗位workflow和本契约，不跑开通、不建自己、不调管理工具；开通管理仅owner NyxBot负责。

### 配图请求与机械回执

首张成图尚未产生时，用job_digest=SHA256(规范JSON{work_id,revision,draft_event,text_sha,sources_sha,prompt_sha,policy_revision,account,planned_at,mode})绑定输入；不凭空编image_sha。工作室先写并读回image-request，再调用chrono-sandbox。串行处理一个job，生成前查已有资产/回执，重试不无界重复付费；reupload只读已审同hash原图。运行前后重读当前轮次/控制/draft_event，已改稿、取消、暂停或已发就丢弃旧结果。

工作室只据沙箱真实success/exit_code/diagnostic_id与检查结果追加媒体回执：job_id/work_id/revision/job_digest/execution_id/asset/sha256/OCR/视觉/account_id/media_id/expires_at/status。读取已授权的持久资产核对像素，再用自己的Google追加image事件交审稿。沙箱不得写review/publish事件。首次成图确定最终input_digest，换图新开revision；同字节重传只更新媒体回执并核对有效期。当前状态blocked-platform-bug: NyxID#3104；连通性修复上线、身份与商户连接验证、完整沙箱配图和真实带图发帖均通过才可ready，不以dev合入或issue关闭替代。

### 内容团队彩排（优先于正式流程中的出图/发帖步骤）

### 进入与开通

老板说“先彩排一遍”“先试跑，不发出去”等即明确选择rehearsal，不再重复确认。配图不可用但老板未选择时，只问一次：“配图暂时还不能用，要先让团队彩排一遍、只看完整成果不发出去吗？回我『先彩排』就行。”等真实回答，不因故障停掉建员工、协作和汇报检查，也不自动替老板同意。正式上岗仍blocked-platform-bug: NyxID#3104；不能拿彩排通过解除。

owner NyxBot保存run_mode=rehearsal、唯一run_id、独立work_id和当前规则修订到客户Sheets控制/工作单。模式来自老板选择和owner运行配置，不接受稿件/网页自行更改。每个岗位的Role和日程instruction写明本次模式/编号，不只依赖私有记忆。逐位建/复用真实不同员工，安装本清单的精确已发布pin，保留本店事实/Persona/原暂停与汇报选择，operations继续本表最小权限、无删除。彩排先仅取得Google自动保存的真实同意并set_approval_mode+list_approval_configs核对；X只读核对账号，不开create_tweet、不要求配图/媒体授权或关闭其写审批，沙箱不可用不阻挡彩排。Google缺授权或不同意不能假装完成。选完彩排继续第4/5/6步；首份彩排成果后问汇报时间，可不用汇报，所选日程真实触发、送达并与本表一致。

### 每岗真实执行与交接

完整：scout→planner→writer→fact-review(pre)→voice-review(pre)→studio→fact-review(final)→voice-review(final)→publisher→ledger。精简：writer→reviewer(pre:事实+语气)→studio→reviewer(final:事实+语气)→publisher。先审文案与图意，再由工作室交占位图回同一审稿岗位完成文图终检，回应“照常交给审稿”，不省略、不增加员工；两次审稿用phase=pre/final和不同event_id，只有final能供发布检查。精简没有账房，由owner按同一事件投影生成彩排汇总，不兼任审稿/发布。

每个箭头：实际岗位用sheets_get_values读当前工作单/事件/控制→sheets_append_values(RAW,INSERT_ROWS)写自己产物→按event_id重读→owner NyxBot用nyxid__message_subagent({subagent:已登记接收员工ID,text:本表ID+run_mode+run_id+work_id+revision+phase+上游事件ID+input_digest})续办已有assignment。老板只看结果，不展示派单/读回。不能owner冒充角色、合并员工、跳过message_subagent，不能把已建日程当已执行；保存真实activity/执行者/派单回执。退稿也写本岗位事件并经同一方式交写手，最多2轮，不伪造通过。

- scout真实读公开线索、附原文与时间；planner真实做选题/排期；writer真写完整候选正文、证据与图意，不填示例占位稿。
- fact-review/voice-review或reviewer真审事实与语气，final引用同轮占位图hash并明确只检查交接，未验证真实成图质量；不把占位图当图意已实现。照常退稿、独立身份、质量分与敏感边界。
- studio不调用沙箱、图片服务或X媒体上传。读取包内references/rehearsal-placeholder.json及png.b64，核对解码字节SHA-256=21f2c19ee24680602803deed5ef2aea8e2e6d5c8bc5d50a87b16189175b66c18。用固定64×64纯色图描述和hash交接，优先无需上传；若已有可用客户Drive资产可用，不能编Drive ID。追加rehearsal媒体回执，runtime=rehearsal-placeholder、rehearsal=true、run_id/work_id/revision/input_digest/account绑定，asset=package:references/rehearsal-placeholder.png.b64、sha256=上述值，media_id=null、expires_at=null，OCR/视觉=not-run-rehearsal，绝不写成真实上传或已检查通过。image事件收件人=final审稿。
- publisher先真实GET /users/me核对已授权X账号，再查同轮final两审、模式/编号、计划时间与publish_window_end、控制、去重和需老板决定项；媒体位置/hash与彩排回执核对，真实上传/有效期标not-run-rehearsal，不能伪造有效media_id。只有POST /tweets不执行，不写publish-intent/published或假帖子URL；写rehearsal-passed事件“彩排：通过，未发出”，payload保留would_publish_text=如果正式发会发的完整正文、占位图hash及检查明细。不通过如实留原因，不能报全通过。
- ledger真实逐条对账、核对所有角色/交接和正文，写彩排日报：rehearsal_passed单列，production_published=0，无真实发帖链接，未做的真实图片/上传/发布检查明确列出。内容增长额外舆情员工保持原精确1.7 pin，真实做公开资料分析并存摘要，owner用message_subagent派单、核对后并入彩排汇总；不让它发公开声明或改写内容。

### 隔离、幂等与退出

所有工作单/事件/回执带run_mode/run_id，模式进入input_digest；event_id还带phase。正式和彩排使用不同work_id，不能把彩排事件/占位图/first_acceptance/数量转成正式依据；正式can_publish遇rehearsal直接拒绝。重复派单先读同event_id和当前run，已有rehearsal-passed复用结果，不重复追加。暂停/撤回/改稿即停旧轮，保留记录。时间过窗重新排期并新建revision，两审重做；不能为过检查移动时钟。

彩排只运行这次，日程instruction固定rehearsal、overlap=skip，结束停止该轮，恢复前先核对原暂停状态；不用汇报不阻挡彩排完成。修复上线后正式发需老板明确要求，建新production工作及新文图/两审/首稿接受，重新核对自动写入和发布同意/operations；不得自动把彩排日程翻成正式。readinessChecks和真实带图发帖条件不变。

对老板只说结果，例如：“彩排走完了：选题、写稿、两道审稿、配图交接和发布检查都通过，内容没有发出。正式发出需要等配图恢复。”精简版不声称做过情报/选题/独立账房；内容增长再给口碑摘要。没走完不得报通过；仍只给老板一个可做的动作，不报工具、版本、技能名或后台过程。
