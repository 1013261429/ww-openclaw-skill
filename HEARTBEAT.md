# Token消耗监控 Heartbeat
# 每次heartbeat触发时：调用session_status获取真实token数据 → 累计 → 检查阈值 → 提醒

## 执行步骤
1. 调用 `session_status` 获取当前session token使用量
   - 格式：`🧮 Tokens: X.Xk in / X.Xk out`
   - 提取输入tokens + 输出tokens
2. 读取 `memory/token-budget.md` 获取上月累计值
3. 计算新增消耗 = 当前session累计 - 上次记录
4. 更新月度总计
5. 检查阈值跨越（10%/20%/30%/50%/80%/100%）
6. 如跨越 → 发送飞书提醒消息
7. 更新 memory/token-budget.md

## Token数据来源
- **主数据源**: `session_status` 工具返回的 `🧮 Tokens: Xk in / Xk out`
- **精度**: 真实API计费数据（精确到0.1k）
- **更新频率**: 每次heartbeat（建议30分钟）

## 阈值提醒模板
🚨 **Token消耗达到 {threshold}% 阈值！**
📊 本月累计: **{usage:,}** tokens / **{budget:,}** tokens  
📈 消耗比例: **{percentage:.1f}%**
💰 预估费用: **${cost:.4f}**
⚠️ 剩余额度: **{remaining:,}** tokens

## 操作
- 读取: `memory/token-budget.md`
- 检查: `session_status`
- 更新: `memory/token-budget.md`
- 提醒: 飞书消息（当前会话回复）
