# SkillsMP API 参考

Base URL: `https://skillsmp.com/api/v1`

认证: Bearer token (`Authorization: Bearer sk_live_xxx`)

获取API Key: https://skillsmp.com/auth/login

## 端点

### GET /skills/search - 关键词搜索

| 参数 | 类型 | 必须 | 说明 |
|------|------|------|------|
| q | string | 是 | 搜索关键词 |
| page | number | 否 | 页码 (默认 1) |
| limit | number | 否 | 每页条数 (默认 20, 最大 100) |
| sortBy | string | 否 | 排序: stars / recent |

### GET /skills/ai-search - AI语义搜索

| 参数 | 类型 | 必须 | 说明 |
|------|------|------|------|
| q | string | 是 | 自然语言查询 |

AI搜索由 Cloudflare AI 驱动，支持语义理解。适合模糊查询（如"帮我处理PDF表单"）。

### 错误码

| Code | HTTP | 说明 |
|------|------|------|
| MISSING_API_KEY | 401 | 未提供API key |
| INVALID_API_KEY | 401 | API key无效 |
| MISSING_QUERY | 400 | 缺少q参数 |
| INTERNAL_ERROR | 500 | 服务端错误 |

## 网页端直接访问（无需API key）

- 首页: https://skillsmp.com/
- 分类浏览: https://skillsmp.com/categories/{slug}
- 技能详情: https://skillsmp.com/skills/{skill-slug}
- AI搜索（网页）: https://skillsmp.com/zh?q={query}

## MCP Server 方案（替代API脚本）

已有开源 MCP Server: `skillsmp-mcp-server` (npm)

Cursor 配置（`~/.cursor/mcp.json`）:

```json
{
  "mcpServers": {
    "skillsmp": {
      "command": "npx",
      "args": ["-y", "skillsmp-mcp-server"],
      "env": {
        "SKILLSMP_API_KEY": "your_api_key"
      }
    }
  }
}
```

MCP 提供的工具:
- `skillsmp_search` - 关键词搜索
- `skillsmp_ai_search` - AI语义搜索
- `skillsmp_get_skill_content` - 读取SKILL.md内容
- `skillsmp_list_repo_skills` - 列出仓库技能
- `skillsmp_install_skill` - 安装技能到AI Agent
