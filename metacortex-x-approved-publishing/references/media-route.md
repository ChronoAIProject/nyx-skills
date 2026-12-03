# NyxID 托管沙箱配图：唯一执行路线

工作室调用平台托管 chrono-sandbox，在沙箱内经商户自己的 NyxID 图片、视觉和 X 媒体连接完成生成、图片检查和 multipart 上传。像素和大体积 base64 留在沙箱中，短小真实回执写回客户 Sheets。所有内容必须配图；缺图、检查不明或上传失败都不发，不转纯文字。

## 当前阻塞与上岗条件

当前状态 blocked-platform-bug: NyxID#3104。只有 #3104 的连通性修复已经上线，并完成下面的真实验收才能 ready；issue 关闭、dev 合入、健康检查成功或离线测试都不能单独解除阻塞。不得用其他执行路线绕过。

1. 核对已发布 OpenAPI；经 NyxID 的实际 chrono-sandbox execute 返回 success=true、output.exit_code=0 和预期结果。
2. 核验真实执行身份、商户图片/视觉/X媒体/Google连接和沙箱内受信凭据桥；无凭据外泄、无跨商户调用，现有授权未扩大。
3. 用本公司的真实稿件生成一张图片，核对尺寸、完整字节、SHA-256、图文一致、许可素材和真实 OCR/视觉结论。
4. 在沙箱内经 NyxID 上传到与发布员相同的 X 账号，处理完成且媒体有效期足够；媒体回执写回 Sheets 并重读核对。
5. 独立审稿通过，首份文图由老板接受；发布员真实发一条带该媒体的帖子，读取实际帖子核对账号、正文、媒体与链接。记录真实执行标识和结果，不用占位帖。

## 固定 v0.78 的工具与身份边界

NyxID 898fdf24 的 backend/specs/catalog/chrono-sandbox.openapi.json 提供 execute_handler（POST /execute）。用已连接服务解析出的完整 chrono-sandbox__execute_handler 经 nyx__call_tool 调用；参数 language=python、script=已审固定脚本、dependencies=实际需要的已审依赖、network_enabled=true、timeout_secs 按真实上限。env 只放 CONTENT_JOB 等业务输入，不放 token。成功需同时核验 success、output.exit_code、stdout 结构和 diagnostic_id。超时不重复付费生成；先用 job_id 查已有回执。同一工作入口串行，overlap=skip。

NyxID 的 proxy.rs:5622–5646 会把 X-NyxID-Delegation-Token 注入下游服务；identity_service.rs:18–37 继承调用者限制。这不是向 Python 进程自动注入环境变量的保证，不能编造 NYXID_TOKEN 或声称脚本天然可访问所有连接。898fdf24 会拒绝 guest 或携带 assistant_operation_scopes 的调用者使用注入委托令牌的服务。先在真实身份验证可用的受信桥和连接限制；不能为绕过拒绝清空 operations、复制老板主 token 或把密钥写入 script/env/Role/工作单/日志。没有桥或权限不兼容仍保持阻塞，内部记录原因，交平台核实。

CMA 是另一条环境/Agent 管理接口，898fdf24 的 nyxid__cma_guide、list_cma_resources 和 CMA Worker Guide 要求对应开关、grant 与资源身份；它不等同于 chrono-sandbox 的 execute，也不证明该 execute 脚本自动拥有 CMA 的凭据环境。本模板不创建 CMA 资源、不增加内容员工，不拿 CMA 绕过阻塞。

## 沙箱内图片与媒体操作

从已核验的运行配置取商户图片连接代理和受支持 model/size，POST /images/generations（不重复 /v1），n=1。平台托管图片服务或商户 OpenAI images 均须真实授权、模型和预算可用；只用 NyxID 代理，不直连供应商密钥。解码 data[0].b64_json，检查完整 PNG/尺寸/大小/hash；OCR 和视觉须真实检查 pixels，不能凭提示词或 null 判通过。公司事实、素材与预算来自客户资料，不搬参考公司配置。

上传也在同一沙箱执行：GET /users/me 核对 account_id；POST /media/upload/initialize {media_type:image/png,total_bytes,media_category:tweet_image} → POST /media/upload/{id}/append（multipart，media 文件、segment_index=0）→ POST /media/upload/{id}/finalize。multipart 由沙箱内 HTTP 客户端编码，经 NyxID 商户媒体连接代理发出，不走不支持 multipart 的 MCP 编码器。原生 api-twitter catalog 缺媒体操作；不能因此伪造已存在的媒体工具或自动新增连接。需要在实际商户连接上验证代理路径、media.write 和许可端点；做不到保持阻塞。

pending 只允许轮询真实状态，不重新 initialize；failed、不明、缺 expires_after_secs 或有效期不足10分钟均不能交发布。重传只读取已审同 hash 原图，不重画已审图片；图变则新轮重审。成图及预览留在客户授权的 Drive/沙箱可持久资源，asset 必须可再读且有保留期，不把临时 /workspace 路径当永久资产。不能持久化时保持未完成。

## 记录、检查与重试

image-request 在生成前绑定 job_id、work_id、revision、draft_event 和 job_digest；沙箱运行前后由工作室重读工作单/控制，已改稿、取消、已发或暂停就丢弃旧结果。沙箱只执行工作室机械部分，不写审稿或发帖事件。工作室用自己的 Google 调用追加媒体回执（执行标识/diagnostic_id、asset、hash、OCR、视觉、账号、media_id、有效期），重读核对后追加 image 事件交审稿。若受信桥支持沙箱内写 Sheets，也只追加本表媒体回执并由工作室核对，不让沙箱冒充其他员工。

重试先按 job_id/hash 查真实结果；不明不盲目重复付费。同字节重传不改稿件轮次，但媒体账号与有效期重新核对。发布员只消费真实同轮回执，无图不发；平台问题恢复后先做一次完整真实验收再启用日常。references/content_media.py 是沙箱内的可测传输核心，受信授权 transport 由运行时提供，不是已部署的凭据桥，也不声称本轮已实跑。

## 彩排分支

明确run_mode=rehearsal时优先references/rehearsal.md：不调用沙箱/图片/媒体上传，核对固定占位图hash后写标记回执；不伪造media_id、OCR通过或有效期。彩排通过不能解除正式阻塞。

1.9 输入绑定：job_digest 仅是兼容传输字段，填写手已存的 content_fingerprint 加本次 image_event_id 引用，不是 SHA；text_sha/sources_sha 不再必填，也不让模型计算。工作室把真实回执与完整 input_snapshot 写表，后续岗位只复制比对。图片字节和已审脚本的 SHA 由程序计算。
