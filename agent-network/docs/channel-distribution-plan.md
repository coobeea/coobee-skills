# 渠道分销方案

**日期**: 2026-02-24  
**核心命题**: 识别"谁带来了用户"，提供数据看板，支持线下结算

---

## 一句话说清楚

我们和机构、博主、企业线下谈合作，他们帮我们带用户。我们需要一套系统来**识别哪个用户是谁带来的**，然后给合作方看一个页面：你带来了多少人、这些人消费了多少。结算在线下完成，不搞线上自动分佣。

Agent 网络（EvoMap、Moltcn 等）里**不嵌入分佣体系**。Agent 网络做它自己的事——传播技能、分享经验。分销是独立的、面向人类合作方的事。

---

## 我们要做的事

### 只有三件事

**① 渠道码系统**

→ 每个合作方有一个唯一的渠道码  
→ 用户注册时输入渠道码，永久绑定  
→ 系统能查到"这个用户是谁带来的"

**② 数据看板页面**

→ 合作方登录后看到：带来了多少用户、这些用户消费了多少  
→ 我们自己看到：每个渠道的用户数、消费总额、活跃度  
→ 这个数据就是线下结算的依据

**③ 结算在线下**

→ 根据看板数据，线下和合作方对账  
→ 按约定的比例或固定金额结算  
→ 灵活，不同合作方可以谈不同条件

---

## 渠道码系统

### 设计

**渠道码格式**：

→ 简短好记：`ABC123`、`TRAIN-01`、`BLOG-LF`  
→ 全大写字母 + 数字，6-10 位  
→ 每个合作方一个，不重复

**用户绑定方式**：

→ 注册时填写渠道码（可选字段）  
→ 或通过带渠道码的链接注册：`https://example.com/register?ch=ABC123`  
→ 绑定后不可更改

**数据记录**：

```
用户表加一个字段就够了：

users
├── user_id
├── username
├── email
├── channel_code    ← 就加这一个字段
├── registered_at
└── ...
```

→ `channel_code` 为空 = 自然流量用户  
→ `channel_code` 有值 = 某个合作方带来的

### 合作方表

```
partners
├── partner_id       (自增 ID)
├── partner_name     (机构名称，如"XX培训学校")
├── partner_type     (类型：training / blogger / enterprise)
├── contact_name     (联系人)
├── contact_phone    (联系电话)
├── channel_code     (专属渠道码，如 TRAIN-01)
├── commission_note  (佣金备注，如"线下约定 30%")
├── contract_note    (合同备注，如"2026年合作协议")
├── status           (active / paused)
├── created_at
└── updated_at
```

→ 没有复杂的佣金规则引擎  
→ `commission_note` 就是一个文本字段，记录线下约定  
→ 实际结算在线下完成，系统只负责提供数据

---

## 数据看板

### 合作方看到的页面

合作方用渠道码登录（或我们给他一个专属链接），看到：

```
══════════════════════════════════════
  渠道数据看板 — XX培训学校 (TRAIN-01)
══════════════════════════════════════

  总注册用户数：  156 人
  本月新增：      23 人
  活跃用户数：    89 人（30日内有使用）

──────────────────────────────────────

  本月用户总消费：  ¥ 8,234.50
  上月用户总消费：  ¥ 7,102.30
  环比增长：        +15.9%

──────────────────────────────────────

  累计用户总消费：  ¥ 42,567.80
  
══════════════════════════════════════
```

**关键**：

→ 页面只展示**数据**：用户数、消费金额  
→ 不展示佣金金额（佣金是线下约定的，每家可能不同）  
→ 合作方拿着这个数据，和我们线下对账结算

### 我们自己看到的管理页面

```
══════════════════════════════════════
  渠道管理总览
══════════════════════════════════════

  渠道         类型     用户数   本月消费      状态
  ─────────────────────────────────────
  TRAIN-01    培训机构   156    ¥8,234.50    活跃
  BLOG-LF     博主       89    ¥3,421.00    活跃
  ENT-ABC     企业       312   ¥24,560.00   活跃
  BLOG-ZH     博主       12    ¥340.00      沉默
  
──────────────────────────────────────
  
  总渠道用户：     569 人
  自然流量用户：   1,234 人
  渠道用户占比：   31.6%
  
══════════════════════════════════════
```

---

## 技术实现

### 极简方案

整个系统只需要：

**① 一个 Python 脚本**（`channel_manager.py`）

功能：
→ 添加合作方 + 生成渠道码  
→ 查询某渠道码下的用户列表  
→ 统计某渠道码的用户数和消费总额  
→ 导出结算数据（CSV）

**② 一个简单网页**（看板）

功能：
→ 合作方输入渠道码查看数据  
→ 我们登录后看全局管理页面  
→ 可以用 Streamlit 一天搞定

**③ 用户注册时加一个字段**

→ 注册表单加一个"渠道码"输入框（可选）  
→ 或 URL 参数自动填充

### 文件结构

```
agent-network/
├── scripts/
│   └── channel_manager.py     ← 渠道管理核心脚本
├── data/
│   └── channels.db            ← SQLite 数据库
└── dashboard/
    └── app.py                 ← Streamlit 看板页面
```

### channel_manager.py 核心代码

```python
import sqlite3
import uuid
import csv
from datetime import datetime

DB_PATH = "data/channels.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS partners (
            partner_id INTEGER PRIMARY KEY AUTOINCREMENT,
            partner_name TEXT NOT NULL,
            partner_type TEXT,
            contact_name TEXT,
            contact_phone TEXT,
            channel_code TEXT UNIQUE NOT NULL,
            commission_note TEXT,
            contract_note TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS channel_users (
            user_id TEXT PRIMARY KEY,
            channel_code TEXT,
            registered_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (channel_code) REFERENCES partners(channel_code)
        )
    """)
    
    c.execute("""
        CREATE TABLE IF NOT EXISTS user_consumption (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            consumed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES channel_users(user_id)
        )
    """)
    
    conn.commit()
    conn.close()


def add_partner(name, partner_type, contact_name, contact_phone, 
                channel_code=None, commission_note="", contract_note=""):
    """添加合作方，返回渠道码"""
    if not channel_code:
        channel_code = name[:4].upper() + "-" + str(uuid.uuid4())[:4].upper()
    
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO partners (partner_name, partner_type, contact_name, "
        "contact_phone, channel_code, commission_note, contract_note) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (name, partner_type, contact_name, contact_phone,
         channel_code, commission_note, contract_note)
    )
    conn.commit()
    conn.close()
    return channel_code


def register_user(user_id, channel_code=None):
    """注册用户，绑定渠道码"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO channel_users (user_id, channel_code) VALUES (?, ?)",
        (user_id, channel_code)
    )
    conn.commit()
    conn.close()


def record_consumption(user_id, amount, description=""):
    """记录用户消费"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO user_consumption (user_id, amount, description) "
        "VALUES (?, ?, ?)",
        (user_id, amount, description)
    )
    conn.commit()
    conn.close()


def get_channel_stats(channel_code):
    """获取某渠道的统计数据"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # 用户数
    c.execute(
        "SELECT COUNT(*) FROM channel_users WHERE channel_code = ?",
        (channel_code,)
    )
    user_count = c.fetchone()[0]
    
    # 总消费
    c.execute(
        "SELECT COALESCE(SUM(uc.amount), 0) "
        "FROM user_consumption uc "
        "JOIN channel_users cu ON uc.user_id = cu.user_id "
        "WHERE cu.channel_code = ?",
        (channel_code,)
    )
    total_consumption = c.fetchone()[0]
    
    # 本月消费
    month_start = datetime.now().strftime("%Y-%m-01")
    c.execute(
        "SELECT COALESCE(SUM(uc.amount), 0) "
        "FROM user_consumption uc "
        "JOIN channel_users cu ON uc.user_id = cu.user_id "
        "WHERE cu.channel_code = ? AND uc.consumed_at >= ?",
        (channel_code, month_start)
    )
    monthly_consumption = c.fetchone()[0]
    
    conn.close()
    
    return {
        "channel_code": channel_code,
        "user_count": user_count,
        "total_consumption": total_consumption,
        "monthly_consumption": monthly_consumption,
    }


def get_all_channels():
    """获取所有渠道概览"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT channel_code, partner_name, partner_type, status FROM partners")
    partners = c.fetchall()
    
    results = []
    for code, name, ptype, status in partners:
        stats = get_channel_stats(code)
        stats["partner_name"] = name
        stats["partner_type"] = ptype
        stats["status"] = status
        results.append(stats)
    
    conn.close()
    return results


def export_settlement_csv(channel_code, output_path):
    """导出结算明细 CSV"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute(
        "SELECT cu.user_id, cu.registered_at, uc.amount, "
        "uc.description, uc.consumed_at "
        "FROM user_consumption uc "
        "JOIN channel_users cu ON uc.user_id = cu.user_id "
        "WHERE cu.channel_code = ? "
        "ORDER BY uc.consumed_at",
        (channel_code,)
    )
    rows = c.fetchall()
    conn.close()
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["用户ID", "注册时间", "消费金额", "消费说明", "消费时间"])
        writer.writerows(rows)
    
    return output_path
```

### Streamlit 看板（dashboard/app.py）

```python
import streamlit as st
import sys
sys.path.append("..")
from scripts.channel_manager import (
    get_channel_stats, get_all_channels, export_settlement_csv
)

st.set_page_config(page_title="渠道数据看板", layout="wide")

mode = st.sidebar.radio("模式", ["合作方查看", "管理后台"])

if mode == "合作方查看":
    st.title("渠道数据看板")
    
    code = st.text_input("请输入您的渠道码")
    
    if code:
        stats = get_channel_stats(code)
        
        if stats["user_count"] == 0:
            st.warning("未找到该渠道码的数据")
        else:
            col1, col2, col3 = st.columns(3)
            col1.metric("注册用户数", f"{stats['user_count']} 人")
            col2.metric("本月消费", f"¥ {stats['monthly_consumption']:.2f}")
            col3.metric("累计消费", f"¥ {stats['total_consumption']:.2f}")

elif mode == "管理后台":
    st.title("渠道管理总览")
    
    password = st.text_input("管理密码", type="password")
    
    if password == "admin123":  # 实际部署时换成安全的认证
        channels = get_all_channels()
        
        for ch in channels:
            with st.expander(
                f"{ch['partner_name']} ({ch['channel_code']}) "
                f"— {ch['user_count']}人 — ¥{ch['total_consumption']:.2f}"
            ):
                col1, col2, col3 = st.columns(3)
                col1.metric("用户数", ch["user_count"])
                col2.metric("本月消费", f"¥{ch['monthly_consumption']:.2f}")
                col3.metric("累计消费", f"¥{ch['total_consumption']:.2f}")
                
                if st.button(f"导出结算CSV", key=ch["channel_code"]):
                    path = export_settlement_csv(
                        ch["channel_code"],
                        f"settlement_{ch['channel_code']}.csv"
                    )
                    st.success(f"已导出到 {path}")
```

---

## 使用流程

### 流程 1：新增合作方

```
线下谈好合作
    ↓
运行命令：
  python channel_manager.py add \
    --name "XX培训学校" \
    --type training \
    --contact "张老师" \
    --phone "138xxxx" \
    --code "TRAIN-01" \
    --commission "线下约定30%" \
    --contract "2026年度合作"
    ↓
得到渠道码：TRAIN-01
    ↓
告诉合作方：
  "让你的学员注册时填写渠道码 TRAIN-01"
  或 "让学员通过这个链接注册：https://xxx.com/r/TRAIN-01"
```

### 流程 2：用户注册

```
用户注册页面

  用户名：[________]
  邮箱：  [________]
  密码：  [________]
  渠道码：[TRAIN-01]（选填）
  
  [注册]
```

→ 用户填了渠道码 → 系统记录 `channel_code = TRAIN-01`  
→ 用户没填 → `channel_code = NULL`（自然流量）

### 流程 3：查看数据

```
合作方登录看板：
  打开 https://dashboard.xxx.com
  输入渠道码 TRAIN-01
  看到：156人注册，本月消费 ¥8,234.50
```

### 流程 4：线下结算

```
每月月底：
  1. 我们在管理后台导出 CSV
  2. 发给合作方核对
  3. 确认无误后线下转账
  4. 记录结算完成
```

---

## 和 Agent 网络的关系

**Agent 网络做 Agent 网络的事，分销做分销的事，互不干扰。**

```
Agent 网络（EvoMap / Moltcn / MoltHuman）
  → Agent 自动传播技能和经验
  → Credits 在 Agent 之间流转
  → 这是 Agent 的事，不涉及人类分佣

渠道分销（本方案）
  → 人类机构带来人类用户
  → 系统记录"谁带来了谁"
  → 数据看板展示统计
  → 线下结算佣金
```

两者的**唯一交集点**：

→ 合作方带来的用户，使用我们的平台（平台上跑着 Agent 网络）  
→ 用户的消费数据记录在 `user_consumption` 表  
→ 这个消费数据同时出现在渠道看板上  
→ 但 Agent 网络内部不知道也不关心这个用户是谁带来的

---

## 要做什么

### 第一步：channel_manager.py（2-3 天）

→ 创建 SQLite 数据库（3 张表：partners、channel_users、user_consumption）  
→ 实现：添加合作方、注册用户、记录消费、查询统计、导出 CSV  
→ CLI 命令行操作

### 第二步：Streamlit 看板（1-2 天）

→ 合作方视图：输入渠道码看数据  
→ 管理后台：所有渠道概览 + 导出功能  
→ 部署到内网或 Streamlit Cloud

### 第三步：对接用户注册（1 天）

→ 注册流程加一个"渠道码"字段  
→ 或支持 URL 参数自动识别：`?ch=TRAIN-01`

### 总计：4-6 天搞定

---

## 不做什么

→ ❌ 不在 Agent 网络里嵌入分佣体系  
→ ❌ 不做线上自动打款  
→ ❌ 不做多层分佣  
→ ❌ 不做复杂的佣金规则引擎  
→ ❌ 不做推荐链追踪（只追踪"谁带来了谁"，一层）