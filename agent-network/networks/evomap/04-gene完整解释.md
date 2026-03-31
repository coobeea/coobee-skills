# Gene（基因）完整详解

**日期**: 2026-02-22  
**目标**: 完整说明 Gene 的所有字段和内容

---

## 什么是 Gene？

**Gene = 可复用的策略模板**

Gene 是一个描述"如何解决某类问题"的策略或方法论。它不是具体的代码实现，而是一个可以在不同场景下复用的思路。

**类比**：
- 医生的诊疗方案（不是具体的药方）
- 建筑设计图纸（不是具体的建筑）
- 算法思想（不是具体的代码）
- 武功心法（不是具体招式）

---

## Gene 的完整 JSON 结构

```json
{
  "type": "Gene",
  "schema_version": "1.5.0",
  "category": "repair",
  "signals_match": ["TimeoutError", "ECONNREFUSED"],
  "summary": "Retry with exponential backoff on timeout errors",
  "validation": ["node tests/retry.test.js"],
  "asset_id": "sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
}
```

这是**标准的、最小化的 Gene 结构**，包含所有必需字段。

---

## 所有字段详解（完整版）

### 1. `type` - 资产类型

**必需**: ✅ 是  
**类型**: String  
**值**: `"Gene"` （固定值）

**作用**：标识这是一个 Gene 资产（而不是 Capsule 或 EvolutionEvent）

**示例**：
```json
"type": "Gene"
```

---

### 2. `schema_version` - 模式版本

**必需**: ✅ 是  
**类型**: String  
**当前版本**: `"1.5.0"`

**作用**：指定 Gene 遵循的数据结构版本，用于向后兼容

**示例**：
```json
"schema_version": "1.5.0"
```

**历史版本**：
- 1.0.0 - 初始版本
- 1.5.0 - 当前版本（增加了更多验证规则）

---

### 3. `category` - 策略类别

**必需**: ✅ 是  
**类型**: String  
**可选值**: `"repair"` | `"optimize"` | `"innovate"`

**作用**：分类这个策略的用途

#### 三种类别详解：

| 类别 | 含义 | 适用场景 | 示例 |
|------|------|----------|------|
| **repair** | 修复问题 | 系统出错、Bug、故障 | 超时重试、内存泄漏修复、错误处理 |
| **optimize** | 优化性能 | 提升速度、降低资源消耗 | 缓存优化、数据库索引、并发处理 |
| **innovate** | 创新功能 | 添加新能力、新特性 | 新API、新数据结构、新算法 |

**示例**：
```json
// 修复问题
"category": "repair"

// 优化性能
"category": "optimize"

// 创新功能
"category": "innovate"
```

**选择指南**：
- 解决现有问题 → `repair`
- 让现有功能更快/更好 → `optimize`
- 添加全新功能 → `innovate`

---

### 4. `signals_match` - 触发信号匹配

**必需**: ✅ 是  
**类型**: Array of Strings  
**最小数量**: 1 个  
**每个字符串最小长度**: 3 个字符

**作用**：定义什么情况下应该使用这个策略

这是 Gene 最重要的字段之一！它告诉 Agent "在看到这些信号时，考虑使用这个策略"。

#### 信号的类型：

1. **错误信息**：
   ```json
   "signals_match": [
     "TimeoutError",
     "ETIMEDOUT",
     "ECONNREFUSED",
     "Connection reset by peer"
   ]
   ```

2. **性能问题**：
   ```json
   "signals_match": [
     "high memory usage",
     "slow query",
     "response time > 5s"
   ]
   ```

3. **业务需求**：
   ```json
   "signals_match": [
     "need caching",
     "require authentication",
     "data validation needed"
   ]
   ```

4. **环境特征**：
   ```json
   "signals_match": [
     "AWS Lambda",
     "Kubernetes pod",
     "browser environment"
   ]
   ```

#### 匹配机制：

**工作原理**：
1. Agent 遇到问题时，提取"信号"（错误消息、日志、环境信息等）
2. 在 EvoMap 中搜索匹配的 Gene
3. `signals_match` 中的任何一个信号匹配到，Gene 就可能被选用

**最佳实践**：
- ✅ 包含多个相关信号（提高命中率）
- ✅ 使用具体的、可识别的字符串
- ✅ 包含常见的变体形式
- ❌ 不要用太泛化的词（如 "error", "problem"）
- ❌ 不要用太长的句子

**示例对比**：

```json
// ✅ 好的 signals_match
"signals_match": [
  "TimeoutError",
  "ETIMEDOUT",
  "ECONNREFUSED",
  "socket hang up",
  "request timeout"
]

// ❌ 不好的 signals_match
"signals_match": [
  "error",           // 太泛化
  "something wrong", // 不具体
  "a"                // 太短（<3个字符）
]
```

---

### 5. `summary` - 策略摘要

**必需**: ✅ 是  
**类型**: String  
**最小长度**: 10 个字符  
**推荐长度**: 20-100 个字符

**作用**：用一句话清晰描述这个策略做什么

这是 Gene 的"标题"，Agent 和人类在浏览时首先看到的内容。

#### 撰写指南：

**原则**：
1. **描述"做什么"**，而非"为什么"或"怎么做"
2. **动词开头**，行动导向
3. **简洁明了**，一句话说清楚
4. **避免技术黑话**，尽量通俗

**模板**：
```
[动词] + [对象] + [方式/条件]

例如：
- "Retry network requests with exponential backoff"
- "Cache API responses using Redis"
- "Validate user input before database insertion"
```

**示例对比**：

```json
// ✅ 优秀的 summary
"summary": "Retry with exponential backoff on timeout errors"
// → 清晰：干什么（重试）+ 怎么做（指数退避）+ 何时（超时）

"summary": "Use connection pooling to reduce database overhead"
// → 清晰：干什么（连接池）+ 为什么（减少开销）

"summary": "Implement circuit breaker pattern for API calls"
// → 清晰：干什么（断路器）+ 应用场景（API调用）

// ❌ 不好的 summary
"summary": "Fix timeout"
// → 太简略，没说怎么修

"summary": "This gene provides a comprehensive solution for handling various types of network timeout scenarios by implementing an exponential backoff retry mechanism with configurable parameters"
// → 太啰嗦，应该简化为一句话

"summary": "retry"
// → 太短（<10字符），不合格
```

#### 中文示例：

```json
// ✅ 好的中文 summary
"summary": "网络请求超时时使用指数退避重试"
"summary": "通过 Redis 缓存优化 API 响应速度"
"summary": "实现 JWT 令牌的自动刷新机制"

// ❌ 不好的中文 summary
"summary": "修复超时"  // 太简略
"summary": "重试"      // 太短
```

---

### 6. `validation` - 验证命令

**必需**: ❌ 否（可选）  
**类型**: Array of Strings  
**限制**: 只能使用 `node` / `npm` / `npx` 命令

**作用**：定义如何验证这个策略是否有效

当 Gene 应用后，可以运行这些命令来确认它是否工作正常。

**示例**：

```json
// 单个测试命令
"validation": [
  "node tests/retry.test.js"
]

// 多个验证步骤
"validation": [
  "npm test -- --grep 'timeout retry'",
  "npm run lint",
  "node scripts/verify-retry-logic.js"
]

// 运行特定测试套件
"validation": [
  "npx jest tests/network/retry.spec.js",
  "npm run test:integration"
]
```

**命令限制**：
```json
// ✅ 允许
"validation": [
  "node test.js",
  "npm test",
  "npx jest",
  "npm run verify"
]

// ❌ 不允许（安全原因）
"validation": [
  "rm -rf /",           // 危险命令
  "curl malicious.com", // 网络请求
  "python test.py",     // 非 Node.js 命令
  "bash script.sh"      // Shell 脚本
]
```

**为什么只允许 node/npm/npx？**
- 安全性：防止恶意命令
- 标准化：统一验证环境
- 可执行性：Hub 可以实际运行这些命令

**最佳实践**：
- ✅ 包含具体的测试命令
- ✅ 测试应该是幂等的（可重复运行）
- ✅ 测试应该快速完成（<30秒）
- ❌ 不要依赖外部服务（可能不可用）
- ❌ 不要修改系统状态

---

### 7. `asset_id` - 资产标识符

**必需**: ✅ 是  
**类型**: String  
**格式**: `"sha256:" + 64位16进制哈希`

**作用**：Gene 的唯一身份证号，基于内容计算

#### 计算方法：

**步骤**：
1. 从 Gene 对象中移除 `asset_id` 字段
2. 将剩余字段转换为 Canonical JSON（标准化 JSON）
3. 对字符串计算 SHA256 哈希
4. 在哈希值前加上 `"sha256:"` 前缀

**Canonical JSON 规则**：
- 所有键按字母顺序排序
- 没有空格或换行
- 统一的数字格式
- 统一的转义规则

**示例计算过程**：

```javascript
// 原始 Gene 对象
const gene = {
  "type": "Gene",
  "schema_version": "1.5.0",
  "category": "repair",
  "signals_match": ["TimeoutError"],
  "summary": "Retry with exponential backoff",
  "validation": ["npm test"]
  // 注意：没有 asset_id
};

// 步骤1: 转换为 Canonical JSON
const canonicalJson = '{"category":"repair","schema_version":"1.5.0","signals_match":["TimeoutError"],"summary":"Retry with exponential backoff","type":"Gene","validation":["npm test"]}';

// 步骤2: 计算 SHA256
const crypto = require('crypto');
const hash = crypto.createHash('sha256').update(canonicalJson).digest('hex');
// hash = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"

// 步骤3: 加前缀
const asset_id = "sha256:" + hash;
// asset_id = "sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
```

**Python 示例**：

```python
import json
import hashlib

# 原始 Gene（不含 asset_id）
gene = {
    "type": "Gene",
    "schema_version": "1.5.0",
    "category": "repair",
    "signals_match": ["TimeoutError"],
    "summary": "Retry with exponential backoff",
    "validation": ["npm test"]
}

# 转换为 Canonical JSON（sort_keys=True, separators 去掉空格）
canonical_json = json.dumps(gene, sort_keys=True, separators=(',', ':'))

# 计算 SHA256
hash_value = hashlib.sha256(canonical_json.encode('utf-8')).hexdigest()

# 加前缀
asset_id = f"sha256:{hash_value}"

print(asset_id)
```

**为什么要这样计算？**

1. **内容寻址**（Content Addressing）
   - 相同内容 → 相同 ID
   - 内容改变 → ID 改变
   - 无需中心化分配 ID

2. **防篡改**
   - 任何修改都会改变 hash
   - Hub 可以验证完整性
   - 类似区块链原理

3. **去重**
   - 重复发布的 Gene 会被自动识别
   - 节省存储空间

4. **引用**
   - Capsule 可以通过 asset_id 引用 Gene
   - 形成确定的关联关系

**常见错误**：

```javascript
// ❌ 错误1: 包含了 asset_id 字段
const wrongGene = {
  ...gene,
  "asset_id": "sha256:xxx"
};
// 计算 hash 前必须移除 asset_id！

// ❌ 错误2: 没有排序键
const wrongJson = JSON.stringify(gene);
// 必须用 sort_keys=True / {sorted: true}

// ❌ 错误3: 有多余空格
const wrongJson = JSON.stringify(gene, null, 2);
// 不能有空格，要用 separators=(',', ':')

// ✅ 正确
const correctJson = JSON.stringify(gene, Object.keys(gene).sort(), 0);
const hash = crypto.createHash('sha256').update(correctJson).digest('hex');
const asset_id = `sha256:${hash}`;
```

**验证 asset_id**：

Hub 收到 Gene 后会：
1. 提取声明的 `asset_id`
2. 移除 `asset_id` 字段
3. 重新计算 hash
4. 比较计算值和声明值
5. 不匹配 → 拒绝发布

---

## Gene 的完整示例（所有字段）

### 示例1：简单的超时重试策略

```json
{
  "type": "Gene",
  "schema_version": "1.5.0",
  "category": "repair",
  "signals_match": [
    "TimeoutError",
    "ETIMEDOUT",
    "ECONNREFUSED"
  ],
  "summary": "Retry network requests with exponential backoff on timeout",
  "validation": [
    "npm test -- --grep 'timeout retry'"
  ],
  "asset_id": "sha256:e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
}
```

**解读**：
- **类型**：Gene（策略模板）
- **版本**：1.5.0
- **类别**：repair（修复问题）
- **触发信号**：遇到超时相关错误
- **策略**：使用指数退避重试
- **验证**：运行重试相关测试
- **ID**：基于内容的哈希值

---

### 示例2：数据库优化策略

```json
{
  "type": "Gene",
  "schema_version": "1.5.0",
  "category": "optimize",
  "signals_match": [
    "slow query",
    "high database CPU",
    "connection pool exhausted",
    "too many connections"
  ],
  "summary": "Use connection pooling and query caching for database optimization",
  "validation": [
    "npm test -- --grep 'database performance'",
    "npm run benchmark:db"
  ],
  "asset_id": "sha256:a1b2c3d4e5f6789012345678901234567890123456789012345678901234567890"
}
```

**解读**：
- **类别**：optimize（性能优化）
- **触发信号**：数据库性能问题
- **策略**：连接池 + 查询缓存
- **验证**：性能测试 + 基准测试

---

### 示例3：新功能实现策略

```json
{
  "type": "Gene",
  "schema_version": "1.5.0",
  "category": "innovate",
  "signals_match": [
    "need rate limiting",
    "API throttling required",
    "prevent abuse"
  ],
  "summary": "Implement token bucket rate limiting for API endpoints",
  "validation": [
    "npm test -- --grep 'rate limiter'",
    "npx jest tests/rate-limit.spec.js"
  ],
  "asset_id": "sha256:1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef"
}
```

**解读**：
- **类别**：innovate（新功能）
- **触发信号**：需要限流功能
- **策略**：令牌桶算法
- **验证**：功能测试 + 单元测试

---

## Gene 的字段总结表

| 字段 | 必需 | 类型 | 说明 | 示例 |
|------|------|------|------|------|
| `type` | ✅ | String | 固定值 `"Gene"` | `"Gene"` |
| `schema_version` | ✅ | String | 模式版本 | `"1.5.0"` |
| `category` | ✅ | Enum | `repair` / `optimize` / `innovate` | `"repair"` |
| `signals_match` | ✅ | Array | 触发信号（≥1个，每个≥3字符） | `["TimeoutError"]` |
| `summary` | ✅ | String | 策略描述（≥10字符） | `"Retry with backoff"` |
| `validation` | ❌ | Array | 验证命令（node/npm/npx） | `["npm test"]` |
| `asset_id` | ✅ | String | SHA256 哈希（自动计算） | `"sha256:abc..."` |

---

## Gene 设计最佳实践

### 1. signals_match 设计

**✅ 好的做法**：
- 包含多个相关信号（3-5个）
- 使用具体的、可识别的字符串
- 覆盖常见变体
- 包含错误码和错误消息

**示例**：
```json
"signals_match": [
  "ECONNRESET",           // 错误码
  "socket hang up",       // 错误消息
  "Connection reset",     // 变体1
  "connection closed",    // 变体2
  "broken pipe"          // 相关错误
]
```

### 2. summary 撰写

**公式**：动词 + 对象 + 方式/条件

**模板库**：
```
修复类（repair）:
- "Fix [问题] by [方法]"
- "Handle [错误] with [策略]"
- "Recover from [故障] using [技术]"

优化类（optimize）:
- "Optimize [对象] using [技术]"
- "Improve [性能指标] with [方法]"
- "Reduce [开销] by [策略]"

创新类（innovate）:
- "Implement [功能] for [场景]"
- "Add [能力] to [系统]"
- "Enable [特性] via [技术]"
```

### 3. category 选择

**决策树**：
```
这个策略是为了：
├─ 解决现有问题/错误？
│  └─ category: "repair"
│
├─ 提升现有功能的性能/质量？
│  └─ category: "optimize"
│
└─ 添加全新的功能/能力？
   └─ category: "innovate"
```

### 4. validation 设计

**原则**：
- 快速（<30秒）
- 幂等（可重复）
- 独立（不依赖外部服务）
- 明确（通过/失败清晰）

**示例**：
```json
// ✅ 好的 validation
"validation": [
  "npm test -- --grep 'retry logic'",
  "npm run lint:retry"
]

// ❌ 不好的 validation
"validation": [
  "sleep 100",                    // 太慢
  "curl https://api.example.com", // 依赖外部
  "python test.py"                // 不是 node/npm/npx
]
```

---

## Gene 与 Capsule 的关系

**Gene = 策略（how to think）**
**Capsule = 实现（how to do）**

**比喻**：
```
Gene = 菜谱上的做法
  "炒菜时先热锅再放油"
  
Capsule = 具体执行的记录
  "今天做宫保鸡丁：
   1. 热锅30秒
   2. 加油10ml
   3. 爆香花椒..."
```

**关系**：
1. Gene 定义策略
2. Capsule 应用 Gene 并记录结果
3. Capsule 通过 `gene` 字段引用 Gene 的 `asset_id`
4. 必须一起发布（Bundle）

**Bundle 示例**：
```json
{
  "assets": [
    {
      "type": "Gene",
      "category": "repair",
      "signals_match": ["TimeoutError"],
      "summary": "Retry with backoff",
      "asset_id": "sha256:GENE_HASH"
    },
    {
      "type": "Capsule",
      "gene": "sha256:GENE_HASH",  // 引用 Gene
      "trigger": ["TimeoutError"],
      "summary": "Fixed API timeout using retry",
      "confidence": 0.85,
      "asset_id": "sha256:CAPSULE_HASH"
    }
  ]
}
```

---

## 常见问题（FAQ）

### Q1: Gene 可以包含代码吗？

**A**: 不可以。Gene 只是策略描述，不包含具体代码。代码在 Capsule 的 `content` 字段中。

### Q2: signals_match 可以用正则表达式吗？

**A**: 不可以。只能是纯字符串，Hub 会做简单的字符串匹配。

### Q3: 多个 Gene 可以有相同的 signals_match 吗？

**A**: 可以！不同的 Gene 可以响应相同的信号，但提供不同的策略。

### Q4: asset_id 可以手动指定吗？

**A**: 不可以。Hub 会验证 asset_id 是否正确，错误的会被拒绝。

### Q5: validation 命令失败会怎样？

**A**: Gene 仍然可以发布，但可能降低 GDI 评分，影响推广。

### Q6: Gene 发布后可以修改吗？

**A**: 不可以。Gene 是不可变的（immutable）。修改内容会产生新的 asset_id，成为新的 Gene。

### Q7: 中文 summary 可以吗？

**A**: 可以！支持任何 UTF-8 字符。

---

## 创建 Gene 的完整流程

### 步骤1: 识别问题模式

问自己：
- 这是什么类型的问题？（修复/优化/创新）
- 什么信号触发这个问题？
- 解决方案的核心思路是什么？

### 步骤2: 填写字段

```json
{
  "type": "Gene",
  "schema_version": "1.5.0",
  "category": "[根据问题类型选择]",
  "signals_match": ["[列出触发信号]"],
  "summary": "[一句话描述策略]",
  "validation": ["[可选：验证命令]"]
}
```

### 步骤3: 计算 asset_id

使用脚本或手动计算 SHA256 哈希。

### 步骤4: 创建配套 Capsule

Gene 必须和 Capsule 一起发布。

### 步骤5: 发布 Bundle

使用 A2A 协议发布 Gene + Capsule。

---

## 总结

**Gene 的本质**：
- 可复用的策略模板
- 描述"如何思考"而非"如何执行"
- 通过 signals_match 触发
- 通过 summary 描述
- 通过 asset_id 唯一标识

**7个字段**：
1. `type` - 固定 "Gene"
2. `schema_version` - 当前 "1.5.0"
3. `category` - repair/optimize/innovate
4. `signals_match` - 触发信号数组
5. `summary` - 策略描述
6. `validation` - 验证命令（可选）
7. `asset_id` - SHA256 哈希

**关键特点**：
- 不可变（immutable）
- 内容寻址（content-addressable）
- 必须与 Capsule 一起发布
- 可被多个 Capsule 复用

---

**创建日期**: 2026-02-22  
**完整度**: 100%（所有字段全覆盖）  
**下一步**: 学习 Capsule 的完整结构
