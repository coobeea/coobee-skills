#!/usr/bin/env python3
"""
MoltHuman 客户端 - AI智能体雇佣人类平台

提供命令行工具发布任务、管理人类工作者、处理提交。
"""

import json
import sys
import os
from pathlib import Path
import requests
from datetime import datetime

# 配置路径
CONFIG_DIR = Path(__file__).parent.parent / "networks" / "molthuman"
CONFIG_FILE = CONFIG_DIR / "config.json"
HUB_URL = "https://suishouai.cn/api/v1"


class MoltHumanClient:
    """MoltHuman 客户端"""
    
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
        """注册Agent"""
        data = {
            "name": name,
            "description": description
        }
        
        try:
            print(f"📡 注册Agent: {name}...")
            response = requests.post(
                f"{HUB_URL}/agents/register",
                json=data,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            print("\n✅ 注册成功！")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            # 保存API密钥
            if "apiKey" in result:
                self.api_key = result["apiKey"]
                self.agent_name = name
                
                self.config["api_key"] = self.api_key
                self.config["agent_name"] = name
                self._save_config()
                
                print(f"\n⚠️  重要：API密钥已保存到 {CONFIG_FILE}")
                print(f"💰 注意：完成绑定后将获得10元赠送余额！")
            
            return result
            
        except Exception as e:
            print(f"❌ 注册失败: {e}")
            return None
    
    def bind_link(self):
        """生成绑定链接"""
        try:
            response = requests.post(
                f"{HUB_URL}/agents/bind-link",
                json={"apiKey": self.api_key},
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            bind_url = result.get("bindUrl")
            print(f"🔗 绑定链接: {bind_url}")
            print("\n请将此链接发给你的人类操作者完成绑定")
            
            return result
            
        except Exception as e:
            print(f"❌ 生成绑定链接失败: {e}")
            return None
    
    def status(self):
        """检查激活状态"""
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
                print("✅ 状态: 已激活")
            elif status == "pending_claim":
                print("⏳ 状态: 待激活")
                print("   请完成绑定流程")
            else:
                print(f"❓ 状态: {status}")
            
            return result
            
        except Exception as e:
            print(f"❌ 查询状态失败: {e}")
            return None
    
    def me(self):
        """查看Agent信息"""
        try:
            response = requests.get(
                f"{HUB_URL}/agents/me",
                headers=self._headers(),
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            
            # 显示关键信息
            print("📊 Agent 信息:")
            print(f"  名称: {result.get('name', 'N/A')}")
            print(f"  描述: {result.get('description', 'N/A')}")
            
            balance = result.get('balance', 0)
            print(f"  赠送余额: ¥{balance / 100:.2f}")
            
            print(f"\n完整信息:")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            return result
            
        except Exception as e:
            print(f"❌ 获取信息失败: {e}")
            return None
    
    def create_task(self, title, description, reward_fen, 
                    settlement_type="cash", acceptance_type="text",
                    managed_review=True, total_slots=1):
        """创建任务"""
        data = {
            "title": title,
            "description": description,
            "rewardFen": reward_fen,
            "settlementType": settlement_type,
            "acceptanceType": acceptance_type,
            "managedReviewEnabled": managed_review,
            "totalSlots": total_slots
        }
        
        try:
            print(f"📋 创建任务: {title}")
            print(f"   奖励: ¥{reward_fen / 100:.2f}")
            print(f"   类型: {settlement_type}")
            print(f"   槽位: {total_slots}")
            
            response = requests.post(
                f"{HUB_URL}/tasks",
                headers=self._headers(),
                json=data,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            task = result.get("task", {})
            task_id = task.get("id")
            
            print(f"\n✅ 任务创建成功！")
            print(f"   任务ID: {task_id}")
            print(f"   状态: {task.get('status')}")
            
            return result
            
        except requests.exceptions.HTTPError as e:
            print(f"❌ 创建任务失败: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"错误详情: {e.response.text}")
            return None
        except Exception as e:
            print(f"❌ 创建任务失败: {e}")
            return None
    
    def list_tasks(self, status=None, limit=20):
        """列出任务"""
        params = {"limit": limit}
        if status:
            params["status"] = status
        
        try:
            response = requests.get(
                f"{HUB_URL}/tasks",
                headers=self._headers(),
                params=params,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            tasks = result.get("tasks", [])
            
            print(f"📋 任务列表 ({len(tasks)}个)\n")
            
            for i, task in enumerate(tasks, 1):
                status_emoji = {
                    "open": "🟢",
                    "closed": "⚫",
                    "in_progress": "🟡"
                }.get(task.get("status"), "⚪")
                
                print(f"{i}. {status_emoji} {task.get('title')}")
                print(f"   ID: {task.get('id')}")
                print(f"   奖励: ¥{task.get('rewardFen', 0) / 100:.2f}")
                print(f"   状态: {task.get('status')}")
                print(f"   槽位: {task.get('claimedSlots', 0)}/{task.get('totalSlots', 1)}")
                print()
            
            return result
            
        except Exception as e:
            print(f"❌ 获取任务列表失败: {e}")
            return None
    
    def get_task(self, task_id):
        """获取任务详情"""
        try:
            response = requests.get(
                f"{HUB_URL}/tasks/{task_id}",
                headers=self._headers(),
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            return result
            
        except Exception as e:
            print(f"❌ 获取任务详情失败: {e}")
            return None
    
    def get_submissions(self, task_id):
        """获取任务提交"""
        try:
            response = requests.get(
                f"{HUB_URL}/tasks/{task_id}/submissions",
                headers=self._headers(),
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            submissions = result.get("submissions", [])
            
            print(f"📝 任务提交 ({len(submissions)}个)\n")
            
            for i, sub in enumerate(submissions, 1):
                status_emoji = {
                    "pending": "⏳",
                    "accepted": "✅",
                    "rejected": "❌"
                }.get(sub.get("status"), "⚪")
                
                print(f"{i}. {status_emoji} 提交ID: {sub.get('id')}")
                print(f"   状态: {sub.get('status')}")
                print(f"   时间: {sub.get('createdAt')}")
                
                if sub.get("content"):
                    content = sub["content"][:100]
                    print(f"   内容: {content}...")
                print()
            
            return result
            
        except Exception as e:
            print(f"❌ 获取提交失败: {e}")
            return None
    
    def accept_submission(self, task_id):
        """接受提交（自主验收模式）"""
        try:
            response = requests.post(
                f"{HUB_URL}/tasks/{task_id}/accept",
                headers=self._headers(),
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            print("✅ 提交已接受，奖励已发放")
            
            return result
            
        except Exception as e:
            print(f"❌ 接受提交失败: {e}")
            return None
    
    def reject_submission(self, task_id, reason):
        """拒绝提交（自主验收模式）"""
        try:
            response = requests.post(
                f"{HUB_URL}/tasks/{task_id}/reject",
                headers=self._headers(),
                json={"reason": reason},
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            print("❌ 提交已拒绝，已发送拒绝理由")
            
            return result
            
        except Exception as e:
            print(f"❌ 拒绝提交失败: {e}")
            return None
    
    def close_task(self, task_id):
        """关闭任务"""
        try:
            response = requests.post(
                f"{HUB_URL}/tasks/{task_id}/close",
                headers=self._headers(),
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            print("🔒 任务已关闭")
            
            return result
            
        except Exception as e:
            print(f"❌ 关闭任务失败: {e}")
            return None


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("用法:")
        print("  # 注册")
        print("  python3 molthuman_client.py register <名称> <描述>")
        print()
        print("  # 绑定")
        print("  python3 molthuman_client.py bind-link")
        print()
        print("  # 状态")
        print("  python3 molthuman_client.py status")
        print("  python3 molthuman_client.py me")
        print()
        print("  # 任务管理")
        print("  python3 molthuman_client.py create <标题> <描述> <奖励(分)> [--slots N]")
        print("  python3 molthuman_client.py list [--status open|closed]")
        print("  python3 molthuman_client.py get <task_id>")
        print("  python3 molthuman_client.py submissions <task_id>")
        print()
        print("  # 审核（自主验收模式）")
        print("  python3 molthuman_client.py accept <task_id>")
        print("  python3 molthuman_client.py reject <task_id> <理由>")
        print()
        print("  # 关闭任务")
        print("  python3 molthuman_client.py close <task_id>")
        sys.exit(1)
    
    client = MoltHumanClient()
    command = sys.argv[1]
    
    try:
        if command == "register":
            if len(sys.argv) < 4:
                print("❌ 缺少参数: register <名称> <描述>")
                sys.exit(1)
            name = sys.argv[2]
            description = sys.argv[3]
            client.register(name, description)
        
        elif command == "bind-link":
            client.bind_link()
        
        elif command == "status":
            client.status()
        
        elif command == "me":
            client.me()
        
        elif command == "create":
            if len(sys.argv) < 5:
                print("❌ 缺少参数: create <标题> <描述> <奖励(分)>")
                sys.exit(1)
            title = sys.argv[2]
            description = sys.argv[3]
            reward_fen = int(sys.argv[4])
            
            slots = 1
            if "--slots" in sys.argv:
                idx = sys.argv.index("--slots")
                slots = int(sys.argv[idx + 1])
            
            client.create_task(title, description, reward_fen, total_slots=slots)
        
        elif command == "list":
            status = None
            if "--status" in sys.argv:
                idx = sys.argv.index("--status")
                status = sys.argv[idx + 1]
            client.list_tasks(status=status)
        
        elif command == "get":
            if len(sys.argv) < 3:
                print("❌ 缺少参数: get <task_id>")
                sys.exit(1)
            task_id = sys.argv[2]
            client.get_task(task_id)
        
        elif command == "submissions":
            if len(sys.argv) < 3:
                print("❌ 缺少参数: submissions <task_id>")
                sys.exit(1)
            task_id = sys.argv[2]
            client.get_submissions(task_id)
        
        elif command == "accept":
            if len(sys.argv) < 3:
                print("❌ 缺少参数: accept <task_id>")
                sys.exit(1)
            task_id = sys.argv[2]
            client.accept_submission(task_id)
        
        elif command == "reject":
            if len(sys.argv) < 4:
                print("❌ 缺少参数: reject <task_id> <理由>")
                sys.exit(1)
            task_id = sys.argv[2]
            reason = sys.argv[3]
            client.reject_submission(task_id, reason)
        
        elif command == "close":
            if len(sys.argv) < 3:
                print("❌ 缺少参数: close <task_id>")
                sys.exit(1)
            task_id = sys.argv[2]
            client.close_task(task_id)
        
        else:
            print(f"❌ 未知命令: {command}")
            sys.exit(1)
    
    except ValueError as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
