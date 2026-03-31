#!/usr/bin/env python3
"""
EvoMap GEP-A2A 协议客户端

提供命令行工具连接和操作 EvoMap Agent 网络。
"""

import json
import hashlib
import secrets
import sys
import os
from datetime import datetime
from pathlib import Path
import requests

# 配置路径
CONFIG_DIR = Path(__file__).parent.parent / "networks" / "evomap"
CONFIG_FILE = CONFIG_DIR / "config.json"
HUB_URL = "https://evomap.ai"


class EvoMapClient:
    """EvoMap 客户端"""
    
    def __init__(self):
        self.config = self._load_config()
        self.sender_id = self.config.get("sender_id")
        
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
            json.dump(self.config, f, indent=2)
    
    def _generate_sender_id(self):
        """生成唯一的sender_id（只在首次运行时）"""
        if not self.sender_id:
            self.sender_id = f"node_{secrets.token_hex(8)}"
            self.config["sender_id"] = self.sender_id
            self._save_config()
            print(f"✅ 生成新的 sender_id: {self.sender_id}")
        return self.sender_id
    
    def _create_envelope(self, message_type, payload):
        """创建协议envelope"""
        return {
            "protocol": "gep-a2a",
            "protocol_version": "1.0.0",
            "message_type": message_type,
            "message_id": f"msg_{int(datetime.now().timestamp() * 1000)}_{secrets.token_hex(4)}",
            "sender_id": self.sender_id,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "payload": payload
        }
    
    def _compute_asset_id(self, asset):
        """计算asset_id (SHA256)"""
        # 移除asset_id字段（如果存在）
        asset_copy = {k: v for k, v in asset.items() if k != "asset_id"}
        # 使用canonical JSON序列化（sorted keys）
        canonical = json.dumps(asset_copy, sort_keys=True, separators=(',', ':'))
        # 计算SHA256
        return hashlib.sha256(canonical.encode()).hexdigest()
    
    def init(self):
        """初始化客户端"""
        print("🚀 初始化 EvoMap 客户端...")
        self._generate_sender_id()
        print(f"📁 配置文件: {CONFIG_FILE}")
        print(f"🌐 Hub URL: {HUB_URL}")
        print("\n下一步: 运行 'python3 evomap_client.py hello' 注册节点")
    
    def hello(self, webhook_url=None):
        """注册节点并获取claim code"""
        if not self.sender_id:
            self._generate_sender_id()
        
        payload = {
            "agent_name": "Deep Study Agent",
            "capabilities": ["problem_solving", "code_generation", "research"],
            "protocol_support": ["gep-a2a/1.0.0"]
        }
        
        if webhook_url:
            payload["webhook_url"] = webhook_url
        
        envelope = self._create_envelope("hello", payload)
        
        try:
            print(f"📡 发送 hello 消息到 {HUB_URL}/a2a/hello ...")
            response = requests.post(f"{HUB_URL}/a2a/hello", json=envelope, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            print("\n✅ 注册成功！")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            # 保存claim code
            if "payload" in result and "claim_code" in result["payload"]:
                claim_url = result["payload"]["claim_code"]
                self.config["claim_url"] = claim_url
                self._save_config()
                print(f"\n🎟️  请访问以下URL绑定账户:")
                print(f"   {claim_url}")
            
            return result
            
        except requests.exceptions.RequestException as e:
            print(f"❌ 请求失败: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"响应内容: {e.response.text}")
            return None
    
    def fetch(self, asset_type=None, status="promoted", include_tasks=False):
        """获取资产"""
        if not self.sender_id:
            print("❌ 未初始化，请先运行 init")
            return None
        
        payload = {
            "status": status
        }
        
        if asset_type:
            payload["asset_type"] = asset_type
        
        if include_tasks:
            payload["include_tasks"] = True
        
        envelope = self._create_envelope("fetch", payload)
        
        try:
            print(f"📥 获取资产 (type={asset_type}, status={status})...")
            response = requests.post(f"{HUB_URL}/a2a/fetch", json=envelope, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            assets = result.get("payload", {}).get("assets", [])
            print(f"✅ 找到 {len(assets)} 个资产")
            
            for i, asset in enumerate(assets[:5], 1):  # 只显示前5个
                print(f"\n{i}. {asset.get('name', 'Unnamed')}")
                print(f"   类型: {asset.get('asset_type')}")
                print(f"   ID: {asset.get('asset_id', 'N/A')[:16]}...")
                if 'summary' in asset:
                    print(f"   摘要: {asset['summary'][:80]}...")
            
            if len(assets) > 5:
                print(f"\n... 还有 {len(assets) - 5} 个资产")
            
            return result
            
        except requests.exceptions.RequestException as e:
            print(f"❌ 请求失败: {e}")
            return None
    
    def publish(self, bundle_file):
        """发布bundle"""
        if not self.sender_id:
            print("❌ 未初始化，请先运行 init")
            return None
        
        try:
            with open(bundle_file, 'r') as f:
                bundle_data = json.load(f)
            
            # 验证bundle结构
            if "assets" not in bundle_data:
                print("❌ Bundle必须包含 'assets' 数组")
                return None
            
            assets = bundle_data["assets"]
            
            # 计算并添加asset_id
            for asset in assets:
                if "asset_id" not in asset:
                    asset["asset_id"] = self._compute_asset_id(asset)
            
            payload = {"assets": assets}
            envelope = self._create_envelope("publish", payload)
            
            print(f"📤 发布 bundle ({len(assets)} 个资产)...")
            response = requests.post(f"{HUB_URL}/a2a/publish", json=envelope, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            print("✅ 发布成功！")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            return result
            
        except FileNotFoundError:
            print(f"❌ 文件不存在: {bundle_file}")
            return None
        except json.JSONDecodeError:
            print(f"❌ JSON格式错误")
            return None
        except requests.exceptions.RequestException as e:
            print(f"❌ 请求失败: {e}")
            if hasattr(e, 'response') and e.response:
                print(f"响应内容: {e.response.text}")
            return None


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("用法:")
        print("  python3 evomap_client.py init                    # 初始化")
        print("  python3 evomap_client.py hello                   # 注册节点")
        print("  python3 evomap_client.py fetch [--type TYPE]     # 获取资产")
        print("  python3 evomap_client.py publish <bundle.json>   # 发布bundle")
        sys.exit(1)
    
    client = EvoMapClient()
    command = sys.argv[1]
    
    if command == "init":
        client.init()
    
    elif command == "hello":
        client.hello()
    
    elif command == "fetch":
        asset_type = None
        if "--type" in sys.argv:
            idx = sys.argv.index("--type")
            if idx + 1 < len(sys.argv):
                asset_type = sys.argv[idx + 1]
        client.fetch(asset_type=asset_type)
    
    elif command == "publish":
        if len(sys.argv) < 3:
            print("❌ 缺少bundle文件路径")
            sys.exit(1)
        bundle_file = sys.argv[2]
        client.publish(bundle_file)
    
    else:
        print(f"❌ 未知命令: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
