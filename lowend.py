#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 文件名: let_comment_monitor.py
# 版本: 2.2 (增加 Cookie 支持以模拟登录)
# 功能: 监控 LowEndTalk 用户 NDTN 的新评论并发送通知

import os
import sys
import cloudscraper
from bs4 import BeautifulSoup
import traceback

# --- 用户配置 ---
# --- User Configuration ---
# The URL of the user's comment page to monitor
TARGET_URL = "https://lowendtalk.com/profile/comments/NDTN"

# [!! 重要 !!] 在这里粘贴你从浏览器获取的 Cookie
# [!! IMPORTANT !!] Paste your full cookie value from your browser here.
# This is required to bypass the login page.
# Example: MY_COOKIE = "Lax=1; Expires=...; Vanilla-Vv-....=...;"
# 例如: MY_COOKIE = "Lax=1; Expires=...; Vanilla-Vv-....=...;"
MY_COOKIE = "PASTE_YOUR_COOKIE_HERE" 

# --- 全局变量 ---
# --- Global Variables ---
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(SCRIPT_DIR, 'let_ndtn_last_comment.txt')
# --- Do not edit below this line unless you know what you are doing ---
# 在请求头中加入 Cookie
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept-Language': 'en-US,en;q=0.9,zh-CN;q=0.8,zh;q=0.7',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
    'Cookie': MY_COOKIE # <-- 将 Cookie 添加到请求头
}

try:
    import notify
except ImportError:
    print("错误: 缺少 notify.py 模块。请确保在青龙面板环境中运行。")
    class Notify:
        def send(self, title, content):
            print("--- 模拟发送通知 ---")
            print(f"标题: {title}")
            print(f"内容:\n{content}")
            print("--------------------")
    notify = Notify()

def check_config():
    """检查配置是否完整"""
    if not MY_COOKIE or MY_COOKIE == "":
        print("错误: Cookie 未配置！请编辑脚本，在 MY_COOKIE 变量中填入你的 Cookie。")
        return False
    return True

def get_last_seen_id():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, 'r', encoding='utf-8') as f:
            return f.read().strip()
    return None

def set_last_seen_id(comment_id):
    with open(STATE_FILE, 'w', encoding='utf-8') as f:
        f.write(str(comment_id))

def fetch_and_parse_comments():
    try:
        scraper = cloudscraper.create_scraper()
        response = scraper.get(TARGET_URL, headers=HEADERS, timeout=30)
        
        print(f"请求状态码: {response.status_code}")
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        if soup.title:
            title = soup.title.string.strip()
            print(f"页面标题: {title}")
            # 如果标题仍然是登录页，说明 Cookie 失效或错误
            if 'Sign In' in title:
                print("错误: 访问被重定向到登录页，请检查你的 Cookie 是否正确或已过期。")
                return None
        else:
            print("警告: 无法找到页面标题。")

        comment_list = soup.select("li[id^='Comment_']")
        
        if not comment_list:
            print("页面上没有找到评论。请检查 CSS 选择器或确认该用户确实有评论。")
            return []
            
        return comment_list

    except Exception as e:
        print(f"请求或解析时发生错误: {e}")
        traceback.print_exc()
        return None

def main():
    print("--- 开始检测 LowEndTalk 新评论 (v2.2) ---")
    
    if not check_config():
        return

    last_seen_id = get_last_seen_id()
    print(f"上次记录的最新评论 ID: {last_seen_id or '无记录'}")
    comments = fetch_and_parse_comments()
    
    if comments is None:
        print("获取评论失败，脚本终止。")
        return

    if not comments:
        print("当前页面没有发现任何评论，脚本终止。")
        return

    latest_comment = comments[0]
    latest_comment_id = latest_comment.get('id')
    
    if not latest_comment_id:
        print("无法获取最新评论的ID，脚本终止。")
        return
        
    print(f"当前页面最新的评论 ID: {latest_comment_id}")

    if last_seen_id is None:
        print("首次运行，正在初始化最新评论ID...")
        set_last_seen_id(latest_comment_id)
        print(f"已记录最新评论ID: {latest_comment_id}，本次不发送通知。")
    elif latest_comment_id != last_seen_id:
        print("检测到新评论！")
        notify.send("新评论", "检测到新评论！")
        print("通知已发送。")
        set_last_seen_id(latest_comment_id)
        print(f"已更新最新评论ID为: {latest_comment_id}")
  
    else:
        print("没有检测到新评论。")
        
    print("--- 检测结束 ---")

if __name__ == '__main__':
    main()