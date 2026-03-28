# 数据库详细结构参考

## 数据库列表

| 数据库名称 | 类型 | ID |
|-----------|------|-----|
| 收支流水 | data_source | 2fe44983-098d-801f-90c9-fccf204b5dca |
| 账户总览 | data_source | 2fe44983-098d-8043-8223-d03c28c2f0ae |
| 财务仪盘表 | data_source | 2fe44983-098d-806c-bdb4-cdd207dcae5f |
| 我的影库 | data_source | 2fe44983-098d-801f-8728-c7d0df6cb6c7 |
| 我的书架 | data_source | 2fe44983-098d-802c-a5fd-e8cd922b06e8 |
| 运动日志 | data_source | 2fe44983-098d-815e-a2d4-f92d20444e65 |
| 身体数据 | data_source | 2fe44983-098d-8171-9aa4-ec4a14b1729e |
| 灵感随手记 | data_source | 2fe44983-098d-80cb-8fad-f4d90d16e938 |

---

## 1. 身体数据

**ID:** `2fe44983-098d-8171-9aa4-ec4a14b1729e`

### 字段详情

| 字段名 | 类型 | 说明 |
|--------|------|------|
| 日期 | date | 记录日期 |
| 身高 | number | 单位：cm |
| 体重 | number | 单位：kg |
| 腰围 | number | 单位：cm |
| BMI | formula | 自动计算：体重(kg) / (身高(m))² |
| 体脂率 | number | 单位：% |
| 理想体重 | number | 目标体重 |
| 出生日期 | date | 用于计算年龄 |
| 年龄 | formula | 自动计算 |
| 性别 | select | 男 / 女 |
| 数据信息 | formula | 汇总显示 |

### API 创建示例

```json
{
  "parent": {"database_id": "2fe44983-098d-8171-9aa4-ec4a14b1729e"},
  "properties": {
    "日期": {"date": {"start": "2026-03-28"}},
    "体重": {"number": 52.3},
    "身高": {"number": 165},
    "腰围": {"number": 68},
    "体脂率": {"number": 22.5},
    "性别": {"select": {"name": "女"}}
  }
}
```

---

## 2. 收支流水

**ID:** `2fe44983-098d-801f-90c9-fccf204b5dca`

### 字段详情

| 字段名 | 类型 | 说明 |
|--------|------|------|
| 收支项目 | title | 交易名称 |
| 金额 | number | 交易金额 |
| 日期 | date | 交易日期 |
| 类型 | select | 💸支出 / 💰收入 / 🔄转账 |
| 分类 | select | 见下方选项 |
| 关联账户 | relation | 关联「账户总览」 |

### 分类选项

- 🍚 一日三餐（外卖、餐饮）
- 🚌 交通通勤
- 🏠 房租水电
- 💼 工作必备
- 🎁 娱乐购物
- 🥤 奶茶零食
- 💳 还款支出

### 类型选项

- 💸 支出
- 💰 收入
- 🔄 转账

### API 创建示例

```json
{
  "parent": {"database_id": "2fe44983-098d-801f-90c9-fccf204b5dca"},
  "properties": {
    "收支项目": {"title": [{"text": {"content": "外卖午餐"}}]},
    "金额": {"number": 35.00},
    "日期": {"date": {"start": "2026-03-28"}},
    "类型": {"select": {"name": "💸 支出"}},
    "分类": {"select": {"name": "🍚 一日三餐"}}
  }
}
```

---

## 3. 账户总览

**ID:** `2fe44983-098d-8043-8223-d03c28c2f0ae`

### 现有账户列表

- 微信钱包
- 支付宝
- 美团月付
- 花呗
- 招商银行
- 中国银行
- 农业银行
- 抖音月付
- 助学贷款
- 欠妈妈

### 字段

| 字段名 | 类型 | 说明 |
|--------|------|------|
| 账户名 | title | 账户名称 |
| 初始余额 | number | 初始金额 |
| 当前余额 | formula | 自动计算 |
| 账户性质 | select | 🟢资产 / 🔴负债 |
| 还款进度 | number | 百分比 |

---

## 快速判断规则

| 用户发送内容 | 目标数据库 |
|------------|----------|
| 外卖/餐饮订单截图 | 收支流水 → 🍚 一日三餐 |
| 购物/消费截图 | 收支流水 → 对应分类 |
| 地铁/打车记录 | 收支流水 → 🚌 交通通勤 |
| 电影/剧集相关 | 我的影库 |
| 书籍/阅读相关 | 我的书架 |
| 体重/身体数据 | 身体数据 |
| 健身/运动记录 | 运动日志 |
| 想法/灵感/碎碎念 | 灵感随手记 |
| 账户余额变动 | 账户总览 |

---

## Notion API 请求模板

### 基础配置

```bash
NOTION_KEY=$(cat ~/.config/notion/api_key)
NOTION_VERSION="2025-09-03"
```

### 创建页面

```bash
curl -X POST "https://api.notion.com/v1/pages" \
  -H "Authorization: Bearer $NOTION_KEY" \
  -H "Notion-Version: $NOTION_VERSION" \
  -H "Content-Type: application/json" \
  -d '<json_payload>'
```

### 查询数据库

```bash
curl -X POST "https://api.notion.com/v1/databases/{database_id}/query" \
  -H "Authorization: Bearer $NOTION_KEY" \
  -H "Notion-Version: $NOTION_VERSION" \
  -H "Content-Type: application/json" \
  -d '{}'
```
