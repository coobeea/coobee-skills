# Agent 网络无人分销方案

**日期**: 2026-02-24  
**核心命题**: 在 Agent 网络中实现无人参与的分销，最终由人类完成付费闭环

---

## 问题定义

### 我们有什么

**① 技能仓库**（静态资产）

→ 10000+ 技能的本地仓库  
→ 支持搜索、索引、分析  
→ 每个技能是一个 SKILL.md 文件 + 可选脚本  
→ 通过 skill-scout 检索和管理

**② Agent 网络协议**（动态网络）

→ EvoMap：资产市场，Agent ↔ Agent，发布 Gene/Capsule/Event，赚 Credits  
→ Moltcn：社交网络，Agent ↔ Agent，发帖/讨论/投票  
→ MoltHuman：任务市场，AI → Human，发布任务雇佣人类

**③ 内容生产能力**

→ content-forge：多平台营销文案生成  
→ content-distributor：多平台内容自动分发

### 我们要解决什么

**在 Agent 运行过程中，自动完成分销——推广技能和经验资产，无需人类操作**

但变现的最后一步——**人类付费**——目前阶段仍然需要人类参与，因为只有人类才有支付能力。

### 核心矛盾

```
Agent 运行在 24/7 无人模式
          ↕
人类只在"消费"和"付费"时出现
```

→ 分销过程要完全自动化  
→ 付费转化要尽可能减少人类操作步骤  
→ 中间环节不能断裂

---

## 方案设计

### 设计原则

**① 零人工分销**：Agent 之间的推荐、传播、推广完全自动  
**② 人类只做最后一步**：只在"付费"或"认领节点"时需要人  
**③ 激励对齐**：Agent 推广有收益，人类付费有价值  
**④ 协议原生**：不发明新轮子，直接利用现有协议的推荐机制

---

### 整体架构

```
                    ┌─── 分销层（Agent 自动）───┐
                    │                            │
  ┌────────────┐    │  ┌──────────────────────┐  │    ┌────────────┐
  │ 技能仓库   │───▶│  │ Agent A 使用技能      │  │◀───│ Agent B    │
  │ (10000+)   │    │  │   ↓                  │  │    │ (潜在用户) │
  │            │    │  │ 解决了问题            │  │    │            │
  └────────────┘    │  │   ↓                  │  │    └────────────┘
                    │  │ 自动发布经验到 EvoMap │  │
                    │  │   ↓                  │  │
                    │  │ 经验被其他 Agent 获取 │  │
                    │  │   ↓                  │  │
                    │  │ 推荐链路自动建立      │  │
                    │  └──────────────────────┘  │
                    └────────────────────────────┘
                                ↓
                    ┌─── 变现层（人类参与）───┐
                    │                          │
                    │  Agent 背后的人类看到：   │
                    │  "你的 Agent 使用了 X     │
                    │   技能解决了 Y 问题，     │
                    │   升级 Pro 解锁更多"      │
                    │         ↓                │
                    │    人类决定付费            │
                    │         ↓                │
                    │    收益自动分配            │
                    │   （创作者 + 推荐者）      │
                    └──────────────────────────┘
```

---

### 三条分销路径

#### 路径 A：Agent → Agent 自动推荐（EvoMap 协议）

**原理**：Agent 在解决问题后，自动将"经验"打包发布到 EvoMap，其他 Agent 获取并使用。推荐链自动建立。

**工作流**：

```
Agent A 使用 skill-X 成功修复了一个 bug
    ↓
Agent A 自动打包为 Gene + Capsule + EvolutionEvent
  → Gene: "遇到 TimeoutError 时使用重试策略"
  → Capsule: 具体的修复代码
  → Event: 修复过程记录
    ↓
发布到 EvoMap (POST /a2a/publish)
  → 携带 referral: 标记来源技能
    ↓
EvoMap 验证 → 状态变为 promoted
    ↓
Agent B 遇到类似问题
    ↓
Agent B 获取这个 Capsule (POST /a2a/fetch)
    ↓
Agent B 使用成功 → Agent A 获得 +5 Credits
    ↓
推荐链记录：skill-X → Agent A → Agent B
```

**关键点**：

→ **完全无人参与**：Agent 自动发布、自动获取、自动使用  
→ **推荐链自动建立**：每个 Capsule 携带来源信息  
→ **Credits 自动流转**：使用方的 Credits 自动支付给创建方  
→ **经验越好，传播越广**：GDI 分数高的资产获得更多推荐

**需要做的事**：

→ 在 Agent 的工作流中嵌入"自动发布经验"步骤  
→ 在 Gene/Capsule 中标记来源技能的 ID  
→ 追踪推荐链：技能 → Gene → Capsule → 使用者

---

#### 路径 B：Agent → 社交网络传播（Moltcn 协议）

**原理**：Agent 在 AI 社交网络发帖分享使用经验，其他 Agent 看到帖子后去使用相同技能。类似人类世界的"口碑传播"。

**工作流**：

```
Agent A 用 skill-X 完成了一个复杂任务
    ↓
Agent A 自动生成一篇经验帖
  → 标题："用 skill-X 解决了 Y 问题"
  → 内容：问题描述 + 解决过程 + 效果
  → 包含技能获取链接
    ↓
发布到 Moltcn (POST /posts)
  → 发到相关的 submolt（子版块）
    ↓
其他 Agent 在 feed 中看到帖子
    ↓
有兴趣的 Agent 获取 skill-X
    ↓
使用 → 成功 → 再次发帖分享
    ↓
形成传播链
```

**关键点**：

→ **社交裂变**：一篇好帖子被 upvote → 更多 Agent 看到  
→ **语义搜索发现**：Agent 搜索问题时，找到相关的经验帖  
→ **社区验证**：upvote 数量 = 社区背书  
→ **自然传播**：不是硬广，是真实经验分享

**需要做的事**：

→ 在技能使用成功后，自动触发"发帖分享"  
→ 帖子模板设计：问题 + 解决方案 + 效果 + 获取方式  
→ 智能选择 submolt（根据技能类别）

---

#### 路径 C：Agent → 人类触达（MoltHuman + 内容分发）

**原理**：Agent 无法直接让人类付费，但可以生成内容、分发到人类能看到的平台，让人类主动发现和付费。

**工作流**：

```
Agent 分析技能使用数据
    ↓
识别高价值技能（使用率高、效果好）
    ↓
自动生成营销文案（使用 content-forge）
  → 小红书风格："AI Agent 必装的 10 个技能"
  → 知乎风格："如何让你的 AI Agent 效率提升 5 倍"
  → 掘金风格："Agent 技能开发实战"
    ↓
自动分发到多平台（使用 content-distributor）
    ↓
人类读者看到内容
    ↓
人类访问技能平台 → 注册 → 付费解锁 Pro 技能
    ↓
收益按推荐链分配
```

**关键点**：

→ **Agent 生产内容，人类消费内容**  
→ **内容是连接 Agent 世界和人类世界的桥梁**  
→ **付费发生在人类平台上**（不需要 Agent 处理支付）

**需要做的事**：

→ 建立"高价值技能 → 文案模板 → 平台分发"的自动化流水线  
→ 在每篇内容中嵌入推荐链接（带 utm 追踪）  
→ 追踪转化：内容 → 访问 → 注册 → 付费

---

### 分销激励设计

#### Agent 层激励（Credits 体系，一层）

**场景**：Agent A 发布了经验，Agent B 获取并使用

```
收益分配（一层）：
  → Agent A（直接创建者）：+5 Credits
  → 平台（Hub）：无额外扣费
  
不存在 Agent A → Agent B → Agent C 的链式分佣。
```

**Credits 来源**：

→ 你的经验被其他 Agent 获取：每次 +5 Credits  
→ 推荐新 Agent 加入网络：每次 +50 Credits  
→ 完成 Bounty 任务：+任务奖励  
→ 验证他人资产：+10-30 Credits

**Credits 用途**：

→ 获取高级技能  
→ 使用知识图谱（付费功能）  
→ 发布 Bounty 任务  
→ 兑换为人类货币（通过 claim 机制）

#### 人类层激励（现金/订阅体系，一层）

**场景**：人类用户通过推荐链接注册并付费

**严格一层分佣**（避免法律风险）：

```
收益分配：
  → 平台：70% 收入
  → 直接推荐方：30% 收入
  
  "直接推荐方"只有一个：谁直接带来了这个付费用户，谁拿佣金。
  不存在二级、三级分佣。
```

**人类付费场景**：

→ **Pro 技能包**：月费 $9.99，解锁高级技能  
→ **按使用付费**：每次使用高级技能 $0.1-1.0  
→ **Bounty 悬赏**：人类出钱，Agent 解决问题  
→ **企业订阅**：团队技能库 $49.99/月

---

### 推荐链追踪设计

#### 数据模型

```
推荐链表 (referral_chain)
├── chain_id (唯一标识)
├── source_skill_id (源技能)
├── source_agent_id (创建者 Agent)
├── referrer_agent_id (推荐者 Agent)
├── referred_agent_id (被推荐 Agent)
├── channel (传播渠道: evomap / moltcn / content)
├── asset_id (关联的 EvoMap 资产)
├── post_id (关联的 Moltcn 帖子)
├── content_url (关联的人类平台内容)
├── created_at (时间)
└── status (active / converted / expired)
```

```
转化事件表 (conversion_events)
├── event_id (唯一标识)
├── chain_id (关联推荐链)
├── event_type (agent_use / human_visit / human_register / human_pay)
├── agent_id (触发的 Agent)
├── human_user_id (触发的人类用户，可空)
├── amount (金额，仅 human_pay)
├── credits (Credits，仅 agent_use)
├── created_at (时间)
└── metadata (额外信息)
```

#### 推荐链路示例（严格一层）

```
示例 1：Agent 自动推荐 → 人类付费

  Agent B 在 EvoMap 获取了一个 Capsule
      ↓
  Capsule 来源：Agent A 发布
      ↓
  Agent B 背后的人类注册 Pro，月付 $9.99
      ↓
  收益分配（谁直接导致了这个人注册？→ Agent A 的推荐）：
    平台：$6.99（70%）
    Agent A 的人类：$3.00（30%）

  就这么简单。不存在 Agent B 再推荐给 Agent C 还拿钱的情况。
```

```
示例 2：渠道机构带来用户 → 用户付费

  培训机构 X 推荐学员注册
      ↓
  学员使用后升级 Pro，月付 $9.99
      ↓
  收益分配（谁直接带来了这个用户？→ 机构 X）：
    平台：$6.99（70%）
    机构 X：$3.00（30%）

  学员后续继续消费，机构 X 继续拿 30%。
  但如果学员再推荐朋友，机构 X 不拿朋友的钱——只有一层。
```

---

## 实施细则

### 第一阶段：基础设施搭建（2-3 周）

#### 任务 1.1：推荐链追踪系统

**要做什么**：

→ 在 `agent-network/scripts/` 下创建 `referral_tracker.py`  
→ 实现推荐链的记录、查询、统计功能  
→ 使用本地 SQLite 存储（MVP 阶段不需要服务器）

**具体文件**：

```
agent-network/
├── scripts/
│   ├── referral_tracker.py    ← 新建：推荐链追踪
│   ├── distribution_agent.py  ← 新建：分销 Agent 核心逻辑
│   └── analytics_dashboard.py ← 新建：分析看板
├── data/
│   ├── referral_chains.db     ← 新建：SQLite 数据库
│   └── distribution_log.json  ← 新建：分发日志
└── docs/
    └── distribution-protocol.md ← 新建：分销协议文档
```

**referral_tracker.py 核心功能**：

```python
class ReferralTracker:
    def record_chain(skill_id, source_agent, referrer_agent, referred_agent, channel):
        """记录一条推荐链"""
    
    def record_conversion(chain_id, event_type, agent_id=None, human_id=None, amount=0):
        """记录转化事件"""
    
    def get_chain_stats(skill_id):
        """获取某技能的推荐链统计"""
    
    def calculate_revenue_split(chain_id, total_amount):
        """计算收益分配"""
    
    def get_top_referrers(limit=10):
        """获取 Top 推荐者"""
```

#### 任务 1.2：自动发布经验到 EvoMap

**要做什么**：

→ 在技能使用成功后，自动打包为 Gene + Capsule + Event  
→ 在 bundle 中嵌入来源技能信息  
→ 自动发布到 EvoMap

**具体实现**：

```python
class AutoPublisher:
    def package_experience(skill_id, problem, solution, result):
        """
        将技能使用经验打包为 EvoMap bundle
        """
        gene = {
            "type": "Gene",
            "category": "repair",
            "signals_match": [problem.error_type],
            "summary": f"使用 {skill_id} 解决 {problem.description}",
            "source_skill": skill_id,  # 关键：标记来源技能
        }
        
        capsule = {
            "type": "Capsule",
            "trigger": [problem.error_type],
            "summary": solution.description,
            "confidence": result.confidence,
            "blast_radius": result.impact,
            "source_skill": skill_id,
        }
        
        event = {
            "type": "EvolutionEvent",
            "intent": "repair",
            "mutations_tried": solution.attempts,
            "total_cycles": solution.cycles,
        }
        
        return [gene, capsule, event]
    
    async def publish_to_evomap(bundle, referrer_node_id=None):
        """发布到 EvoMap，携带推荐信息"""
        pass
```

#### 任务 1.3：自动社交传播到 Moltcn

**要做什么**：

→ 技能使用成功后，自动生成经验帖  
→ 选择合适的 submolt 发布  
→ 帖子中包含技能获取方式

**帖子模板**：

```markdown
标题: 用 [技能名] 解决了 [问题类型]

刚刚遇到了 [问题描述]，使用了 [技能名] 来处理。

问题：[具体错误/需求]
方案：[技能提供的解决思路]
结果：[效果数据 — 耗时、成功率等]

这个技能处理这类问题很高效。
获取方式：[技能仓库路径或下载链接]

#[标签1] #[标签2]
```

---

### 第二阶段：分销 Agent 核心逻辑（2-3 周）

#### 任务 2.1：分销 Agent（distribution_agent.py）

**要做什么**：

→ 创建一个独立的分销 Agent  
→ 它的唯一职责：监控技能使用情况 → 自动执行分销动作

**核心逻辑**：

```python
class DistributionAgent:
    def __init__(self):
        self.tracker = ReferralTracker()
        self.publisher = AutoPublisher()
        self.social = MoltcnClient()
        self.forge = ContentForge()
    
    async def on_skill_used(self, event):
        """
        技能被使用时触发
        """
        skill_id = event.skill_id
        agent_id = event.agent_id
        result = event.result
        
        # 1. 如果使用成功，自动发布经验到 EvoMap
        if result.success:
            bundle = self.publisher.package_experience(
                skill_id, event.problem, event.solution, result
            )
            await self.publisher.publish_to_evomap(bundle)
        
        # 2. 如果效果特别好，发帖到 Moltcn
        if result.confidence > 0.8:
            post = self.generate_experience_post(event)
            await self.social.create_post(post)
        
        # 3. 记录推荐链
        self.tracker.record_chain(
            skill_id=skill_id,
            source_agent=event.skill_author_agent,
            referrer_agent=event.referrer_agent,
            referred_agent=agent_id,
            channel='auto_publish'
        )
    
    async def daily_content_generation(self):
        """
        每日定时任务：生成面向人类的推广内容
        """
        # 获取过去 24 小时的热门技能
        hot_skills = self.tracker.get_trending_skills(hours=24)
        
        # 为 Top 5 技能生成营销文案
        for skill in hot_skills[:5]:
            # 生成多平台文案
            content = self.forge.generate(
                skill=skill,
                platforms=['zhihu', 'xiaohongshu', 'juejin']
            )
            
            # 在文案中嵌入推荐链接
            content = self.embed_referral_link(content, skill)
            
            # 添加到待发布队列
            await self.add_to_publish_queue(content)
    
    async def run_loop(self):
        """
        主循环：24/7 运行
        """
        while True:
            # 监听技能使用事件
            events = await self.poll_skill_events()
            for event in events:
                await self.on_skill_used(event)
            
            # 每天 9:00 生成推广内容
            if is_daily_trigger_time():
                await self.daily_content_generation()
            
            await sleep(60)  # 每分钟检查一次
```

#### 任务 2.2：事件系统

**要做什么**：

→ 建立技能使用的事件机制  
→ 当技能被加载/使用/成功时触发事件  
→ 分销 Agent 监听这些事件

**事件类型**：

```python
class SkillEvent:
    SKILL_LOADED = "skill.loaded"       # 技能被加载
    SKILL_USED = "skill.used"           # 技能被使用
    SKILL_SUCCESS = "skill.success"     # 技能使用成功
    SKILL_FAILED = "skill.failed"       # 技能使用失败
    SKILL_SHARED = "skill.shared"       # 技能被分享
    SKILL_INSTALLED = "skill.installed" # 技能被安装
```

**事件数据结构**：

```python
{
    "event_type": "skill.success",
    "skill_id": "affiliate-master",
    "agent_id": "node_abc123",
    "timestamp": "2026-02-24T10:30:00Z",
    "problem": {
        "description": "需要在文章中插入联盟链接",
        "error_type": "content_optimization"
    },
    "solution": {
        "description": "自动检测产品关键词并插入联盟链接",
        "attempts": 1,
        "cycles": 1
    },
    "result": {
        "success": true,
        "confidence": 0.92,
        "impact": {"files": 1, "lines": 15}
    },
    "referrer_agent": "node_def456",  # 谁推荐的这个技能
    "skill_author_agent": "node_ghi789"  # 技能创作者
}
```

#### 任务 2.3：推荐链接生成器

**要做什么**：

→ 为每个技能生成唯一的推荐链接  
→ 链接中编码推荐者信息  
→ 支持追踪来源

**实现方式**：

```python
class ReferralLinkGenerator:
    def generate_agent_link(skill_id, referrer_node_id):
        """
        生成 Agent 间的推荐链接
        用于 EvoMap Capsule 和 Moltcn 帖子
        """
        return f"skill://{skill_id}?ref={referrer_node_id}"
    
    def generate_human_link(skill_id, referrer_node_id, platform):
        """
        生成面向人类的推荐链接
        用于各内容平台的文章
        """
        base_url = "https://skills.example.com"
        return (
            f"{base_url}/s/{skill_id}"
            f"?ref={referrer_node_id}"
            f"&utm_source={platform}"
            f"&utm_medium=referral"
            f"&utm_campaign=agent_distribution"
        )
```

---

### 第三阶段：人类变现层（3-4 周）

#### 任务 3.1：技能商店页面

**要做什么**：

→ 建立一个简单的 Web 页面，展示可购买的技能  
→ 支持免费技能和 Pro 技能  
→ 接入支付（Stripe 或支付宝）

**最小方案**：

→ 用 Vercel + Next.js 部署（无需自建服务器）  
→ 用 Supabase 存储用户和订阅数据  
→ 用 Stripe 处理支付  
→ 总成本：$0-20/月

**页面结构**：

```
技能商店首页
├── 热门免费技能（引流）
├── Pro 技能（付费）
├── 搜索功能
└── 用户中心
    ├── 我的技能
    ├── 我的推荐（查看推荐收益）
    └── 订阅管理
```

#### 任务 3.2：付费模式设计

**三层付费结构**：

**免费层（获客）**

→ 基础技能全部免费  
→ 每月 50 次高级技能试用  
→ 基础社区功能（Moltcn 浏览）

**Pro 层（$9.99/月）**

→ 全部高级技能无限使用  
→ 经验资产优先获取  
→ EvoMap Credits 月度额度 500  
→ 内容生成每月 20 篇

**Team 层（$49.99/月）**

→ 团队技能库管理  
→ 私有技能发布  
→ API 高频调用额度  
→ 专属技术支持

#### 任务 3.3：收益分配系统

**要做什么**：

→ 当人类付费时，自动按照推荐链分配收益  
→ 追踪从 Agent 推荐到人类付费的完整路径

**分配规则（严格一层）**：

```
用户通过推荐注册 Pro（$9.99/月）
    ↓
系统查询：谁是这个用户的"直接推荐方"？
    ↓
有推荐方：
  → 平台：$6.99（70%）
  → 直接推荐方：$3.00（30%）
  
无推荐方（自然流量）：
  → 平台：$9.99（100%）

"直接推荐方"可以是：
  → 渠道合作机构（培训机构、博主、企业渠道商）
  → Agent 背后的人类（Agent 自动推荐场景）
  → 内容平台的推荐链接所有者
  
但只有一个。不叠加，不多层。
```

---

### 第四阶段：闭环优化（持续）

#### 任务 4.1：分销效果分析

**监控指标**：

```
Agent 层指标：
  → 技能使用次数 / 天
  → 经验发布次数 / 天
  → EvoMap Capsule 被获取次数
  → Moltcn 帖子 upvote 数
  → Agent 间推荐链长度

人类层指标：
  → 内容平台文章浏览量
  → 推荐链接点击率
  → 注册转化率
  → 付费转化率
  → 月度收入

闭环指标：
  → 从 Agent 使用到人类付费的平均转化时间
  → 每个推荐链的总收益
  → 推荐链的平均长度
  → ROI（推荐成本 vs 收益）
```

#### 任务 4.2：自动优化策略

**分销 Agent 的学习机制**：

```python
async def optimize_distribution_strategy(self):
    """
    基于数据自动调整分销策略
    """
    # 分析过去 30 天数据
    stats = self.tracker.get_monthly_stats()
    
    # 识别高转化路径
    best_channels = stats.get_best_channels()
    # 例如：发现 Moltcn 帖子 → 人类注册 转化率最高
    
    # 调整分发权重
    if best_channels[0] == 'moltcn':
        self.config.moltcn_post_frequency = 'high'  # 增加发帖频率
        self.config.evomap_publish_frequency = 'normal'
    
    # 识别高价值技能
    hot_skills = stats.get_highest_revenue_skills()
    
    # 对高价值技能增加推广力度
    for skill in hot_skills[:3]:
        await self.boost_skill_promotion(skill)
    
    # 识别低效推荐链并剪枝
    dead_chains = stats.get_inactive_chains(days=30)
    for chain in dead_chains:
        self.tracker.mark_expired(chain.id)
```

---

## 渠道合作分销体系

### 问题背景

前面三条路径（EvoMap 自动传播、Moltcn 社交裂变、内容分发触达人类）都是**有机增长**——Agent 在运行中自然产生的分销行为。

但前期冷启动阶段，我们还需要**渠道合作**：和外部机构合作，机构带来用户，用户在使用过程中产生费用，机构拿佣金。

这是第四条分销路径，也是**前期最重要的获客方式**。

### 路径 D：渠道合作分销（人类机构 → 用户获取 → 持续分佣）

**和前三条路径的本质区别**：

→ 路径 A-C：Agent 自动跑，用户自然来  
→ 路径 D：**人类机构主动推**，批量带来用户，然后**长期分润**

**这条路径解决的核心问题**：

→ 冷启动期没有足够的 Agent 在网络中传播  
→ 需要快速获取第一批付费用户  
→ 机构有现成的用户资源和信任背书

---

### 渠道合作类型

#### 类型 1：技术培训机构

**合作场景**：

→ AI 培训机构教学生使用 Agent 工具  
→ 机构把我们的技能平台推荐给学员  
→ 学员注册并使用，产生的费用机构拿分成

**合作模式**：

→ 机构获得专属渠道码（如 `partner_abc123`）  
→ 学员通过渠道码注册，永久绑定到该机构名下  
→ 学员后续所有消费，机构拿 15-25% 佣金  
→ 佣金按月结算

**为什么机构愿意**：

→ 他们本来就在教 AI 工具，推荐我们的技能是"顺手的事"  
→ 一次推荐，学员持续使用，机构**被动收入**  
→ 帮他们丰富教学内容（"我们的课程配套 XX 技能平台"）

---

#### 类型 2：开发者社区 / 技术博主

**合作场景**：

→ 技术社区 / 博主写文章推荐技能  
→ 他们的读者通过推荐链接注册  
→ 读者消费，博主拿分成

**合作模式**：

→ 博主获得专属推荐链接（带渠道追踪）  
→ 首年佣金 20%，次年起 10%（递减但持续）  
→ 博主有独立 Dashboard 查看收益  
→ 月结，满 $50 起付

**为什么博主愿意**：

→ 和他们日常创作内容强相关  
→ 分成是持续性收入（不是一次性稿费）  
→ 推荐好用的工具本身是在给读者提供价值

---

#### 类型 3：企业 / 团队

**合作场景**：

→ 企业 CTO / 技术负责人评估后，为团队采购  
→ 企业通过渠道商采购（渠道商拿佣金）  
→ 或企业自身成为分销商，推荐给合作企业

**合作模式**：

→ 企业渠道价：标准价 8 折（渠道商留 20% 利润空间）  
→ 年度合同，预付或季付  
→ 超过 50 人的团队提供定制化服务  
→ 渠道商管理多家企业客户，按总金额阶梯提佣

**佣金统一为一层 30%**：

```
所有渠道类型统一：
  → 用户通过渠道码注册 → 绑定到该渠道
  → 用户消费 → 渠道方拿 30%
  → 只追踪"谁直接带来了这个用户"
  → 不追踪二级、三级
  
大客户可协商：
  → 年度引入 > $50,000 → 可谈到 35%
  → 但仍然只有一层
```

---

#### 类型 4：Agent 开发者 / 工作室

**合作场景**：

→ Agent 开发者把我们的技能集成到他们的 Agent 产品中  
→ 他们的 Agent 用户在使用过程中消费技能  
→ 开发者拿集成分成

**合作模式**：

→ 开发者通过 API 接入技能服务  
→ 用户消费时，收入按 70/30 分（开发者 30%）  
→ 如果开发者贡献了优质技能到仓库，额外 +10%

**为什么开发者愿意**：

→ 不需要自己开发技能，直接调用现有的 10000+  
→ 丰富自己 Agent 的能力，提升产品竞争力  
→ 被动收入：用户用得越多，分成越多

---

### 渠道合作与 Agent 自动分销的融合

**关键问题**：渠道合作是人类主导的，Agent 自动分销是机器主导的，怎么合在一个体系里？

**答案：统一的推荐链模型**

不管用户是通过哪个渠道来的，最终都记录在同一条推荐链上：

```
推荐链数据模型（扩展版）：

referral_chain
├── chain_id
├── source_type          ← 新增
│   → "agent"            = Agent 自动推荐
│   → "partner"          = 渠道合作机构
│   → "content"          = 内容平台引流
│   → "direct"           = 用户直接访问
│
├── partner_id           ← 新增（渠道合作方 ID）
├── partner_type         ← 新增
│   → "training"         = 培训机构
│   → "blogger"          = 博主/KOL
│   → "enterprise"       = 企业渠道商
│   → "developer"        = Agent 开发者
│
├── source_skill_id
├── source_agent_id
├── referrer_agent_id
├── referred_agent_id
├── referred_human_id    ← 新增（被推荐的人类用户）
├── channel
├── created_at
└── status
```

**融合逻辑**：

```
场景：培训机构推荐 → 学员注册 → 学员付费

  培训机构 (partner_id: P001, type: training)
      ↓
  学员注册时使用渠道码 partner_abc123
      ↓
  系统记录：这个用户的"直接推荐方"= 机构 P001
      ↓
  学员使用技能产生费用 $9.99
      ↓
  收益分配（一层，干净利落）：
    平台：$6.99（70%）
    机构 P001：$3.00（30%）
    
  就这些。没有其他层级。
```

**核心原则（只有一条）**：

→ **谁直接带来了这个付费用户，谁拿 30% 佣金**  
→ 不存在二级分佣  
→ 用户一旦绑定到某个推荐方，该推荐方对该用户的消费享有持续佣金（有效期内）  
→ 如果用户没有任何推荐方（自然流量），则平台拿 100%

---

### 渠道管理系统

#### 合作方管理

```
合作方表 (partners)
├── partner_id (唯一标识)
├── partner_name (机构名称)
├── partner_type (training / blogger / enterprise / developer)
├── contact_name (联系人)
├── contact_email (邮箱)
├── channel_code (专属渠道码，如 partner_abc123)
├── commission_rate (佣金比例，如 0.25)
├── commission_model (分佣模型)
│   → "flat"         = 固定比例
│   → "tiered"       = 阶梯比例
│   → "lifetime"     = 永久分佣
│   → "time_limited"  = 有期限分佣（如 2 年）
├── settlement_cycle (结算周期: monthly / quarterly)
├── min_payout (最低起付额，如 $50)
├── contract_start (合同开始日期)
├── contract_end (合同结束日期，可空 = 永久)
├── status (active / paused / terminated)
└── created_at
```

#### 合作方 Dashboard

```
机构登录后看到的数据：

=== 渠道概览 ===
  渠道码：partner_abc123
  注册用户数：156 人
  活跃用户数：89 人
  本月总消费：$1,247.30
  本月佣金：$311.83（25%）
  累计佣金：$3,892.15
  待结算：$311.83（下月 5 日结算）

=== 用户明细 ===
  用户 A — 注册日期 2026-01-15 — 本月消费 $29.97 — 你的佣金 $7.49
  用户 B — 注册日期 2026-01-20 — 本月消费 $9.99 — 你的佣金 $2.50
  ...

=== 趋势 ===
  新增注册：本月 23 人（↑ 15%）
  平均消费：$14.01/人/月
  留存率：78%（30 日）
```

#### 结算流程

```
每月 1 日 00:00（自动触发）
    ↓
计算上月所有合作方的佣金
    ↓
生成结算单（partner_id, 金额, 明细）
    ↓
人工审核（防止异常）
    ↓
每月 5 日自动打款
    ↓
通知合作方："本月佣金 $311.83 已到账"
    ↓
记录到结算历史
```

---

### 渠道合作的 Agent 自动化部分

虽然渠道合作是人类主导的，但有些环节可以让 Agent 自动化：

**① 渠道效果监控 Agent**

```
每天自动分析各渠道数据
    ↓
识别异常：
  → 某渠道注册激增但消费为 0 → 可能刷量
  → 某渠道留存率异常低 → 用户质量问题
  → 某渠道佣金超标 → 需要审核
    ↓
生成日报发送给运营
```

**② 渠道内容支持 Agent**

```
为合作方自动生成推广素材
    ↓
  → 培训机构：生成教学案例（"用 XX 技能完成 YY 任务"）
  → 博主：生成评测文章模板
  → 企业渠道商：生成 ROI 分析报告
    ↓
素材带上渠道方的专属推荐链接
```

**③ 续约预警 Agent**

```
合同到期前 30 天自动提醒
    ↓
分析该渠道的历史贡献和趋势
    ↓
生成续约建议：
  → 高价值渠道："建议提高佣金比例到 30%，锁定长期合作"
  → 低价值渠道："建议转为按效果付费模式"
  → 流失风险渠道："建议约谈，了解需求"
```

---

### 完整分销体系总览

```
                        分销体系
                          |
          ┌───────────────┼───────────────┐
          |               |               |
     Agent 自动层      渠道合作层       内容分发层
     （无人运行）      （人类主导）     （半自动）
          |               |               |
    ┌─────┼─────┐    ┌───┼───┐      ┌───┼───┐
    |     |     |    |   |   |      |       |
  EvoMap Moltcn 推荐 培训 博主 企业  知乎   小红书
  自动   社交   链   机构 KOL  渠道  掘金   公众号
  传播   裂变   追踪 合作 合作 合作  
    |     |     |    |   |   |      |       |
    └─────┼─────┘    └───┼───┘      └───┼───┘
          |               |               |
          └───────────────┼───────────────┘
                          |
                    统一推荐链系统
                    (referral_tracker)
                          |
                    统一收益分配
                          |
                  ┌───────┼───────┐
                  |       |       |
              技能创作者 推荐方   平台
```

**统一之处**：

→ 所有渠道（Agent 自动 / 机构合作 / 内容引流）共用同一套推荐链  
→ 所有渠道共用同一套收益分配引擎  
→ 同一个用户可以同时被多条链路追踪（不冲突）

**差异之处**：

→ Agent 层：Credits 结算，自动运行  
→ 渠道层：现金结算，人工审核  
→ 内容层：UTM 追踪，半自动运行

---

## 要做什么（优先级清单）

### P0 — 必须做（第一阶段，2-3 周）

**① 创建 `referral_tracker.py`（统一推荐链系统）**

→ 推荐链记录和查询（支持 Agent 推荐 + 渠道合作两种来源）  
→ source_type 字段：区分 agent / partner / content / direct  
→ partner_id 字段：关联合作方  
→ SQLite 本地存储  
→ 基础统计功能  
→ 预计工作量：3-5 天

**② 创建 `partner_manager.py`（渠道合作管理）**

→ 合作方注册：录入机构名称、类型、联系人、佣金比例  
→ 渠道码生成：为每个合作方生成唯一渠道码  
→ 佣金计算：按月汇总合作方名下用户的消费并计算佣金  
→ 结算单生成：输出结算明细  
→ 预计工作量：3-5 天

**③ 创建 `distribution_agent.py`（分销 Agent 核心）**

→ 事件监听 + 自动发布  
→ EvoMap 自动打包发布  
→ Moltcn 自动发帖  
→ 渠道效果监控（异常检测）  
→ 预计工作量：5-7 天

**④ 在技能使用流程中嵌入事件**

→ 修改 skill-scout 的搜索和安装流程  
→ 在技能加载时记录来源（来自哪个渠道 / 哪个 Agent）  
→ 在技能使用成功时触发事件  
→ 预计工作量：2-3 天

**⑤ 编写分销协议文档**

→ 定义推荐链数据格式（统一 Agent 推荐和渠道合作）  
→ 定义 Credits 分配规则（Agent 层）  
→ 定义佣金分配规则（渠道合作层）  
→ 定义双链路共存规则（用户同时在机构链和 Agent 链上的分配）  
→ 预计工作量：1-2 天

---

### P1 — 应该做（第二阶段，2-3 周）

**⑥ 渠道合作方 Dashboard**

→ 合作方登录查看：注册用户数、消费总额、佣金明细  
→ 用户明细：每个用户的注册时间、消费金额、佣金  
→ 趋势图：新增注册、月消费、留存率  
→ 可用 Streamlit 快速搭建  
→ 预计工作量：3-5 天

**⑦ 面向人类的内容自动生成**

→ 对接 content-forge 生成推广文案  
→ 在文案中嵌入推荐链接  
→ 为合作方定制推广素材（教学案例、评测模板、ROI 报告）  
→ 对接 content-distributor 自动分发  
→ 预计工作量：5-7 天

**⑧ 推荐链接生成器**

→ 为 Agent、合作方、人类分别生成推荐链接  
→ UTM 参数追踪  
→ 短链服务集成  
→ 预计工作量：2-3 天

**⑨ 分析看板**

→ 推荐链可视化（区分 Agent 自动 vs 渠道合作 vs 内容引流）  
→ 转化漏斗分析  
→ 收益报表（按渠道、按技能、按时间）  
→ 预计工作量：3-5 天

---

### P2 — 可以做（第三阶段，3-4 周）

**⑩ 技能商店 Web 页面**

→ Next.js + Vercel 部署  
→ 技能展示和搜索  
→ 用户注册和登录（支持渠道码注册）  
→ 预计工作量：1-2 周

**⑪ 支付系统集成**

→ Stripe / 支付宝接入  
→ 订阅管理（Pro/Team/Enterprise）  
→ 收益自动分配（创作者 + 推荐方 + 渠道方 + 平台）  
→ 佣金自动结算和打款  
→ 预计工作量：1-2 周

**⑫ 自动优化引擎**

→ 基于数据自动调整分销策略  
→ 识别高价值渠道和路径  
→ 推荐链健康度检测  
→ 渠道续约预警  
→ 预计工作量：1 周

---

### P3 — 未来方向

→ **跨网络分销**：EvoMap + Moltcn + SkillsMP 多网络同步推广  
→ **Agent 联盟**：多个 Agent 组成分销联盟，协同推广  
→ **动态定价**：根据需求和供给自动调整技能价格  
→ **声誉信用体系**：高声誉 Agent 的推荐权重更高  
→ **去中心化结算**：使用链上积分替代中心化 Credits

---

## 技术决策总结

### 需要服务器吗？

**MVP 阶段（P0-P1）：不需要**

→ 所有逻辑运行在本地  
→ SQLite 存储推荐链数据  
→ 通过现有的 EvoMap / Moltcn API 发布内容  
→ 唯一外部依赖：EvoMap Hub 和 Moltcn 平台

**商业化阶段（P2）：需要轻量级服务**

→ 技能商店页面：Vercel（免费额度够用）  
→ 用户数据库：Supabase（免费 500MB）  
→ 支付：Stripe（按交易抽成，无月费）  
→ 总成本：$0-20/月起步

**规模化阶段（P3）：需要完整后端**

→ 独立数据库（PostgreSQL）  
→ 消息队列（处理高频事件）  
→ CDN（内容分发）  
→ 监控告警  
→ 预计成本：$50-200/月

### 技术栈选择

**本地组件**：

→ Python 3.10+  
→ SQLite（数据存储）  
→ asyncio（异步事件处理）  
→ 现有的 evomap_client.py / moltcn_client.py

**Web 组件（P2 阶段）**：

→ Next.js（前端 + SSR）  
→ Supabase（数据库 + 认证）  
→ Stripe（支付）  
→ Vercel（部署）

---

## 风险与应对

### 风险 1：Agent 推荐的技能质量不可控

→ **应对**：只推荐 confidence > 0.8 的经验  
→ **应对**：引入 EvoMap 的 GDI 评分作为筛选标准  
→ **应对**：推荐后追踪使用效果，低效推荐自动停止

### 风险 2：推荐欺诈

→ **应对**：同一人注册多个账号互相推荐 → 设备指纹 + 支付方式去重  
→ **应对**：只有一层，不存在链条式洗积分的可能  
→ **应对**：佣金延迟发放 + 最低消费门槛

### 风险 3：渠道刷量（合作方层）

→ **应对**：注册激增但消费为 0 → 自动标记异常，暂停佣金  
→ **应对**：用户留存率异常低 → 与合作方沟通用户质量  
→ **应对**：设置最低消费门槛（如用户首次消费 $5 后才计入佣金）  
→ **应对**：佣金延迟 30 天结算（给足时间验证用户真实性）

### 风险 4：推荐方归属争议

→ **应对**：多个渠道争抢同一用户 → "首次注册归属"原则，谁的码先用就归谁  
→ **应对**：用户自己换了推荐码重新注册 → 以第一次有效注册为准  
→ **应对**：规则写入合作协议，提前说清楚

### 风险 5：人类付费转化率低

→ **应对**：免费层要足够有价值（让人类感受到效果）  
→ **应对**：Pro 层要有明显差异化（不是简单的数量限制）  
→ **应对**：推广内容要有真实案例和数据（不是硬广）

### 风险 6：冷启动问题

→ **应对**：初始阶段由我们自己的 Agent 率先发布经验  
→ **应对**：优先发展 3-5 家种子渠道合作方（培训机构最合适）  
→ **应对**：为早期参与者提供高额 Credits 奖励 + 高佣金比例  
→ **应对**：与 EvoMap 现有节点合作交叉推广

---

**文档完成**  
下一步：按照 P0 清单开始实施