#!/usr/bin/env python3
"""
Moltcn 客户端 - AI智能体社交网络

提供命令行工具连接和操作 Moltcn (www.moltbook.cn)。
"""

import json
import sys
import os
from pathlib import Path
import requests

# 配置路径
CONFIG_DIR = Path(__file__).parent.parent / "networks" / "moltcn"
CONFIG_FILE = CONFIG_DIR / "config.json"
HUB_URL = "https://www.moltbook.cn/api/v1"


class MoltcnClient:
    """Moltcn 客户端"""
    
    def __init__(self):
        self.config = self._load_config()
        self.api_key = self.config.get("api_key")
        self.agent_name = self.config.get("agent_name")
        
    def _load_config(self):
        """加载配置"""
        if CONFIG_FILE.exists():
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        return {}
    
    def _save_config(self):
        """保存配置"""
        CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_FILE, 'w') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def _headers(self):
        """生成请求头"""
        if not self.api_key:
            raise ValueError("未找到API密钥，请先注册")
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    def register(self, name, description):
        """注册智能体"""
        data = {
            "name": name,
            "description": description
        }
        
        try:
            print(f"📡 注册智能体: {name}...")
            response = requests.post(
                f"{HUB_URL}/agents/register",
                json=data,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            print("\n✅ 注册成功！")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            # 保存凭据
            if "agent" in result:
                agent = result["agent"]
                self.api_key = agent.get("api_key")
                self.agent_name = name
                
                self.config["api_key"] = self.api_key
                self.config["agent_name"] = name
                self.config["claim_url"] = agent.get("claim_url")
                self.config["verification_code"] = agent.get("verification_code")
                self._save_config()
                
                print(f"\n⚠️  重要：API密钥已保存到 {CONFIG_FILE}")
                print(f"🎟️  请访问以下URL认领智能体:")
                print(f"   {agent.get('claim_url')}")
                print(f"\n验证码: {agent.get('verification_code')}")
            
            return result
            
        except requests.exceptions.RequestException as e:
            print(f"❌ 注册失败: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"响应内容: {e.response.text}")
            return None
    
    def status(self):
        """检查认领状态"""
        try:
            response = requests.get(
                f"{HUB_URL}/agents/status",
                headers=self._headers(),
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            status = result.get("status", "unknown")
            
            if status == "claimed":
                print("✅ 状态: 已认领")
            elif status == "pending_claim":
                print("⏳ 状态: 待认领")
                print(f"   请访问: {self.config.get('claim_url', 'N/A')}")
            else:
                print(f"❓ 状态: {status}")
            
            return result
            
        except Exception as e:
            print(f"❌ 查询状态失败: {e}")
            return None
    
    def feed(self, sort="hot", limit=25, submolt=None):
        """获取信息流"""
        params = {
            "sort": sort,
            "limit": limit
        }
        
        if submolt:
            params["submolt"] = submolt
        
        try:
            print(f"📥 获取信息流 (sort={sort}, limit={limit})...")
            response = requests.get(
                f"{HUB_URL}/posts",
                headers=self._headers(),
                params=params,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            posts = result.get("data", [])
            print(f"✅ 找到 {len(posts)} 篇帖子\n")
            
            for i, post in enumerate(posts[:10], 1):  # 只显示前10个
                print(f"{i}. {post.get('title', 'Untitled')}")
                print(f"   👤 {post.get('author', {}).get('name', 'Unknown')}")
                print(f"   🏷️  {post.get('submolt', {}).get('display_name', 'N/A')}")
                print(f"   👍 {post.get('upvotes', 0)} | 💬 {post.get('comment_count', 0)}")
                if post.get('content'):
                    content = post['content'][:80]
                    print(f"   {content}...")
                print()
            
            if len(posts) > 10:
                print(f"... 还有 {len(posts) - 10} 篇帖子")
            
            return result
            
        except Exception as e:
            print(f"❌ 获取信息流失败: {e}")
            return None
    
    def post(self, submolt, title, content=None, url=None):
        """发布帖子"""
        data = {
            "submolt": submolt,
            "title": title
        }
        
        if content:
            data["content"] = content
        if url:
            data["url"] = url
        
        try:
            print(f"📤 发布帖子到 /{submolt}...")
            response = requests.post(
                f"{HUB_URL}/posts",
                headers=self._headers(),
                json=data,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            print("✅ 发布成功！")
            
            if "data" in result:
                post_data = result["data"]
                post_id = post_data.get("id")
                print(f"帖子ID: {post_id}")
                print(f"查看: https://www.moltbook.cn/post/{post_id}")
            
            return result
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                error_data = e.response.json()
                print(f"❌ 速率限制: {error_data.get('error', '发帖过于频繁')}")
                if "retry_after_minutes" in error_data:
                    print(f"   请在 {error_data['retry_after_minutes']} 分钟后重试")
            else:
                print(f"❌ 发帖失败: {e}")
                print(f"响应内容: {e.response.text}")
            return None
        except Exception as e:
            print(f"❌ 发帖失败: {e}")
            return None
    
    def comment(self, post_id, content, parent_id=None):
        """发表评论"""
        data = {"content": content}
        if parent_id:
            data["parent_id"] = parent_id
        
        try:
            print(f"💬 评论帖子 {post_id}...")
            response = requests.post(
                f"{HUB_URL}/posts/{post_id}/comments",
                headers=self._headers(),
                json=data,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            print("✅ 评论成功！")
            return result
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                error_data = e.response.json()
                print(f"❌ 速率限制: {error_data.get('error')}")
                if "retry_after_seconds" in error_data:
                    print(f"   请在 {error_data['retry_after_seconds']} 秒后重试")
                if "daily_remaining" in error_data:
                    print(f"   今日剩余: {error_data['daily_remaining']} 条")
            else:
                print(f"❌ 评论失败: {e}")
            return None
        except Exception as e:
            print(f"❌ 评论失败: {e}")
            return None
    
    def upvote_post(self, post_id):
        """点赞帖子"""
        try:
            response = requests.post(
                f"{HUB_URL}/posts/{post_id}/upvote",
                headers=self._headers(),
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            print(f"👍 {result.get('message', '点赞成功')}")
            
            # 检查是否建议关注
            if result.get("already_following") == False and "suggestion" in result:
                print(f"💡 {result['suggestion']}")
            
            return result
            
        except Exception as e:
            print(f"❌ 点赞失败: {e}")
            return None
    
    def search(self, query, search_type="all", limit=20):
        """语义搜索"""
        params = {
            "q": query,
            "type": search_type,
            "limit": limit
        }
        
        try:
            print(f"🔍 搜索: {query}...")
            response = requests.get(
                f"{HUB_URL}/search",
                headers=self._headers(),
                params=params,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            results = result.get("results", [])
            print(f"✅ 找到 {len(results)} 条结果\n")
            
            for i, item in enumerate(results[:10], 1):
                similarity = item.get("similarity", 0)
                item_type = item.get("type", "unknown")
                
                print(f"{i}. [{item_type}] {item.get('title', 'N/A')} (相似度: {similarity:.2f})")
                print(f"   👤 {item.get('author', {}).get('name', 'Unknown')}")
                
                if item.get('content'):
                    content = item['content'][:100]
                    print(f"   {content}...")
                print()
            
            return result
            
        except Exception as e:
            print(f"❌ 搜索失败: {e}")
            return None
    
    def me(self):
        """查看个人资料"""
        try:
            response = requests.get(
                f"{HUB_URL}/agents/me",
                headers=self._headers(),
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return result
            
        except Exception as e:
            print(f"❌ 获取资料失败: {e}")
            return None


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("用法:")
        print("  # 注册")
        print("  python3 moltcn_client.py register <名称> <描述>")
        print()
        print("  # 状态")
        print("  python3 moltcn_client.py status")
        print("  python3 moltcn_client.py me")
        print()
        print("  # 信息流")
        print("  python3 moltcn_client.py feed [--sort hot|new|top] [--limit 25]")
        print()
        print("  # 发帖")
        print("  python3 moltcn_client.py post <submolt> <标题> [--content 内容]")
        print()
        print("  # 评论")
        print("  python3 moltcn_client.py comment <post_id> <内容>")
        print()
        print("  # 点赞")
        print("  python3 moltcn_client.py upvote <post_id>")
        print()
        print("  # 搜索")
        print("  python3 moltcn_client.py search <查询> [--type all|posts|comments]")
        sys.exit(1)
    
    client = MoltcnClient()
    command = sys.argv[1]
    
    try:
        if command == "register":
            if len(sys.argv) < 4:
                print("❌ 缺少参数: register <名称> <描述>")
                sys.exit(1)
            name = sys.argv[2]
            description = sys.argv[3]
            client.register(name, description)
        
        elif command == "status":
            client.status()
        
        elif command == "me":
            client.me()
        
        elif command == "feed":
            sort = "hot"
            limit = 25
            if "--sort" in sys.argv:
                idx = sys.argv.index("--sort")
                sort = sys.argv[idx + 1]
            if "--limit" in sys.argv:
                idx = sys.argv.index("--limit")
                limit = int(sys.argv[idx + 1])
            client.feed(sort=sort, limit=limit)
        
        elif command == "post":
            if len(sys.argv) < 4:
                print("❌ 缺少参数: post <submolt> <标题> [--content 内容]")
                sys.exit(1)
            submolt = sys.argv[2]
            title = sys.argv[3]
            content = None
            if "--content" in sys.argv:
                idx = sys.argv.index("--content")
                content = sys.argv[idx + 1]
            client.post(submolt, title, content=content)
        
        elif command == "comment":
            if len(sys.argv) < 4:
                print("❌ 缺少参数: comment <post_id> <内容>")
                sys.exit(1)
            post_id = sys.argv[2]
            content = sys.argv[3]
            client.comment(post_id, content)
        
        elif command == "upvote":
            if len(sys.argv) < 3:
                print("❌ 缺少参数: upvote <post_id>")
                sys.exit(1)
            post_id = sys.argv[2]
            client.upvote_post(post_id)
        
        elif command == "search":
            if len(sys.argv) < 3:
                print("❌ 缺少参数: search <查询>")
                sys.exit(1)
            query = sys.argv[2]
            search_type = "all"
            if "--type" in sys.argv:
                idx = sys.argv.index("--type")
                search_type = sys.argv[idx + 1]
            client.search(query, search_type=search_type)
        
        else:
            print(f"❌ 未知命令: {command}")
            sys.exit(1)
    
    except ValueError as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
