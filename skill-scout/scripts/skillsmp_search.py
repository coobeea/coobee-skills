#!/usr/bin/env python3
"""SkillsMP 技能搜索与分析工具。

支持关键词搜索、AI语义搜索、分类浏览、技能内容获取。
需要 SKILLSMP_API_KEY 环境变量（从 https://skillsmp.com/auth/login 获取）。

用法:
  # 关键词搜索
  python3 skillsmp_search.py search "code review" --limit 20 --sort stars

  # AI语义搜索
  python3 skillsmp_search.py ai-search "帮我自动化测试React组件"

  # 获取技能详情（从GitHub读取SKILL.md内容）
  python3 skillsmp_search.py get-content owner repo --path skills/my-skill

  # 列出仓库中的所有技能
  python3 skillsmp_search.py list-repo owner/repo

  # 批量搜索多个关键词并生成汇总
  python3 skillsmp_search.py batch-search keywords.txt --output results.json

  # 浏览分类（不需要API key，直接抓取网页）
  python3 skillsmp_search.py categories
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime


BASE_URL = "https://skillsmp.com/api/v1"
CATEGORIES_URL = "https://skillsmp.com/categories"

KNOWN_CATEGORIES = [
    {"name": "Tools", "slug": "tools", "count": 62531},
    {"name": "Development", "slug": "development", "count": 51002},
    {"name": "Business", "slug": "business", "count": 37528},
    {"name": "Data & AI", "slug": "data-ai", "count": 34518},
    {"name": "DevOps", "slug": "devops", "count": 26789},
    {"name": "Testing & Security", "slug": "testing-security", "count": 23626},
    {"name": "Content & Media", "slug": "content-media", "count": 17309},
    {"name": "Documentation", "slug": "documentation", "count": 16911},
    {"name": "Research", "slug": "research", "count": 8881},
    {"name": "Databases", "slug": "databases", "count": 3964},
    {"name": "Lifestyle", "slug": "lifestyle", "count": 3256},
    {"name": "Blockchain", "slug": "blockchain", "count": 3231},
]


def get_api_key():
    key = os.environ.get("SKILLSMP_API_KEY", "")
    if not key:
        print("错误: 未设置 SKILLSMP_API_KEY 环境变量", file=sys.stderr)
        print("请访问 https://skillsmp.com/auth/login 获取API密钥", file=sys.stderr)
        print('然后设置: export SKILLSMP_API_KEY="sk_live_xxx"', file=sys.stderr)
        sys.exit(1)
    return key


def api_request(endpoint, params=None):
    """发送API请求并返回JSON结果。"""
    api_key = get_api_key()
    url = f"{BASE_URL}{endpoint}"
    if params:
        url += "?" + urllib.parse.urlencode(params)

    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {api_key}")
    req.add_header("Accept", "application/json")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(f"API错误 ({e.code}): {body}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"网络错误: {e.reason}", file=sys.stderr)
        sys.exit(1)


def cmd_search(args):
    """关键词搜索技能。"""
    params = {"q": args.query, "page": args.page, "limit": args.limit}
    if args.sort:
        params["sortBy"] = args.sort

    data = api_request("/skills/search", params)
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_ai_search(args):
    """AI语义搜索技能。"""
    params = {"q": args.query}
    data = api_request("/skills/ai-search", params)
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_get_content(args):
    """获取技能内容（从GitHub读取SKILL.md）。"""
    params = {"owner": args.owner, "repo": args.repo}
    if args.path:
        params["path"] = args.path
    if args.branch:
        params["branch"] = args.branch

    # 通过GitHub raw内容获取
    branch = args.branch or "main"
    path = args.path or ""
    if path and not path.endswith("SKILL.md"):
        path = path.rstrip("/") + "/SKILL.md"
    elif not path:
        path = "SKILL.md"

    url = f"https://raw.githubusercontent.com/{args.owner}/{args.repo}/{branch}/{path}"
    req = urllib.request.Request(url)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            content = resp.read().decode("utf-8")
            print(content)
    except urllib.error.HTTPError as e:
        print(f"获取失败 ({e.code}): {url}", file=sys.stderr)
        # 尝试其他常见路径
        alt_paths = [
            f".claude/skills/{args.path or ''}/SKILL.md",
            f".cursor/skills/{args.path or ''}/SKILL.md",
            f"skills/{args.path or ''}/SKILL.md",
        ]
        for alt in alt_paths:
            alt_url = f"https://raw.githubusercontent.com/{args.owner}/{args.repo}/{branch}/{alt}"
            try:
                req2 = urllib.request.Request(alt_url)
                with urllib.request.urlopen(req2, timeout=15) as resp2:
                    content = resp2.read().decode("utf-8")
                    print(f"# 找到于: {alt}\n")
                    print(content)
                    return
            except Exception:
                continue
        print("未能找到SKILL.md文件", file=sys.stderr)
        sys.exit(1)


def cmd_list_repo(args):
    """列出仓库中的所有技能。"""
    source = args.source
    if "/" not in source:
        print("格式错误，应为 owner/repo", file=sys.stderr)
        sys.exit(1)
    owner, repo = source.split("/", 1)

    gh_token = os.environ.get("GITHUB_TOKEN", "")

    # 通过GitHub API搜索SKILL.md文件
    url = f"https://api.github.com/search/code?q=filename:SKILL.md+repo:{owner}/{repo}"
    req = urllib.request.Request(url)
    req.add_header("Accept", "application/vnd.github.v3+json")
    req.add_header("User-Agent", "skill-scout")
    if gh_token:
        req.add_header("Authorization", f"token {gh_token}")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            skills = []
            for item in data.get("items", []):
                skills.append({
                    "path": item["path"],
                    "name": item["path"].rsplit("/", 1)[0] if "/" in item["path"] else "(root)",
                    "url": item["html_url"],
                })
            result = {"repo": source, "total": len(skills), "skills": skills}
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except urllib.error.HTTPError as e:
        if e.code == 401:
            print("GitHub代码搜索API需要认证。请设置 GITHUB_TOKEN 环境变量。", file=sys.stderr)
            print("或使用 WebSearch/WebFetch 直接浏览仓库。", file=sys.stderr)

            # 尝试通过 GitHub Trees API（不需要认证）列出文件
            print(f"\n尝试通过 Trees API 扫描仓库...", file=sys.stderr)
            tree_url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/main?recursive=1"
            req2 = urllib.request.Request(tree_url)
            req2.add_header("User-Agent", "skill-scout")
            if gh_token:
                req2.add_header("Authorization", f"token {gh_token}")
            try:
                with urllib.request.urlopen(req2, timeout=30) as resp2:
                    tree_data = json.loads(resp2.read().decode("utf-8"))
                    skills = []
                    for item in tree_data.get("tree", []):
                        if item["path"].endswith("SKILL.md") and item["type"] == "blob":
                            path = item["path"]
                            skills.append({
                                "path": path,
                                "name": path.rsplit("/", 1)[0] if "/" in path else "(root)",
                                "url": f"https://github.com/{owner}/{repo}/blob/main/{path}",
                            })
                    result = {"repo": source, "total": len(skills), "skills": skills}
                    print(json.dumps(result, ensure_ascii=False, indent=2))
            except Exception as e2:
                print(f"Trees API 也失败了: {e2}", file=sys.stderr)
                sys.exit(1)
        else:
            print(f"GitHub API错误 ({e.code})", file=sys.stderr)
            sys.exit(1)


def cmd_batch_search(args):
    """批量搜索多个关键词。"""
    keywords_file = args.keywords_file
    if not os.path.exists(keywords_file):
        print(f"文件不存在: {keywords_file}", file=sys.stderr)
        sys.exit(1)

    with open(keywords_file, "r", encoding="utf-8") as f:
        keywords = [line.strip() for line in f if line.strip() and not line.startswith("#")]

    results = {}
    for kw in keywords:
        print(f"搜索: {kw} ...", file=sys.stderr)
        params = {"q": kw, "limit": args.limit}
        if args.sort:
            params["sortBy"] = args.sort
        try:
            data = api_request("/skills/search", params)
            results[kw] = data
        except SystemExit:
            results[kw] = {"error": "搜索失败"}
            continue

    output = {
        "timestamp": datetime.now().isoformat(),
        "total_keywords": len(keywords),
        "results": results,
    }

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)
        print(f"结果已保存到: {args.output}", file=sys.stderr)
    else:
        print(json.dumps(output, ensure_ascii=False, indent=2))


def cmd_categories(args):
    """列出所有分类（使用内置数据，不需要API key）。"""
    total = sum(c["count"] for c in KNOWN_CATEGORIES)
    output = {
        "total_skills": total,
        "total_categories": len(KNOWN_CATEGORIES),
        "categories": KNOWN_CATEGORIES,
        "browse_url": "https://skillsmp.com/categories",
        "note": "分类数据为近期快照，实际数量可能有变化。",
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def search_clawhub(query: str):
    """在 clawhub.ai 上搜索技能"""
    url = f"https://clawhub.ai/api/v1/search?q={urllib.parse.quote(query)}"
    headers = {
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko)"
    }
    
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            results = data.get("results", [])
            
            if not results:
                print(f"未在 ClawHub 找到关于 '{query}' 的技能。")
                return
                
            print(f"\n在 ClawHub 找到 {len(results)} 个技能:\n")
            for i, skill in enumerate(results, 1):
                print(f"[{i}] {skill.get('displayName', skill.get('slug'))} (ID: {skill.get('slug')})")
                print(f"    评分: {skill.get('score', 0):.2f}")
                summary = skill.get("summary", "")
                if len(summary) > 100:
                    summary = summary[:97] + "..."
                print(f"    描述: {summary}")
                print(f"    链接: https://clawhub.ai/skills/{skill.get('slug')}\n")
    except urllib.error.HTTPError as e:
        print(f"ClawHub 请求失败: HTTP {e.code}")
    except Exception as e:
        print(f"ClawHub 请求出错: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="SkillsMP 技能搜索与分析工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", help="子命令")

    # search
    p_search = sub.add_parser("search", help="关键词搜索")
    p_search.add_argument("query", help="搜索关键词")
    p_search.add_argument("--page", type=int, default=1)
    p_search.add_argument("--limit", type=int, default=20)
    p_search.add_argument("--sort", choices=["stars", "recent"], default="stars")

    # ai-search
    p_ai = sub.add_parser("ai-search", help="AI语义搜索")
    p_ai.add_argument("query", help="自然语言查询")

    # get-content
    p_get = sub.add_parser("get-content", help="获取技能SKILL.md内容")
    p_get.add_argument("owner", help="GitHub用户名/组织")
    p_get.add_argument("repo", help="仓库名")
    p_get.add_argument("--path", help="技能文件夹路径")
    p_get.add_argument("--branch", default="main")

    # list-repo
    p_list = sub.add_parser("list-repo", help="列出仓库中的技能")
    p_list.add_argument("source", help="GitHub owner/repo")

    # batch-search
    p_batch = sub.add_parser("batch-search", help="批量搜索")
    p_batch.add_argument("keywords_file", help="关键词文件（每行一个）")
    p_batch.add_argument("--limit", type=int, default=10)
    p_batch.add_argument("--sort", choices=["stars", "recent"], default="stars")
    p_batch.add_argument("--output", "-o", help="输出JSON文件路径")

    # categories
    sub.add_parser("categories", help="列出所有分类")

    # === 添加 ClawHub 搜索子命令 ===
    p_clawhub = sub.add_parser("clawhub", help="在 clawhub.ai 上搜索技能")
    p_clawhub.add_argument("query", help="搜索关键词")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    handlers = {
        "search": cmd_search,
        "ai-search": cmd_ai_search,
        "get-content": cmd_get_content,
        "list-repo": cmd_list_repo,
        "batch-search": cmd_batch_search,
        "categories": cmd_categories,
    }
    
    if args.command == "clawhub":
        search_clawhub(args.query)
    else:
        handlers[args.command](args)


if __name__ == "__main__":
    main()
