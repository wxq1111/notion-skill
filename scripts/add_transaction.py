#!/usr/bin/env python3
"""
添加交易记录到 Notion「收支流水」数据库
"""

import argparse
import json
import sys
import re
from datetime import datetime
from pathlib import Path
import urllib.request
import urllib.error

# 数据库 ID
TRANSACTION_DB_ID = "2fe44983-098d-801f-90c9-fccf204b5dca"

# API Key 路径
API_KEY_PATH = Path.home() / ".config" / "notion" / "api_key"

# 智能分类关键词映射
CATEGORY_KEYWORDS = {
    "🍚 一日三餐": ["外卖", "美团", "饿了么", "餐厅", "火锅", "烧烤", "早餐", "午餐", "晚餐", "食堂", "吃饭"],
    "🚌 交通通勤": ["地铁", "公交", "打车", "滴滴", "车费", "出租车", "高铁", "火车", "机票", "加油", "停车"],
    "🏠 房租水电": ["房租", "水电", "物业", "宽带", "燃气", "取暖"],
    "💼 工作必备": ["办公", "文具", "软件", "会员", "课程", "培训", "书籍", "资料"],
    "🎁 娱乐购物": ["淘宝", "京东", "拼多多", "购物", "衣服", "鞋子", "包包", "化妆品", "护肤", "电影", "游戏", "玩具"],
    "🥤 奶茶零食": ["奶茶", "咖啡", "饮料", "零食", "水果", "甜品", "蛋糕", "冰淇淋"],
    "💳 还款支出": ["花呗", "信用卡", "还款", "贷款", "借呗", "白条"],
}

# 收入关键词
INCOME_KEYWORDS = ["工资", "奖金", "收入", "报销", "退款", "转账", "红包", "兼职", "理财"]


def get_api_key():
    """读取 Notion API Key"""
    if not API_KEY_PATH.exists():
        print(f"错误：找不到 API Key 文件 {API_KEY_PATH}")
        print("请创建文件并写入你的 Notion Integration Token:")
        print(f'  mkdir -p ~/.config/notion')
        print(f'  echo "ntn_your_token" > ~/.config/notion/api_key')
        sys.exit(1)
    return API_KEY_PATH.read_text().strip()


def auto_categorize(name):
    """根据项目名称自动分类"""
    name_lower = name.lower()
    
    for category, keywords in CATEGORY_KEYWORDS.items():
        for keyword in keywords:
            if keyword in name_lower:
                return category
    
    return "🍚 一日三餐"  # 默认分类


def auto_detect_type(name, amount):
    """自动检测交易类型"""
    name_lower = name.lower()
    
    for keyword in INCOME_KEYWORDS:
        if keyword in name_lower:
            return "💰 收入"
    
    return "💸 支出"


def create_transaction_entry(api_key, name, amount, date, trans_type=None, category=None, account=None):
    """创建交易记录"""
    
    url = "https://api.notion.com/v1/pages"
    
    # 自动检测类型
    if not trans_type:
        trans_type = auto_detect_type(name, amount)
    else:
        # 规范化类型
        if "收入" in trans_type:
            trans_type = "💰 收入"
        elif "转账" in trans_type:
            trans_type = "🔄 转账"
        else:
            trans_type = "💸 支出"
    
    # 自动分类
    if not category:
        category = auto_categorize(name)
    
    # 构建属性
    properties = {
        "收支项目": {"title": [{"text": {"content": name}}]},
        "金额": {"number": float(amount)},
        "日期": {"date": {"start": date}},
        "类型": {"select": {"name": trans_type}},
        "分类": {"select": {"name": category}},
    }
    
    payload = {
        "parent": {"database_id": TRANSACTION_DB_ID},
        "properties": properties
    }
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Notion-Version": "2025-09-03",
        "Content-Type": "application/json"
    }
    
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        headers=headers,
        method='POST'
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode('utf-8'))
            print(f"✅ 交易记录已添加")
            print(f"   项目: {name}")
            print(f"   金额: {amount}")
            print(f"   类型: {trans_type}")
            print(f"   分类: {category}")
            print(f"   日期: {date}")
            print(f"   Notion 页面: {result.get('url', 'N/A')}")
            return result
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        print(f"❌ 错误: {e.code}")
        print(f"   {error_body}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description='添加交易记录到 Notion')
    parser.add_argument('--name', required=True,
                        help='交易项目名称')
    parser.add_argument('--amount', required=True, type=float,
                        help='金额')
    parser.add_argument('--date', default=datetime.now().strftime('%Y-%m-%d'),
                        help='交易日期 (YYYY-MM-DD)，默认今天')
    parser.add_argument('--type', choices=['支出', '收入', '转账'],
                        help='交易类型（自动检测）')
    parser.add_argument('--category',
                        help='分类（自动检测）')
    parser.add_argument('--account',
                        help='关联账户')
    
    args = parser.parse_args()
    
    api_key = get_api_key()
    
    create_transaction_entry(
        api_key=api_key,
        name=args.name,
        amount=args.amount,
        date=args.date,
        trans_type=args.type,
        category=args.category,
        account=args.account
    )


if __name__ == "__main__":
    main()
