#!/usr/bin/env python3
"""
添加身体数据到 Notion「身体数据」数据库
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
import urllib.request
import urllib.error

# 数据库 ID
BODY_DATA_DB_ID = "2fe44983-098d-8171-9aa4-ec4a14b1729e"

# API Key 路径
API_KEY_PATH = Path.home() / ".config" / "notion" / "api_key"


def get_api_key():
    """读取 Notion API Key"""
    if not API_KEY_PATH.exists():
        print(f"错误：找不到 API Key 文件 {API_KEY_PATH}")
        print("请创建文件并写入你的 Notion Integration Token:")
        print(f'  mkdir -p ~/.config/notion')
        print(f'  echo "ntn_your_token" > ~/.config/notion/api_key')
        sys.exit(1)
    return API_KEY_PATH.read_text().strip()


def create_body_data_entry(api_key, date, weight, height=None, waist=None, gender="女"):
    """创建身体数据记录"""
    
    url = "https://api.notion.com/v1/pages"
    
    # 构建属性 - 使用实际的字段名
    properties = {
        "日期": {"title": [{"text": {"content": date}}]},  # title 字段
        "记录日期": {"date": {"start": date}},
        "体重(kg)": {"number": float(weight)},
    }
    
    if height:
        properties["身高(cm)"] = {"number": float(height)}
    if waist:
        properties["腰围"] = {"number": float(waist)}
    if gender:
        properties["性别"] = {"select": {"name": gender}}
    
    payload = {
        "parent": {"database_id": BODY_DATA_DB_ID},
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
            print(f"✅ 身体数据已记录到 Notion")
            print(f"   日期: {date}")
            print(f"   体重: {weight} kg")
            if height:
                print(f"   身高: {height} cm")
            if waist:
                print(f"   腰围: {waist} cm")
            print(f"   查看: {result.get('url', 'N/A')}")
            return result
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8')
        print(f"❌ 错误: {e.code}")
        print(f"   {error_body}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description='添加身体数据到 Notion')
    parser.add_argument('--date', default=datetime.now().strftime('%Y-%m-%d'),
                        help='记录日期 (YYYY-MM-DD)，默认今天')
    parser.add_argument('--weight', required=True, type=float,
                        help='体重 (kg)')
    parser.add_argument('--height', type=float,
                        help='身高 (cm)')
    parser.add_argument('--waist', type=float,
                        help='腰围 (cm)')
    parser.add_argument('--gender', default='女',
                        help='性别 (男/女)，默认女')
    
    args = parser.parse_args()
    
    api_key = get_api_key()
    
    create_body_data_entry(
        api_key=api_key,
        date=args.date,
        weight=args.weight,
        height=args.height,
        waist=args.waist,
        gender=args.gender
    )


if __name__ == "__main__":
    main()
