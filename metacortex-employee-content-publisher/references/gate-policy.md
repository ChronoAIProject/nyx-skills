## 当前状态路由与受阻留证

full：requested→scout，signal→planner，brief/revise→writer，drafted→studio，checked→fact-review，fact-checked→voice-review，reviewed/ready-auto/awaiting-approval→publisher；lite：brief/revise→writer，drafted→studio，checked→reviewer，reviewed/ready-auto/awaiting-approval→publisher。ledger对实际终态/异常结论对账。

以E列state决定下一岗；G/H仅是上一位认领者。I/J为空或租约到期，G/H=studio不妨碍checked交给reviewer/fact-review；不要求G/H等于自己，也不以已作废旧事件替代当前状态。根skill、Role与日程instruction都必须携带本岗实际路由（content_gate.py从ROUTES生成），无需先读references才能知道“轮到谁”。

当前状态轮到本岗，却因班次映射、本人ID、slot/Doc、轮次、有效认领、控制/时间、引用或其他门禁无法处理：必须追加并读回ContentEvents一条stage=failed的blocked结论，记录实际reason、work_id、当前revision/state_version、本人真实actor_id和班次，供日报与NyxBot查询；不改其他岗位的认领/状态，不凭猜测退稿。读取不全或没有事件写权限，当前运行明确报未能记原因，不得静默或报成功。同一班次/状态序号/原因去重。真正非本岗状态、非本班请求、没有到期工作才是空班，不写等待事件。详细门禁抛错或返回未处理也适用。
