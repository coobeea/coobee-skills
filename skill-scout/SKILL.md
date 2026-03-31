---
name: skill-scout
description: "技能侦察与搜索工具。管理本地技能仓库（10000+ 技能），支持 git pull 更新、索引构建、关键词搜索、技能内容分析。同时保留 SkillsMP 线上搜索能力。Use when: (1) 搜索本地技能仓库中的技能, (2) 更新本地技能仓库到最新, (3) 分析技能是干嘛的, (4) 在 SkillsMP 线上搜索技能, (5) 对比评估多个技能, (6) 生成技能分析报告. Triggers on: 帮我找技能, 搜索skill, 有什么好用的skill, 分析这些技能, skill marketplace, skillsmp, 技能市场, browse skills, find skills, 推荐技能, 更新技能仓库, 查找技能."
---

# Skill Scout

管理本地技能仓库（10000+ 技能），支持更新、索引、搜索、分析。线上 SkillsMP 搜索作为补充。

## 本地仓库管理（主要功能）

已配置仓库见 [local-repos.json](references/local-repos.json)。

### 更新仓库

```bash
# 更新全部仓库
python3 scripts/local_search.py update

# 更新指定仓库
python3 scripts/local_search.py update --repo openclaw-skills
```

### 构建索引

首次使用或仓库更新后需要重建索引。

```bash
# 全部重建（扫描所有 SKILL.md，提取 name/description，同时构建 BM25 倒排索引，约 6 秒）
python3 scripts/local_search.py index

# 只重建指定仓库的索引
python3 scripts/local_search.py index --repo openclaw-skills
```

索引文件：`index/skills-index.json`（原始数据）+ `index/bm25-index.json`（BM25 倒排索引）。

### 搜索技能

使用 BM25 算法搜索，支持中英文混合查询，按相关性排序。

```bash
# 关键词搜索（支持中英文）
python3 scripts/local_search.py search "contract review" --limit 10

# 限定仓库搜索
python3 scripts/local_search.py search "PDF" --repo openclaw-skills

# 中英混合搜索
python3 scripts/local_search.py search "AI agent 自动化"
```

搜索引擎: BM25 (k1=1.5, b=0.75)，name 字段 3 倍加权，精确子串匹配额外加分。

### 查看技能详情

```bash
python3 scripts/local_search.py show <skill-id>
```

输出元信息和完整 SKILL.md 内容。

### 添加新仓库

```bash
python3 scripts/local_search.py add-repo /path/to/repo --name my-skills
```

添加后需运行 `index` 重建索引。

### 查看统计

```bash
python3 scripts/local_search.py stats
```

## 工作流程

```
用户需求 → Step 1 理解意图
         → Step 2 选择搜索策略
         → Step 3 执行搜索
         → Step 4 分析技能
         → Step 5 输出报告
```

### Step 1: 理解意图

| 场景 | 策略 |
|------|------|
| 精准查找（"找一个能审合同的skill"） | 本地搜索 |
| 领域探索（"DevOps方向有啥"） | 本地搜索 + 浏览结果 |
| 对比评估（"PDF处理哪个好"） | 本地搜索 → show 逐个查看 → 对比 |
| 仓库更新（"更新技能库"） | update → index |
| 线上发现（"SkillsMP上最新的"） | 线上搜索（方式B） |

### Step 2: 选择搜索策略

**优先: 本地搜索**（快、全、不需要网络）

```bash
python3 scripts/local_search.py search "关键词"
```

**补充: SkillsMP 线上搜索**（找最新的或本地没有的）

方式A — 使用 `scripts/skillsmp_search.py`（需要 `SKILLSMP_API_KEY`）。

方式B — 使用 WebSearch/WebFetch 直接浏览 skillsmp.com。

线上搜索详见 [api-reference.md](references/api-reference.md)，分类体系详见 [categories.md](references/categories.md)。

### Step 3: 执行搜索

对搜索结果记录: 名称、来源、描述、匹配得分。

### Step 4: 分析技能

对筛选出的技能用 `show` 命令查看 SKILL.md 全文，按以下维度评估：

| 维度 | 关注点 |
|------|--------|
| 功能定位 | 解决什么问题？面向谁？ |
| 实现方式 | 纯指令？带脚本？带资源？ |
| 质量指标 | description 质量、结构完整度 |
| 实用价值 | 是否可直接安装使用？ |
| 可借鉴点 | 有没有值得学习的设计模式？ |

分类打标: **强烈推荐** / **值得关注** / **仅供参考** / **不推荐**

### Step 5: 输出报告

保存到 `reports/YYYY-MM-DD-{主题}.md`。

## 数据落地

```
skill-scout/
├── SKILL.md
├── scripts/
│   ├── local_search.py            # 本地仓库管理与搜索
│   └── skillsmp_search.py         # SkillsMP 线上搜索
├── references/
│   ├── local-repos.json           # 本地仓库配置
│   ├── api-reference.md           # SkillsMP API 文档
│   └── categories.md              # SkillsMP 分类体系
├── index/
│   ├── skills-index.json          # 原始索引（自动生成）
│   └── bm25-index.json            # BM25 倒排索引（自动生成）
└── reports/                       # 分析报告
```
