#!/usr/bin/env python3
"""本地技能仓库管理与搜索工具。

管理本地拉取的技能仓库（git pull 更新），构建索引，支持关键词搜索。

用法:
  # 查看已配置的仓库
  python3 local_search.py list-repos

  # 添加新仓库
  python3 local_search.py add-repo /path/to/repo --name my-skills --pattern "skills/*/SKILL.md"

  # 更新仓库（git pull）
  python3 local_search.py update            # 更新全部
  python3 local_search.py update --repo openclaw-skills  # 更新指定仓库

  # 构建/重建索引
  python3 local_search.py index             # 全部重建
  python3 local_search.py index --repo openclaw-skills

  # 搜索技能
  python3 local_search.py search "contract review"
  python3 local_search.py search "PDF处理" --limit 10

  # 查看索引统计
  python3 local_search.py stats

  # 查看某个技能的详细内容
  python3 local_search.py show <skill-id>
"""

import argparse
import glob
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_SCOUT_DIR = SCRIPT_DIR.parent
REPOS_CONFIG = SKILL_SCOUT_DIR / "references" / "local-repos.json"
INDEX_DIR = SKILL_SCOUT_DIR / "index"
INDEX_FILE = INDEX_DIR / "skills-index.json"
BM25_INDEX_FILE = INDEX_DIR / "bm25-index.json"


def load_repos_config():
    if not REPOS_CONFIG.exists():
        return {"repos": []}
    with open(REPOS_CONFIG, "r", encoding="utf-8") as f:
        return json.load(f)


def save_repos_config(config):
    with open(REPOS_CONFIG, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    print(f"配置已保存: {REPOS_CONFIG}")


def load_index():
    if not INDEX_FILE.exists():
        return {"built_at": None, "total": 0, "skills": []}
    with open(INDEX_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_index(index_data):
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(index_data, f, ensure_ascii=False, indent=2)


def parse_frontmatter(filepath):
    """从 SKILL.md 中解析 YAML frontmatter。"""
    try:
        with open(filepath, "r", encoding="utf-8", errors="replace") as f:
            content = f.read(8192)  # 只读前 8K，frontmatter 足够了
    except Exception:
        return None

    if not content.startswith("---"):
        return None

    end = content.find("---", 3)
    if end == -1:
        return None

    fm_text = content[3:end].strip()
    result = {}
    for line in fm_text.split("\n"):
        line = line.strip()
        if ":" in line:
            key, _, val = line.partition(":")
            key = key.strip().lower()
            val = val.strip().strip('"').strip("'")
            if key in ("name", "description", "version", "homepage"):
                result[key] = val
    return result if result.get("name") or result.get("description") else None


def extract_tags_from_meta(skill_dir):
    """从 _meta.json 中提取标签信息。"""
    meta_path = Path(skill_dir) / "_meta.json"
    if not meta_path.exists():
        return []
    try:
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        return meta.get("tags", [])
    except Exception:
        return []


def find_skill_files(repo_path, pattern):
    """在仓库中查找所有 SKILL.md 文件。"""
    repo_path = Path(repo_path)
    if not repo_path.exists():
        print(f"  警告: 仓库路径不存在: {repo_path}", file=sys.stderr)
        return []

    # 支持多层级 glob 模式
    # 对于 openclaw 的 skills/{owner}/{name}/SKILL.md 模式
    # pattern 可能是 "skills/*/SKILL.md" 但实际是两层
    # 我们用递归查找更可靠
    results = []
    for root, dirs, files in os.walk(str(repo_path)):
        # 跳过 .git 目录
        dirs[:] = [d for d in dirs if d != ".git"]
        for fname in files:
            if fname.upper() == "SKILL.MD":
                results.append(os.path.join(root, fname))
    return results


def build_skill_entry(filepath, repo_name, repo_path):
    """为单个 SKILL.md 构建索引条目。"""
    fm = parse_frontmatter(filepath)
    if not fm:
        return None

    rel_path = os.path.relpath(filepath, repo_path)
    skill_dir = os.path.dirname(filepath)
    skill_dir_name = os.path.basename(skill_dir)

    # 从路径中提取 owner（如果有的话，如 openclaw 的 skills/owner/name/ 模式）
    parts = rel_path.split(os.sep)
    owner = ""
    if len(parts) >= 3 and parts[0] == "skills":
        owner = parts[1]

    tags = extract_tags_from_meta(skill_dir)

    name = fm.get("name", skill_dir_name)
    description = fm.get("description", "")

    # 生成唯一 ID
    skill_id = f"{repo_name}:{rel_path.replace(os.sep, '/').replace('/SKILL.md', '').replace('/skill.md', '')}"

    return {
        "id": skill_id,
        "name": name,
        "description": description,
        "owner": owner,
        "repo": repo_name,
        "path": str(filepath),
        "rel_path": rel_path,
        "version": fm.get("version", ""),
        "homepage": fm.get("homepage", ""),
        "tags": tags,
    }


def parse_awesome_skills(filepath, repo_name, repo_path):
    """为 awesome 列表格式的 Markdown 文件解析技能条目。"""
    skills = []
    category = os.path.basename(filepath).replace('.md', '')
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                # 匹配 "- [name](url) - description"
                match = re.match(r'^-\s+\[(.*?)\]\((.*?)\)\s+[-—]\s+(.*)$', line)
                if match:
                    name = match.group(1).strip()
                    url = match.group(2).strip()
                    desc = match.group(3).strip()
                    
                    # 解析 owner (URL 常为 https://clawskills.sh/skills/owner-name)
                    owner = ""
                    if "/skills/" in url:
                        slug = url.split("/skills/")[-1].strip("/")
                        if "-" in slug:
                            owner = slug.split("-")[0]
                            
                    skill_id = f"{repo_name}:{category}/{name}"
                    
                    skills.append({
                        "id": skill_id,
                        "name": name,
                        "description": desc,
                        "owner": owner,
                        "repo": repo_name,
                        "path": str(filepath),
                        "rel_path": os.path.relpath(filepath, repo_path),
                        "version": "",
                        "homepage": url,
                        "tags": [category],
                    })
    except Exception as e:
        print(f"解析 {filepath} 出错: {e}", file=sys.stderr)
    return skills


def tokenize(text):
    """分词：英文按空格/标点分割并提取子词，中文按 unigram + bigram。返回 list（含重复，用于 TF 计算）。"""
    text = text.lower()
    tokens = []

    # 英文单词（保留连字符内部件）
    for w in re.findall(r'[a-z][a-z0-9]*', text):
        if len(w) >= 2:
            tokens.append(w)
    # 带连字符的复合词也拆开: "contract-review" → "contract", "review" 已经被上面匹配

    # 数字（版本号等）
    for w in re.findall(r'[0-9]+', text):
        tokens.append(w)

    # 中文 unigram + bigram
    chinese_segs = re.findall(r'[\u4e00-\u9fff]+', text)
    for seg in chinese_segs:
        for i in range(len(seg)):
            tokens.append(seg[i])
            if i + 1 < len(seg):
                tokens.append(seg[i:i+2])
            if i + 2 < len(seg):
                tokens.append(seg[i:i+3])  # trigram 提升中文短语匹配

    return tokens


def tokenize_unique(text):
    """分词并去重，返回 set。用于查询端。"""
    return set(tokenize(text))


# ============ BM25 引擎 ============

import math
from collections import Counter


class BM25Index:
    """BM25 倒排索引。支持构建、保存、加载、搜索。"""

    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        # 倒排索引: {token: {doc_id: tf, ...}}
        self.inverted = {}
        # 文档长度: {doc_id: token_count}
        self.doc_lengths = {}
        # 文档总数
        self.N = 0
        # 平均文档长度
        self.avgdl = 0.0
        # name 字段的倒排索引（用于 name 加权）
        self.name_inverted = {}
        # doc_id → skill index 映射
        self.doc_ids = []

    def build(self, skills):
        """从技能列表构建 BM25 索引。"""
        self.N = len(skills)
        self.doc_ids = []
        self.inverted = {}
        self.name_inverted = {}
        self.doc_lengths = {}
        total_length = 0

        for i, skill in enumerate(skills):
            doc_id = i
            self.doc_ids.append(skill.get("id", str(i)))

            name = (skill.get("name") or "")
            desc = (skill.get("description") or "")
            tags = " ".join(skill.get("tags", []))
            # name 权重 x3：把 name 重复 3 次来提升其在 BM25 中的影响
            text = f"{name} {name} {name} {desc} {tags}"

            tokens = tokenize(text)
            self.doc_lengths[doc_id] = len(tokens)
            total_length += len(tokens)

            # 主倒排索引
            tf = Counter(tokens)
            for token, count in tf.items():
                if token not in self.inverted:
                    self.inverted[token] = {}
                self.inverted[token][doc_id] = count

            # name 专用倒排索引
            name_tokens = tokenize(name)
            name_tf = Counter(name_tokens)
            for token, count in name_tf.items():
                if token not in self.name_inverted:
                    self.name_inverted[token] = set()
                self.name_inverted[token].add(doc_id)

        self.avgdl = total_length / self.N if self.N > 0 else 1.0

    def _idf(self, token):
        """计算 IDF(token) = log((N - df + 0.5) / (df + 0.5) + 1)"""
        df = len(self.inverted.get(token, {}))
        if df == 0:
            return 0.0
        return math.log((self.N - df + 0.5) / (df + 0.5) + 1.0)

    def search(self, query, top_k=20):
        """BM25 搜索，返回 [(doc_id, score), ...] top_k 结果。"""
        query_tokens = tokenize_unique(query)
        if not query_tokens:
            return []

        # 收集候选文档（只看至少匹配一个 token 的）
        candidates = set()
        for token in query_tokens:
            if token in self.inverted:
                candidates.update(self.inverted[token].keys())

        if not candidates:
            return []

        # BM25 打分
        scores = {}
        for doc_id in candidates:
            score = 0.0
            dl = self.doc_lengths.get(doc_id, 1)

            for token in query_tokens:
                idf = self._idf(token)
                tf = self.inverted.get(token, {}).get(doc_id, 0)
                if tf == 0:
                    continue
                # BM25 公式
                numerator = tf * (self.k1 + 1)
                denominator = tf + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                score += idf * numerator / denominator

            # name 精确匹配加分
            query_lower = query.lower()
            # 如果整个查询是某个 name 的子串，大幅加分
            # 这个在 search 函数中通过 skills 列表实现

            if score > 0:
                scores[doc_id] = score

        # 按分数降序排列
        ranked = sorted(scores.items(), key=lambda x: -x[1])
        return ranked[:top_k]

    def save(self, filepath):
        """保存索引到 JSON 文件。"""
        # 将 inverted 中的 int key 转为 str（JSON 要求）
        inverted_ser = {}
        for token, postings in self.inverted.items():
            inverted_ser[token] = {str(k): v for k, v in postings.items()}

        name_inv_ser = {}
        for token, doc_ids in self.name_inverted.items():
            name_inv_ser[token] = list(doc_ids)

        data = {
            "k1": self.k1,
            "b": self.b,
            "N": self.N,
            "avgdl": self.avgdl,
            "doc_ids": self.doc_ids,
            "doc_lengths": {str(k): v for k, v in self.doc_lengths.items()},
            "inverted": inverted_ser,
            "name_inverted": name_inv_ser,
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)
        return os.path.getsize(filepath)

    @classmethod
    def load(cls, filepath):
        """从 JSON 文件加载索引。"""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        idx = cls(k1=data.get("k1", 1.5), b=data.get("b", 0.75))
        idx.N = data["N"]
        idx.avgdl = data["avgdl"]
        idx.doc_ids = data["doc_ids"]
        idx.doc_lengths = {int(k): v for k, v in data["doc_lengths"].items()}

        idx.inverted = {}
        for token, postings in data["inverted"].items():
            idx.inverted[token] = {int(k): v for k, v in postings.items()}

        idx.name_inverted = {}
        for token, doc_ids in data.get("name_inverted", {}).items():
            idx.name_inverted[token] = set(doc_ids)

        return idx


# ============ 子命令 ============

def cmd_list_repos(args):
    config = load_repos_config()
    repos = config.get("repos", [])
    if not repos:
        print("未配置任何本地仓库。使用 add-repo 添加。")
        return
    print(json.dumps(repos, ensure_ascii=False, indent=2))


def cmd_add_repo(args):
    config = load_repos_config()
    path = os.path.abspath(args.path)
    if not os.path.isdir(path):
        print(f"错误: 目录不存在: {path}", file=sys.stderr)
        sys.exit(1)

    name = args.name or os.path.basename(path)
    pattern = args.pattern or "*/SKILL.md"

    # 检查是否已存在
    for r in config["repos"]:
        if r["path"] == path or r["name"] == name:
            print(f"仓库已存在: {name} ({path})")
            return

    # 检测 git remote
    remote = ""
    try:
        result = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=path, capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            remote = result.stdout.strip()
    except Exception:
        pass

    desc = args.description or ""

    config["repos"].append({
        "name": name,
        "path": path,
        "remote": remote,
        "skill_pattern": pattern,
        "description": desc,
    })
    save_repos_config(config)
    print(f"已添加仓库: {name} ({path})")


def cmd_update(args):
    config = load_repos_config()
    repos = config.get("repos", [])

    targets = repos
    if args.repo:
        targets = [r for r in repos if r["name"] == args.repo]
        if not targets:
            print(f"未找到仓库: {args.repo}", file=sys.stderr)
            sys.exit(1)

    for repo in targets:
        path = repo["path"]
        name = repo["name"]
        print(f"更新 {name} ({path}) ...")

        if not os.path.isdir(path):
            print(f"  路径不存在，跳过", file=sys.stderr)
            continue

        try:
            result = subprocess.run(
                ["git", "pull", "--ff-only"],
                cwd=path, capture_output=True, text=True, timeout=120
            )
            if result.returncode == 0:
                output = result.stdout.strip()
                if "Already up to date" in output or "已经是最新" in output:
                    print(f"  已是最新")
                else:
                    print(f"  更新成功: {output[:200]}")
            else:
                print(f"  更新失败: {result.stderr.strip()[:200]}", file=sys.stderr)
        except subprocess.TimeoutExpired:
            print(f"  超时（120s），跳过", file=sys.stderr)
        except Exception as e:
            print(f"  错误: {e}", file=sys.stderr)


def cmd_index(args):
    config = load_repos_config()
    repos = config.get("repos", [])

    targets = repos
    if args.repo:
        targets = [r for r in repos if r["name"] == args.repo]
        if not targets:
            print(f"未找到仓库: {args.repo}", file=sys.stderr)
            sys.exit(1)

    # 如果只更新部分仓库，保留其他仓库的索引
    existing_index = load_index()
    if args.repo and existing_index.get("skills"):
        other_skills = [s for s in existing_index["skills"] if s["repo"] != args.repo]
    else:
        other_skills = []

    all_skills = list(other_skills)

    for repo in targets:
        path = repo["path"]
        name = repo["name"]
        pattern = repo.get("skill_pattern", "*/SKILL.md")

        print(f"索引 {name} ({path}) ...", file=sys.stderr)

        count = 0
        if "awesome-openclaw" in name or repo.get("format") == "awesome-list":
            cat_dir = os.path.join(path, "categories")
            if os.path.exists(cat_dir):
                files = glob.glob(os.path.join(cat_dir, "*.md"))
                print(f"  找到 {len(files)} 个分类文件", file=sys.stderr)
                for fp in files:
                    skills = parse_awesome_skills(fp, name, path)
                    all_skills.extend(skills)
                    count += len(skills)
        else:
            files = find_skill_files(path, pattern)
            print(f"  找到 {len(files)} 个 SKILL.md 文件", file=sys.stderr)
            for fp in files:
                entry = build_skill_entry(fp, name, path)
                if entry:
                    all_skills.append(entry)
                    count += 1

        print(f"  成功索引 {count} 个技能", file=sys.stderr)

    index_data = {
        "built_at": datetime.now().isoformat(),
        "total": len(all_skills),
        "repos": {r["name"]: r["path"] for r in repos},
        "skills": all_skills,
    }
    save_index(index_data)
    print(f"\n索引完成: 共 {len(all_skills)} 个技能，保存到 {INDEX_FILE}", file=sys.stderr)

    # 构建 BM25 倒排索引
    print(f"构建 BM25 倒排索引 ...", file=sys.stderr)
    bm25 = BM25Index()
    bm25.build(all_skills)
    bm25_size = bm25.save(BM25_INDEX_FILE)
    vocab_size = len(bm25.inverted)
    print(f"BM25 索引完成: {vocab_size} 个词项, {bm25_size // 1024}KB, 保存到 {BM25_INDEX_FILE}", file=sys.stderr)

    # 输出摘要到 stdout
    summary = {
        "built_at": index_data["built_at"],
        "total": index_data["total"],
        "by_repo": {},
        "bm25": {
            "vocab_size": vocab_size,
            "avg_doc_length": round(bm25.avgdl, 1),
            "index_size_kb": round(bm25_size / 1024, 1),
        },
    }
    for s in all_skills:
        repo_name = s["repo"]
        summary["by_repo"][repo_name] = summary["by_repo"].get(repo_name, 0) + 1
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def cmd_search(args):
    index = load_index()
    if not index.get("skills"):
        print("索引为空。请先运行: python3 local_search.py index", file=sys.stderr)
        sys.exit(1)

    query = args.query.strip()
    if not query:
        print("查询为空", file=sys.stderr)
        sys.exit(1)

    skills = index["skills"]
    limit = args.limit

    # 优先使用 BM25 索引
    if BM25_INDEX_FILE.exists():
        bm25 = BM25Index.load(BM25_INDEX_FILE)
        ranked = bm25.search(query, top_k=limit * 5)  # 多取一些，后面可能要过滤仓库

        # 完整查询子串精确匹配加分（name/desc 中包含完整查询）
        query_lower = query.lower()
        boosted = []
        for doc_id, score in ranked:
            if doc_id < len(skills):
                s = skills[doc_id]
                bonus = 0.0
                name_lower = (s.get("name") or "").lower()
                desc_lower = (s.get("description") or "").lower()
                if query_lower in name_lower:
                    bonus += score * 2.0  # name 精确匹配：总分 x3
                elif query_lower in desc_lower:
                    bonus += score * 0.5  # desc 精确匹配：总分 x1.5
                boosted.append((doc_id, score + bonus))
            else:
                boosted.append((doc_id, score))

        boosted.sort(key=lambda x: -x[1])

        # 过滤仓库
        if args.repo:
            boosted = [(did, sc) for did, sc in boosted if skills[did]["repo"] == args.repo]

        results_raw = boosted[:limit]

        output = {
            "query": query,
            "engine": "bm25",
            "total_matches": len(boosted),
            "showing": len(results_raw),
            "results": [],
        }

        for doc_id, sc in results_raw:
            s = skills[doc_id]
            entry = {
                "score": round(sc, 2),
                "id": s["id"],
                "name": s["name"],
                "description": s["description"][:200] if s.get("description") else "",
                "repo": s["repo"],
                "path": s["path"],
            }
            if s.get("owner"):
                entry["owner"] = s["owner"]
            if s.get("tags"):
                entry["tags"] = s["tags"]
            output["results"].append(entry)

    else:
        # 回退到旧的线性扫描（BM25 索引不存在时）
        print("BM25 索引不存在，使用旧版搜索。建议运行: python3 local_search.py index", file=sys.stderr)
        query_lower = query.lower()
        query_tokens = tokenize_unique(query)

        if not query_tokens:
            print("查询为空", file=sys.stderr)
            sys.exit(1)

        if args.repo:
            skills = [s for s in skills if s["repo"] == args.repo]

        scored = []
        for s in skills:
            name = (s.get("name") or "").lower()
            desc = (s.get("description") or "").lower()
            searchable = f"{name} {desc}"
            skill_tokens = tokenize_unique(searchable)
            matched = query_tokens & skill_tokens
            if matched:
                score = len(matched) / len(query_tokens) * 30
                if query_lower in name:
                    score += 100
                if query_lower in desc:
                    score += 50
                scored.append((score, s))

        scored.sort(key=lambda x: -x[0])
        results_raw = scored[:limit]

        output = {
            "query": query,
            "engine": "legacy",
            "total_matches": len(scored),
            "showing": len(results_raw),
            "results": [],
        }

        for sc, s in results_raw:
            entry = {
                "score": round(sc, 1),
                "id": s["id"],
                "name": s["name"],
                "description": s["description"][:200] if s.get("description") else "",
                "repo": s["repo"],
                "path": s["path"],
            }
            if s.get("owner"):
                entry["owner"] = s["owner"]
            output["results"].append(entry)

    print(json.dumps(output, ensure_ascii=False, indent=2))


def cmd_show(args):
    index = load_index()
    skill_id = args.skill_id

    found = None
    for s in index.get("skills", []):
        if s["id"] == skill_id:
            found = s
            break

    if not found:
        # 模糊匹配 name
        for s in index.get("skills", []):
            if skill_id.lower() in s.get("name", "").lower():
                found = s
                break

    if not found:
        print(f"未找到技能: {skill_id}", file=sys.stderr)
        sys.exit(1)

    filepath = found["path"]
    if not os.path.exists(filepath):
        print(f"文件不存在: {filepath}", file=sys.stderr)
        sys.exit(1)

    # 输出元信息
    meta = {k: v for k, v in found.items() if k != "path" and v}
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    print("\n--- SKILL.md 内容 ---\n")

    with open(filepath, "r", encoding="utf-8", errors="replace") as f:
        print(f.read())


def cmd_stats(args):
    index = load_index()
    if not index.get("skills"):
        print("索引为空。请先运行: python3 local_search.py index")
        return

    by_repo = {}
    with_desc = 0
    with_tags = 0
    for s in index["skills"]:
        repo = s["repo"]
        by_repo[repo] = by_repo.get(repo, 0) + 1
        if s.get("description"):
            with_desc += 1
        if s.get("tags"):
            with_tags += 1

    output = {
        "built_at": index.get("built_at"),
        "total_skills": index["total"],
        "by_repo": by_repo,
        "with_description": with_desc,
        "with_tags": with_tags,
        "index_file": str(INDEX_FILE),
        "index_size_kb": round(INDEX_FILE.stat().st_size / 1024, 1) if INDEX_FILE.exists() else 0,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(
        description="本地技能仓库管理与搜索",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", help="子命令")

    # list-repos
    sub.add_parser("list-repos", help="列出已配置的本地仓库")

    # add-repo
    p_add = sub.add_parser("add-repo", help="添加新的本地仓库")
    p_add.add_argument("path", help="仓库本地路径")
    p_add.add_argument("--name", help="仓库名称（默认用目录名）")
    p_add.add_argument("--pattern", help="SKILL.md 搜索模式（默认 */SKILL.md）")
    p_add.add_argument("--description", help="仓库描述")

    # update
    p_update = sub.add_parser("update", help="更新仓库（git pull）")
    p_update.add_argument("--repo", help="指定仓库名（默认更新全部）")

    # index
    p_index = sub.add_parser("index", help="构建/重建搜索索引")
    p_index.add_argument("--repo", help="指定仓库名（默认全部重建）")

    # search
    p_search = sub.add_parser("search", help="搜索本地技能")
    p_search.add_argument("query", help="搜索关键词（支持中英文）")
    p_search.add_argument("--limit", type=int, default=20, help="返回结果数量")
    p_search.add_argument("--repo", help="限定在指定仓库中搜索")

    # show
    p_show = sub.add_parser("show", help="查看技能详情")
    p_show.add_argument("skill_id", help="技能ID或名称")

    # stats
    sub.add_parser("stats", help="查看索引统计信息")

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)

    handlers = {
        "list-repos": cmd_list_repos,
        "add-repo": cmd_add_repo,
        "update": cmd_update,
        "index": cmd_index,
        "search": cmd_search,
        "show": cmd_show,
        "stats": cmd_stats,
    }
    handlers[args.command](args)


if __name__ == "__main__":
    main()
