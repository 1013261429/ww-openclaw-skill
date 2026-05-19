#!/usr/bin/env python3
"""
Token Budget Monitor for OpenClaw + Kimi
Tracks token consumption and alerts at 10% thresholds.
"""
import os
import re
import json
from datetime import datetime, timedelta
from pathlib import Path

# Config
BUDGET_FILE = "/root/.openclaw/workspace/memory/token-budget.md"
MONTHLY_BUDGET = 1_000_000  # 1M tokens
THRESHOLDS = [10, 20, 30, 50, 80, 100]
TOKENS_PER_MESSAGE_IN = 1200   # avg input tokens
TOKENS_PER_MESSAGE_OUT = 800   # avg output tokens
TOKENS_PER_TOOL_CALL = 500     # avg tool call overhead

def parse_budget_file():
    """Parse the budget tracking file"""
    data = {
        'monthly_budget': MONTHLY_BUDGET,
        'current_usage': 0,
        'last_notified_threshold': 0,
        'period_start': None,
        'records': []
    }
    
    if not os.path.exists(BUDGET_FILE):
        return data
    
    with open(BUDGET_FILE, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Parse current usage from table
    usage_match = re.search(r'\|[^|]*\|\s*(\d+)\s*\|', content)
    if usage_match:
        data['current_usage'] = int(usage_match.group(1))
    
    # Parse last notified threshold
    notified = re.findall(r'\|\s*(\d+)%\s*\|\s*[^|]*\|\s*✅', content)
    if notified:
        data['last_notified_threshold'] = max(int(x) for x in notified)
    
    # Parse budget
    budget_match = re.search(r'预算上限[^:]*:\s*([\d,]+)', content)
    if budget_match:
        data['monthly_budget'] = int(budget_match.group(1).replace(',', ''))
    
    return data

def get_session_stats():
    """Get current session statistics from OpenClaw"""
    # Try to read from session files or environment
    stats = {
        'message_count': 0,
        'tool_calls': 0,
        'estimated_tokens': 0
    }
    
    # Check if there's a session tracking file
    session_dir = Path("/root/.openclaw/sessions")
    if session_dir.exists():
        # Look for session files with usage data
        for f in session_dir.glob("*"):
            if f.is_file() and f.stat().st_size < 100000:  # avoid huge files
                try:
                    with open(f, 'r', encoding='utf-8') as fh:
                        content = fh.read()
                        # Look for token counts
                        tokens = re.findall(r'"tokens_used"\s*:\s*(\d+)', content)
                        if tokens:
                            stats['estimated_tokens'] = max(int(t) for t in tokens)
                            break
                except:
                    pass
    
    # If no direct token data, estimate from message count
    # This is a fallback - ideally OpenClaw provides real token counts
    return stats

def estimate_current_usage(previous_usage):
    """Estimate current token usage"""
    stats = get_session_stats()
    
    if stats['estimated_tokens'] > 0:
        return stats['estimated_tokens']
    
    # Fallback: estimate based on session activity
    # Count messages in workspace memory files
    memory_dir = Path("/root/.openclaw/workspace/memory")
    message_count = 0
    
    if memory_dir.exists():
        for f in memory_dir.glob("*.md"):
            try:
                with open(f, 'r', encoding='utf-8') as fh:
                    content = fh.read()
                    # Rough estimate: count lines as proxy for activity
                    message_count += len(content.split('\n')) // 20  # ~20 lines per message
            except:
                pass
    
    # Estimate tokens
    estimated = message_count * (TOKENS_PER_MESSAGE_IN + TOKENS_PER_MESSAGE_OUT)
    return max(previous_usage, estimated)

def check_thresholds(current_usage, budget, last_notified):
    """Check if any threshold should trigger"""
    percentage = (current_usage / budget) * 100
    triggered = []
    
    for threshold in THRESHOLDS:
        if percentage >= threshold and last_notified < threshold:
            triggered.append(threshold)
    
    return triggered, percentage

def update_budget_file(data, triggered_thresholds, percentage):
    """Update the budget tracking file"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    today = datetime.now().strftime("%Y-%m-%d")
    
    # Read existing content
    if os.path.exists(BUDGET_FILE):
        with open(BUDGET_FILE, 'r', encoding='utf-8') as f:
            content = f.read()
    else:
        content = ""
    
    # Add new usage record
    usage_line = f"| {today} | {data['current_usage']:,} | - | {percentage:.1f}% | Heartbeat check |\n"
    
    # Update threshold records
    for threshold in triggered_thresholds:
        # Mark as notified
        old_line = f"| {threshold}% | - | ❌ |"
        new_line = f"| {threshold}% | {now} | ✅ |"
        content = content.replace(old_line, new_line, 1)
    
    # Update current usage in the first table
    # Find and update the latest usage row
    lines = content.split('\n')
    updated = False
    for i, line in enumerate(lines):
        if line.startswith(f"| {today}") and "Heartbeat" not in line:
            lines[i] = usage_line.strip()
            updated = True
            break
    
    if not updated:
        # Insert after header
        for i, line in enumerate(lines):
            if '|------|-----------|---------|------|------|' in line:
                lines.insert(i + 1, usage_line.strip())
                break
    
    with open(BUDGET_FILE, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

def generate_alert_message(thresholds, percentage, current_usage, budget):
    """Generate alert message for Feishu"""
    messages = []
    for t in thresholds:
        messages.append(f"🚨 Token消耗达到 {t}% 阈值！")
    
    detail = f"""
📊 **Token使用监控提醒**

{chr(10).join(messages)}

• 当前使用量: **{current_usage:,}** tokens
• 月度预算: **{budget:,}** tokens  
• 消耗比例: **{percentage:.1f}%**
• 剩余额度: **{budget - current_usage:,}** tokens

⚠️ 请注意控制使用量，避免超额。
    """.strip()
    
    return detail

def main():
    print("🔍 Token Budget Monitor - Checking usage...")
    
    # Parse budget data
    data = parse_budget_file()
    budget = data['monthly_budget']
    previous_usage = data['current_usage']
    last_notified = data['last_notified_threshold']
    
    # Estimate current usage
    current_usage = estimate_current_usage(previous_usage)
    
    # Check if usage increased
    if current_usage <= previous_usage:
        print(f"✅ No new consumption detected (current: {current_usage:,})")
        return
    
    data['current_usage'] = current_usage
    
    # Check thresholds
    triggered, percentage = check_thresholds(current_usage, budget, last_notified)
    
    if triggered:
        print(f"⚠️  Threshold triggered: {triggered} (usage: {percentage:.1f}%)")
        
        # Generate alert
        alert = generate_alert_message(triggered, percentage, current_usage, budget)
        
        # Update budget file
        update_budget_file(data, triggered, percentage)
        
        # Print alert (will be sent to Feishu if configured)
        print("\n" + "="*50)
        print(alert)
        print("="*50)
        
        # Return alert for Feishu messaging
        return alert
    else:
        print(f"✅ Token usage: {current_usage:,} / {budget:,} ({percentage:.1f}%) - No threshold crossed")
        # Update file with current usage
        update_budget_file(data, [], percentage)
    
    return None

if __name__ == '__main__':
    result = main()
    if result:
        # Exit with alert message for OpenClaw to capture
        print(f"\nALERT_MESSAGE_START\n{result}\nALERT_MESSAGE_END")
