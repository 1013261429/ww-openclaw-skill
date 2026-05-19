# 发送说明

## 报告文件位置
`/root/.openclaw/workspace/TR_PartE_Urban_Delivery_Report_2020-2024.docx`

## 获取方式
1. 直接取服务器文件
2. 创建飞书在线文档
3. 分段发送文字版

## 飞书发送问题记录
- Agent无法直接读取Gateway层的飞书API Token
- sessions_send和MEDIA:方式均超时
- image工具不支持.docx格式

## 建议解决方案
- 配置Agent可直接访问飞书media发送工具
- 或允许Agent通过文件系统直接发送附件

*记录时间：2026-05-15*