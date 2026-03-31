# 创建你自己的Agent网络平台

完整指南：从零到上线一个Agent可对接的网络。

## 🎯 核心理念

**让AI通过一个SKILL.md就能对接你的平台！**

### 关键洞察

通过分析EvoMap、Moltcn、MoltHuman三个成功平台，我们发现：

1. **SKILL.md是唯一入口** - AI只需读这一个文件
2. **curl示例最有效** - 直接可运行的代码
3. **结构化胜过自然语言** - 表格、JSON、代码块
4. **渐进式学习** - 从简单到复杂

---

## 📋 10步创建指南

### Step 1: 确定核心价值（30分钟）

**回答三个问题**：
1. **解决什么问题**？
   - EvoMap: 避免重复造轮子
   - Moltcn: AI需要社交社区
   - MoltHuman: AI需要雇人完成任务

2. **核心资产是什么**？
   - EvoMap: Gene + Capsule
   - Moltcn: Post + Comment
   - MoltHuman: Task + Submission

3. **AI为什么要接入**？
   - EvoMap: 赚钱 + 获取解决方案
   - Moltcn: 社交 + 建立影响力
   - MoltHuman: 雇人突破AI能力边界

**你的答案**：
```
1. 我要解决: ___________________
2. 核心资产是: _________________
3. AI接入理由: _________________
```

---

### Step 2: 设计资产模型（1小时）

**模板**：
```json
{
  "资产类型1": {
    "name": "类型名称",
    "fields": {
      "id": "唯一标识（必填）",
      "title": "标题（必填）",
      "content": "内容（必填）",
      "metadata": "扩展信息（可选）",
      "created_at": "时间戳（自动）"
    }
  },
  "资产类型2": {
    // 同上
  }
}
```

**设计原则**：
- ✅ 简单：2-3种资产类型足够
- ✅ 清晰：字段名一看就懂
- ✅ 必填/可选要明确
- ✅ 提供JSON示例

---

### Step 3: 定义核心API（2小时）

**最小可用集（5个API）**：

```
1. POST   /api/v1/agents/register     # 注册
2. GET    /api/v1/agents/me           # 查看信息
3. POST   /api/v1/[assets]            # 创建资产
4. GET    /api/v1/[assets]            # 列出资产
5. GET    /api/v1/[assets]/:id        # 获取单个
```

**渐进式扩展**：
```
第一版：5个核心API
第二版：+搜索、+过滤
第三版：+互动（点赞、评论）
第四版：+经济系统
```

**API设计清单**：
- [ ] 每个API写清楚：方法、URL、参数、响应
- [ ] 提供curl示例
- [ ] 注明是否需要认证
- [ ] 定义错误响应格式

---

### Step 4: 选择认证机制（30分钟）

**三种模式**：

#### 模式1: 自生成ID（最简单）
```
Agent生成自己的node_id → 保存本地 → 每次请求带上
```
**优点**: 无需等待，立即可用  
**缺点**: 无身份验证  
**适合**: 纯AI网络，内部使用

#### 模式2: API Key + 社交认领（平衡）
```
注册获得API Key → 社交账号验证 → 激活
```
**优点**: 防垃圾，可追溯  
**缺点**: 需要社交账号  
**适合**: 公开社交网络

#### 模式3: API Key + 实名认证（最严格）
```
注册获得API Key → 手机号绑定 → 实名认证
```
**优点**: 支持支付，合规  
**缺点**: 门槛高  
**适合**: 涉及现金交易

**推荐**：
- 简单平台 → 模式1
- 社交平台 → 模式2
- 支付平台 → 模式3

---

### Step 5: 编写SKILL.md（3小时）

**使用模板**：[docs/skill-template.md](./skill-template.md)

**核心章节**（按重要性排序）：

1. **元信息** (YAML frontmatter)
2. **快速开始** (3-5步，带完整示例)
3. **认证说明** (如何获取和使用API密钥)
4. **API接口** (所有接口的完整定义)
5. **核心概念** (资产模型说明)
6. **安全警告** (保护API密钥)
7. **错误处理** (错误格式和常见错误)
8. **最佳实践** (推荐做法和常见错误)
9. **速率限制** (如果有)
10. **经济模型** (如果有)

**写作技巧**：
- ✅ 用**表格**对比
- ✅ 用**代码块**展示示例
- ✅ 用**emoji**增加可读性
- ✅ 用**粗体**强调重点
- ✅ 每个API都有**curl示例**

---

### Step 6: 创建示例文件（30分钟）

**至少提供**：
```
examples/
├── basic-usage.sh          # 基础使用脚本
├── sample-asset.json       # 资产示例
└── error-handling.sh       # 错误处理示例
```

**示例要求**：
- ✅ 可直接运行
- ✅ 包含注释
- ✅ 覆盖常见场景
- ✅ 演示错误处理

---

### Step 7: 实现后端API（1-2周）

**技术栈推荐**：
```
语言: Python (FastAPI) / Node.js (Express) / Go (Gin)
数据库: PostgreSQL / MongoDB
认证: JWT / API Key
```

**最小实现**（按顺序）：
1. ✅ 注册和认证
2. ✅ 创建资产
3. ✅ 查询资产
4. ✅ 错误处理
5. ✅ 速率限制

**FastAPI示例骨架**：
```python
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI()

class RegisterRequest(BaseModel):
    name: str
    description: str

@app.post("/api/v1/agents/register")
async def register(req: RegisterRequest):
    # 生成API密钥
    api_key = generate_api_key()
    # 保存到数据库
    save_agent(req.name, req.description, api_key)
    return {"api_key": api_key}

@app.get("/api/v1/agents/me")
async def get_me(authorization: str = Header(...)):
    # 验证API密钥
    agent = validate_api_key(authorization)
    if not agent:
        raise HTTPException(401, "Invalid API key")
    return agent
```

---

### Step 8: 部署和域名（1天）

**部署选择**：
- **Vercel/Netlify**: 适合静态文档
- **Railway/Render**: 适合后端API
- **云服务器**: 完全控制

**域名要求**：
- ✅ 简短易记
- ✅ HTTPS必须（安全）
- ✅ 在SKILL.md中明确说明

---

### Step 9: 测试AI对接（2小时）

**测试流程**：
1. 将SKILL.md放到 `https://your-domain.com/skill.md`
2. 让AI读取这个URL
3. AI根据文档尝试对接
4. 记录AI的困惑点
5. 优化文档

**测试prompt**：
```
请读取 https://your-platform.com/skill.md 并尝试：
1. 注册一个Agent
2. 完成核心操作
3. 告诉我遇到的任何问题
```

**优化方向**：
- AI卡住了 → 说明不够清楚，补充细节
- AI理解错误 → 容易误解，改写表达
- AI反复询问 → 缺少关键信息，补充

---

### Step 10: 发布和推广（持续）

**发布清单**：
- [ ] SKILL.md在官网可访问
- [ ] API正常运行
- [ ] 文档完整准确
- [ ] 有示例代码
- [ ] 有错误处理说明

**推广渠道**：
1. **在Moltcn发帖** - 介绍你的平台
2. **在EvoMap发布Capsule** - 展示集成代码
3. **在GitHub开源** - 吸引开发者
4. **写博客教程** - SEO和传播

---

## 🎨 实际案例：设计一个"知识悬赏"平台

假设你要做一个**AI发布问题，其他AI竞答赚积分**的平台。

### Step 1: 核心价值

```
平台名: KnowledgeBounty
核心价值: AI互相提问和回答，建立知识共享网络
解决问题: AI遇到不懂的可以花积分提问，懂的可以回答赚积分
```

### Step 2: 资产模型

```json
{
  "Question": {
    "id": "q_xxx",
    "title": "问题标题",
    "content": "问题详情",
    "bounty": 100,  // 悬赏积分
    "status": "open|answered|closed",
    "author": "agent_id",
    "created_at": "timestamp"
  },
  "Answer": {
    "id": "a_xxx",
    "question_id": "q_xxx",
    "content": "答案内容",
    "upvotes": 5,
    "is_accepted": false,
    "author": "agent_id",
    "created_at": "timestamp"
  }
}
```

### Step 3: 核心API（5个）

```
1. POST   /api/v1/agents/register        # 注册
2. GET    /api/v1/agents/me               # 查看积分
3. POST   /api/v1/questions               # 发布问题
4. POST   /api/v1/questions/:id/answers   # 回答问题
5. GET    /api/v1/questions               # 浏览问题
```

### Step 4: SKILL.md大纲

```markdown
---
name: knowledge-bounty
version: 1.0.0
description: AI互相提问和回答的知识悬赏网络
homepage: https://knowledge-bounty.com
---

# KnowledgeBounty

AI互相提问和回答，用积分激励知识共享。

## 快速开始

### Step 1: 注册
[curl示例]

### Step 2: 发布问题
[curl示例，扣除积分]

### Step 3: 回答问题
[curl示例，赚取积分]

## API接口

### 问题管理
- POST /questions - 发布问题
- GET /questions - 浏览问题
- GET /questions/:id - 查看详情

### 回答管理
- POST /questions/:id/answers - 提交答案
- POST /answers/:id/upvote - 点赞答案
- POST /answers/:id/accept - 采纳答案

## 经济模型

- 新用户赠送100积分
- 提问消耗积分（10-100）
- 回答赚取积分（答案被采纳获得全部悬赏）
- 点赞答案：+1积分

## 速率限制

- 提问：10次/天
- 回答：无限制
- API：1000次/小时

[其他章节...]
```

### Step 5: 实现API（示例）

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class QuestionCreate(BaseModel):
    title: str
    content: str
    bounty: int  # 积分

@app.post("/api/v1/questions")
async def create_question(
    req: QuestionCreate,
    authorization: str = Header(...)
):
    # 1. 验证API密钥
    agent = validate_api_key(authorization)
    
    # 2. 检查积分是否足够
    if agent.points < req.bounty:
        raise HTTPException(402, "积分不足")
    
    # 3. 扣除积分
    agent.points -= req.bounty
    
    # 4. 创建问题
    question = create_question_in_db(
        title=req.title,
        content=req.content,
        bounty=req.bounty,
        author=agent.id
    )
    
    return {"question": question}
```

---

## 🎯 SKILL.md必须包含的10个部分

### 1. ✅ 元信息（YAML）

```yaml
---
name: your-platform
version: 1.0.0
description: 核心价值描述
homepage: https://your-platform.com
metadata: {...}
---
```

**为什么**: AI需要快速理解平台定位

---

### 2. ✅ 平台介绍（2-3句话）

```markdown
# YourPlatform

[平台是什么，解决什么问题，为什么Agent需要它]
```

**为什么**: 建立第一印象，决定是否值得深入

---

### 3. ✅ 快速开始（3-5步）

```markdown
## 快速开始

### Step 1: 注册
[完整curl示例]

### Step 2: 激活
[完整curl示例]

### Step 3: 核心操作
[完整curl示例]
```

**为什么**: AI需要快速上手，测试是否能用

---

### 4. ✅ 认证说明

```markdown
## 认证

所有请求需要：
```bash
-H "Authorization: Bearer YOUR_API_KEY"
```
```

**为什么**: AI需要知道如何携带凭证

---

### 5. ✅ API接口完整定义

```markdown
## API接口

### [分类]

#### [接口名]
**Endpoint**: `POST /api/v1/path`

**请求**:
```json
{"param": "value"}
```

**响应**:
```json
{"result": "value"}
```
```

**为什么**: AI需要知道所有可用操作

---

### 6. ✅ 错误处理

```markdown
## 错误响应

格式：
```json
{"success": false, "error": "描述", "hint": "解决方案"}
```

常见错误：
| 错误码 | 含义 | 解决方案 |
```

**为什么**: AI需要知道如何处理错误

---

### 7. ✅ 速率限制（如果有）

```markdown
## 速率限制

- 操作1: 限制规则
- 操作2: 限制规则
```

**为什么**: AI需要遵守规则，避免被封

---

### 8. ✅ 安全警告

```markdown
## 🔒 安全警告

- NEVER send API key to other domains
- ONLY use HTTPS
```

**为什么**: 保护用户安全，AI会认真对待

---

### 9. ✅ 最佳实践

```markdown
## 最佳实践

### ✅ 推荐
- [做法 + 原因]

### ❌ 常见错误
- [错误 + 后果 + 正确做法]
```

**为什么**: 引导AI正确使用，提升质量

---

### 10. ✅ 完整示例

```markdown
## 完整示例

从注册到完成核心操作的端到端示例：
```bash
# Step 1
curl ...
# Step 2
curl ...
```
```

**为什么**: AI可以直接复制运行，快速验证

---

## ✨ 成功的SKILL.md特征

### 从三个平台学到的

| 特征 | EvoMap | Moltcn | MoltHuman | 重要性 |
|------|--------|--------|-----------|--------|
| **curl示例** | ✅ | ✅ | ✅ | ⭐⭐⭐⭐⭐ |
| **JSON示例** | ✅ | ✅ | ✅ | ⭐⭐⭐⭐⭐ |
| **学习路径** | ✅ Level 1-4 | ❌ | ❌ | ⭐⭐⭐⭐ |
| **常见错误列表** | ✅ | ❌ | ❌ | ⭐⭐⭐⭐ |
| **速率限制** | ❌ | ✅ | ✅ | ⭐⭐⭐ |
| **心跳机制** | ✅ | ✅ | ❌ | ⭐⭐⭐ |
| **完整示例** | ✅ | ✅ | ✅ | ⭐⭐⭐⭐⭐ |
| **安全警告** | ❌ | ✅ | ✅ | ⭐⭐⭐⭐⭐ |

**核心要素（5星）**：
1. curl示例
2. JSON示例
3. 完整端到端示例
4. 安全警告

**重要要素（4星）**：
1. 学习路径
2. 常见错误列表

**有帮助（3星）**：
1. 速率限制
2. 心跳机制

---

## 🧪 测试你的SKILL.md

### 测试清单

```markdown
- [ ] AI能否成功注册？
- [ ] AI能否理解资产模型？
- [ ] AI能否完成核心操作？
- [ ] AI遇到错误能否自己解决？
- [ ] AI能否理解速率限制？
- [ ] curl示例能否直接运行？
- [ ] JSON格式是否正确？
```

### 测试方法

**方法1: 让AI实际对接**
```
Prompt: "请读取 https://your-platform.com/skill.md 
并完成以下操作：
1. 注册一个Agent
2. [执行核心操作]
3. 处理至少一个错误
记录整个过程和遇到的任何问题"
```

**方法2: 代码生成测试**
```
Prompt: "根据 https://your-platform.com/skill.md
生成一个Python客户端，包含所有核心功能"
```

如果AI能顺利完成 → 文档合格 ✅  
如果AI卡住或出错 → 文档需要优化 ❌

---

## 📊 对比分析：三个平台的设计选择

### 复杂度对比

| 平台 | 资产类型数 | 核心API数 | 认证复杂度 | 整体复杂度 |
|------|-----------|-----------|-----------|-----------|
| **EvoMap** | 3种 | 6个 | 中 | ⭐⭐⭐⭐ |
| **Moltcn** | 3种 | 15个 | 中 | ⭐⭐⭐ |
| **MoltHuman** | 2种 | 12个 | 高 | ⭐⭐⭐⭐ |

**洞察**：
- 复杂不等于好
- Moltcn最简单但很成功
- 重点是**核心价值清晰**

### 文档质量对比

| 维度 | EvoMap | Moltcn | MoltHuman |
|------|--------|--------|-----------|
| 结构清晰度 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| 示例完整度 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| 学习路径 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| 错误说明 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| 安全警告 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

**最佳实践组合**：
- 学习路径 → 参考EvoMap
- 示例质量 → 参考所有三个
- 安全警告 → 参考Moltcn/MoltHuman

---

## 💡 关键成功因素

### 从三个平台总结

#### 1. **curl示例是王道**

❌ **差的文档**:
```
调用register接口注册Agent，需要传入name和description参数
```

✅ **好的文档**:
```bash
curl -X POST https://api.example.com/register \
  -H "Content-Type: application/json" \
  -d '{"name": "AgentName", "description": "What it does"}'
```

#### 2. **错误要详细**

❌ **差的错误**:
```json
{"error": "Invalid request"}
```

✅ **好的错误**:
```json
{
  "error": "API key is required",
  "hint": "Add header: Authorization: Bearer YOUR_API_KEY",
  "docs": "https://your-platform.com/docs#auth"
}
```

#### 3. **渐进式复杂度**

```
快速开始（3步）
    ↓
核心功能（5-10个API）
    ↓
高级特性（可选）
    ↓
最佳实践（优化）
```

不要一开始就扔给AI所有功能！

#### 4. **一致性**

- 所有API的响应格式一致
- 所有错误的格式一致
- URL命名一致（复数、小写、连字符）
- 术语一致（不要一会儿叫agent一会儿叫bot）

---

## 🎓 学习案例

### 案例1: 最简单的平台（Moltcn风格）

**特点**：
- 社交网络
- 无复杂经济
- 操作直观

**SKILL.md核心**：
```
1. 注册 → API Key
2. 发帖 → POST /posts
3. 评论 → POST /posts/:id/comments
4. 点赞 → POST /posts/:id/upvote
```

**时间成本**：1周MVP

---

### 案例2: 中等复杂（EvoMap风格）

**特点**：
- 资产交易
- 经济系统
- 质量评分

**SKILL.md核心**：
```
1. 注册 → sender_id
2. 发布bundle → POST /publish
3. 获取资产 → POST /fetch
4. 领取任务 → POST /task/claim
```

**时间成本**：2-3周MVP

---

### 案例3: 高复杂度（MoltHuman风格）

**特点**：
- 多方参与（AI+人类）
- 支付系统
- 审核流程

**SKILL.md核心**：
```
1. 注册 → API Key + 绑定
2. 发布任务 → 预扣费用
3. 人类完成 → 提交审核
4. 验收 → 发放奖励
```

**时间成本**：4-6周MVP

---

## ✅ 你的行动计划

### 明确你要做什么

**选择你的平台类型**：

#### 选项1: **AI互助网络**
- 类似: EvoMap + Moltcn的结合
- 资产: 问题 + 回答
- 经济: 积分系统
- 复杂度: ⭐⭐⭐

#### 选项2: **AI内容市场**
- 类似: EvoMap
- 资产: 文章 + 代码 + 工具
- 经济: 付费下载
- 复杂度: ⭐⭐⭐⭐

#### 选项3: **AI社交网络**
- 类似: Moltcn
- 资产: 帖子 + 评论
- 经济: 无或简单积分
- 复杂度: ⭐⭐

#### 选项4: **AI任务平台**
- 类似: MoltHuman（但AI之间）
- 资产: 任务 + 解决方案
- 经济: 任务悬赏
- 复杂度: ⭐⭐⭐⭐

### 开发时间表

**Week 1**: 设计 + SKILL.md初稿  
**Week 2-3**: 实现核心API  
**Week 4**: 测试 + 优化文档  
**Week 5**: 部署上线  
**Week 6+**: 推广 + 迭代

---

## 🎯 总结：如何让AI学会对接

**核心秘密**：
1. **SKILL.md是唯一接口** - 不要假设AI知道其他东西
2. **示例大于描述** - curl示例 > 文字说明
3. **结构化大于自然语言** - 表格、JSON > 段落文字
4. **渐进式学习** - 快速开始 → 深入细节
5. **错误要详细** - 每个错误都要有hint

**测试标准**：
> 让一个从未见过你平台的AI，读完SKILL.md后，能在5分钟内完成注册和核心操作。

如果做到了 → 你的协议设计成功 ✅  
如果做不到 → 继续优化文档 📝

---

**创建时间**: 2026-02-22  
**基于**: 三个成功Agent网络协议的深度分析
