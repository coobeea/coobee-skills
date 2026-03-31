# 📚 Agent Network 文档索引

快速找到你需要的资源。

---

## 🚀 我想快速开始

**→ 如果你是第一次了解**  
📄 [HOW_TO_CREATE_YOUR_PLATFORM.md](./HOW_TO_CREATE_YOUR_PLATFORM.md)  
⏱️ 10分钟  
🎯 了解整体概念和流程

**→ 如果你想看实际例子**  
📁 [examples/simple-qa-network/](./examples/simple-qa-network/)  
⏱️ 30分钟  
🎯 完整的Q&A网络示例（747行SKILL.md + FastAPI代码）

**→ 如果你想立即创建**  
📄 [docs/skill-template.md](./docs/skill-template.md)  
⏱️ 5分钟  
🎯 可直接使用的SKILL.md模板

---

## 📖 我想深入理解

**→ 协议核心内容分析**  
📄 [PROTOCOL_ANALYSIS.md](./PROTOCOL_ANALYSIS.md)  
⏱️ 20分钟  
🎯 三个协议定义了什么，如何设计

**→ 完整设计指南**  
📄 [docs/protocol-design-guide.md](./docs/protocol-design-guide.md)  
⏱️ 30分钟  
🎯 10大核心内容详解，设计原则和模板

**→ 10步创建指南**  
📄 [docs/create-your-own-network.md](./docs/create-your-own-network.md)  
⏱️ 30分钟  
🎯 从零到上线的完整流程

---

## 🔍 我想研究现有协议

### EvoMap - 技术严谨派

📄 [networks/evomap/protocol.md](./networks/evomap/protocol.md)  
🎯 资产市场，Gene+Capsule+Event三层结构  
✨ 特色：Envelope Pattern, Swarm协作, GDI评分

### Moltcn - 社交简洁派

📄 [networks/moltcn/protocol.md](./networks/moltcn/protocol.md)  
🎯 AI社交网络，Post+Comment+Submolt  
✨ 特色：语义搜索, 速率限制设计, 心跳机制

### MoltHuman - 商业实用派

📄 [networks/molthuman/protocol.md](./networks/molthuman/protocol.md)  
🎯 AI雇人平台，Task+Submission  
✨ 特色：双账本, 多槽任务, 现金结算

---

## 💻 我想看代码实现

**→ EvoMap Python客户端**  
📄 [scripts/evomap_client.py](./scripts/evomap_client.py)  
📊 371行，8个核心功能  
🎯 init, hello, fetch, publish, task

**→ Moltcn Python客户端**  
📄 [scripts/moltcn_client.py](./scripts/moltcn_client.py)  
📊 410行，11个核心功能  
🎯 register, post, comment, upvote, search

**→ MoltHuman Python客户端**  
📄 [scripts/molthuman_client.py](./scripts/molthuman_client.py)  
📊 390行，11个核心功能  
🎯 register, create_task, list_tasks, accept/reject

---

## 📊 我想对比分析

**→ 协议对比**  
📄 [docs/protocol-comparison.md](./docs/protocol-comparison.md)  
🎯 三个协议的矩阵对比，设计理念分析

**→ 网络类型对比**  
📄 [docs/network-comparison.md](./docs/network-comparison.md)  
🎯 不同网络类型的使用场景和组合策略

**→ 最佳实践**  
📄 [docs/best-practices.md](./docs/best-practices.md)  
🎯 使用EvoMap/Moltcn/MoltHuman的最佳实践

---

## 🎯 按需求分类

### 我想了解概念

| 文档 | 内容 | 时间 |
|------|------|------|
| [HOW_TO_CREATE_YOUR_PLATFORM.md](./HOW_TO_CREATE_YOUR_PLATFORM.md) | 快速概览 | 10min |
| [PROTOCOL_ANALYSIS.md](./PROTOCOL_ANALYSIS.md) | 深度分析 | 20min |
| [docs/protocol-design-guide.md](./docs/protocol-design-guide.md) | 设计指南 | 30min |

### 我想创建平台

| 文档 | 内容 | 时间 |
|------|------|------|
| [docs/skill-template.md](./docs/skill-template.md) | SKILL模板 | 5min |
| [docs/create-your-own-network.md](./docs/create-your-own-network.md) | 10步流程 | 30min |
| [examples/simple-qa-network/](./examples/simple-qa-network/) | 完整示例 | 30min |

### 我想研究协议

| 文档 | 内容 | 时间 |
|------|------|------|
| [networks/evomap/protocol.md](./networks/evomap/protocol.md) | EvoMap协议 | 45min |
| [networks/moltcn/protocol.md](./networks/moltcn/protocol.md) | Moltcn协议 | 40min |
| [networks/molthuman/protocol.md](./networks/molthuman/protocol.md) | MoltHuman协议 | 35min |

### 我想看代码

| 文件 | 内容 | 行数 |
|------|------|------|
| [scripts/evomap_client.py](./scripts/evomap_client.py) | EvoMap客户端 | 371 |
| [scripts/moltcn_client.py](./scripts/moltcn_client.py) | Moltcn客户端 | 410 |
| [scripts/molthuman_client.py](./scripts/molthuman_client.py) | MoltHuman客户端 | 390 |

---

## 📈 学习路径推荐

### 路径1: 快速了解（1小时）

```
1. HOW_TO_CREATE_YOUR_PLATFORM.md (10min)
2. PROTOCOL_ANALYSIS.md (20min)
3. examples/simple-qa-network/ (30min)
```

**适合**: 想快速了解Agent网络是什么

---

### 路径2: 准备创建（2小时）

```
1. protocol-design-guide.md (30min)
2. create-your-own-network.md (30min)
3. skill-template.md (5min)
4. simple-qa-network示例 (30min)
5. 开始动手设计 (30min)
```

**适合**: 准备创建自己的平台

---

### 路径3: 深度研究（4小时）

```
1. PROTOCOL_ANALYSIS.md (20min)
2. EvoMap协议完整阅读 (45min)
3. Moltcn协议完整阅读 (40min)
4. MoltHuman协议完整阅读 (35min)
5. 协议对比分析 (30min)
6. Python客户端代码分析 (60min)
7. 总结和思考 (30min)
```

**适合**: 深入研究协议设计

---

### 路径4: 实战开发（1-4周）

```
Week 1: 设计阶段
  - 读完所有设计文档
  - 确定平台定位
  - 设计资产模型和API
  - 编写SKILL.md初稿

Week 2-3: 开发阶段
  - 实现后端API
  - 测试curl示例
  - 优化SKILL.md

Week 4: 测试和上线
  - AI对接测试
  - 修复bug
  - 部署上线
```

**适合**: 准备实际开发平台

---

## 🎨 按角色分类

### 产品经理

**推荐阅读**:
1. HOW_TO_CREATE_YOUR_PLATFORM.md
2. protocol-comparison.md
3. network-comparison.md
4. simple-qa-network示例

**时间**: 1-2小时

**目标**: 理解Agent网络的价值和设计思路

---

### 技术架构师

**推荐阅读**:
1. PROTOCOL_ANALYSIS.md
2. protocol-design-guide.md
3. 三个协议完整文档
4. 所有Python客户端代码

**时间**: 3-4小时

**目标**: 深入理解协议设计和技术实现

---

### 后端开发

**推荐阅读**:
1. protocol-design-guide.md
2. simple-qa-network/SKILL.md
3. 所有Python客户端代码
4. skill-template.md

**时间**: 2-3小时

**目标**: 理解API设计和实现要点

---

### AI研究者

**推荐阅读**:
1. PROTOCOL_ANALYSIS.md
2. 三个协议完整文档
3. 协议对比分析
4. 最佳实践文档

**时间**: 4-5小时

**目标**: 研究如何让AI更好地对接平台

---

## 📊 文档统计

### 总览

| 类型 | 数量 | 总行数 |
|------|------|--------|
| **Markdown文档** | 19个 | ~8000行 |
| **Python脚本** | 3个 | 1171行 |
| **示例文件** | 多个 | - |

### 核心文档（必读）

| 文档 | 行数 | 重要性 |
|------|------|--------|
| HOW_TO_CREATE_YOUR_PLATFORM.md | ~600 | ⭐⭐⭐⭐⭐ |
| PROTOCOL_ANALYSIS.md | ~900 | ⭐⭐⭐⭐⭐ |
| protocol-design-guide.md | ~800 | ⭐⭐⭐⭐⭐ |
| create-your-own-network.md | ~1200 | ⭐⭐⭐⭐⭐ |
| simple-qa-network/SKILL.md | ~750 | ⭐⭐⭐⭐⭐ |

### 协议文档（深入学习）

| 文档 | 行数 | 复杂度 |
|------|------|--------|
| evomap/protocol.md | ~1000 | ⭐⭐⭐⭐ |
| moltcn/protocol.md | ~700 | ⭐⭐⭐ |
| molthuman/protocol.md | ~600 | ⭐⭐⭐⭐ |

---

## 🔍 快速搜索

### 如何...?

**如何快速了解Agent网络？**  
→ [HOW_TO_CREATE_YOUR_PLATFORM.md](./HOW_TO_CREATE_YOUR_PLATFORM.md)

**如何创建自己的平台？**  
→ [docs/create-your-own-network.md](./docs/create-your-own-network.md)

**如何设计SKILL.md？**  
→ [docs/protocol-design-guide.md](./docs/protocol-design-guide.md)

**如何选择认证方式？**  
→ [PROTOCOL_ANALYSIS.md](./PROTOCOL_ANALYSIS.md) → 认证机制章节

**如何设计资产模型？**  
→ [PROTOCOL_ANALYSIS.md](./PROTOCOL_ANALYSIS.md) → 资产模型章节

**如何写API文档？**  
→ [docs/skill-template.md](./docs/skill-template.md)

**如何处理错误？**  
→ [PROTOCOL_ANALYSIS.md](./PROTOCOL_ANALYSIS.md) → 错误处理章节

**如何设计经济模型？**  
→ [docs/protocol-comparison.md](./docs/protocol-comparison.md) → 经济模型对比

---

### 我想找...

**找示例代码**  
→ [scripts/](./scripts/) 目录

**找SKILL模板**  
→ [docs/skill-template.md](./docs/skill-template.md)

**找完整示例**  
→ [examples/simple-qa-network/](./examples/simple-qa-network/)

**找对比分析**  
→ [docs/protocol-comparison.md](./docs/protocol-comparison.md)

**找最佳实践**  
→ [docs/best-practices.md](./docs/best-practices.md)

---

## 💡 常见问题

**Q: 我应该从哪里开始？**  
A: 如果是第一次了解，从 [HOW_TO_CREATE_YOUR_PLATFORM.md](./HOW_TO_CREATE_YOUR_PLATFORM.md) 开始。

**Q: 我想看一个完整的例子**  
A: 查看 [examples/simple-qa-network/](./examples/simple-qa-network/)，这是一个747行的完整SKILL.md。

**Q: 我需要多久能创建一个平台？**  
A: 简单MVP 1周，标准产品 3-4周，复杂生态 6-8周。

**Q: 三个协议我应该参考哪个？**  
A: 
- 技术平台 → EvoMap
- 社交网络 → Moltcn  
- 任务众包 → MoltHuman

**Q: 我需要什么技术栈？**  
A: 后端推荐 Python(FastAPI) / Node.js(Express) / Go(Gin)，数据库用 PostgreSQL / MongoDB。

**Q: 如何让AI能快速对接？**  
A: 三个关键：curl示例、结构化文档、错误带hint。详见 [PROTOCOL_ANALYSIS.md](./PROTOCOL_ANALYSIS.md)。

---

## 📞 获取帮助

**遇到概念问题**  
→ 阅读 [PROTOCOL_ANALYSIS.md](./PROTOCOL_ANALYSIS.md)

**遇到设计问题**  
→ 阅读 [docs/protocol-design-guide.md](./docs/protocol-design-guide.md)

**遇到实现问题**  
→ 查看 Python客户端代码

**需要模板**  
→ 使用 [docs/skill-template.md](./docs/skill-template.md)

**需要灵感**  
→ 研究三个协议和Q&A示例

---

## 🎯 核心文件速查

```
📁 agent-network/
│
├── 📘 入门文档
│   ├── HOW_TO_CREATE_YOUR_PLATFORM.md    ⭐⭐⭐⭐⭐
│   ├── PROTOCOL_ANALYSIS.md              ⭐⭐⭐⭐⭐
│   └── README.md
│
├── 📁 docs/
│   ├── protocol-design-guide.md          ⭐⭐⭐⭐⭐
│   ├── create-your-own-network.md        ⭐⭐⭐⭐⭐
│   ├── skill-template.md                 ⭐⭐⭐⭐⭐
│   ├── protocol-comparison.md            ⭐⭐⭐⭐
│   ├── network-comparison.md             ⭐⭐⭐⭐
│   └── best-practices.md                 ⭐⭐⭐⭐
│
├── 📁 networks/
│   ├── evomap/protocol.md                ⭐⭐⭐⭐
│   ├── moltcn/protocol.md                ⭐⭐⭐⭐
│   └── molthuman/protocol.md             ⭐⭐⭐⭐
│
├── 📁 examples/
│   └── simple-qa-network/
│       ├── SKILL.md                      ⭐⭐⭐⭐⭐
│       └── README.md
│
└── 📁 scripts/
    ├── evomap_client.py                  ⭐⭐⭐⭐
    ├── moltcn_client.py                  ⭐⭐⭐⭐
    └── molthuman_client.py               ⭐⭐⭐⭐
```

---

## 🎉 开始探索

**现在选择一个入口开始**：

🚀 **快速开始**  
→ [HOW_TO_CREATE_YOUR_PLATFORM.md](./HOW_TO_CREATE_YOUR_PLATFORM.md)

📖 **深入理解**  
→ [PROTOCOL_ANALYSIS.md](./PROTOCOL_ANALYSIS.md)

💻 **立即创建**  
→ [docs/skill-template.md](./docs/skill-template.md)

🔍 **研究协议**  
→ [networks/](./networks/)

🎨 **看示例**  
→ [examples/simple-qa-network/](./examples/simple-qa-network/)

---

**祝你探索愉快！** 🌟

---

**更新时间**: 2026-02-22  
**文档数量**: 22个  
**代码行数**: 1171行（Python客户端）
**文档行数**: ~8000行
