#!/usr/bin/env python3
"""repostat - GitHub repository statistics fetcher.

Single-file, zero-dependency CLI.
"""

import sys
import argparse
import json
from urllib.request import urlopen, Request


def api(path, token=None):
    url = f"https://api.github.com{path}"
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "repostat/1.0"}
    if token:
        headers["Authorization"] = f"token {token}"
    req = Request(url, headers=headers)
    return json.loads(urlopen(req, timeout=10).read())


def cmd_user(args):
    data = api(f"/users/{args.username}")
    print(f"  👤 {data['login']} ({data.get('name', '')})")
    print(f"  📍 {data.get('location', 'N/A')}")
    print(f"  📊 Repos: {data['public_repos']}")
    print(f"  👥 Followers: {data['followers']} / Following: {data['following']}")
    print(f"  📅 Joined: {data['created_at'][:10]}")
    if data.get("bio"):
        print(f"  📝 {data['bio']}")


def cmd_repos(args):
    page = 1
    all_repos = []
    while True:
        repos = api(f"/users/{args.username}/repos?per_page=100&page={page}&sort=updated")
        if not repos: break
        all_repos.extend(repos)
        if len(repos) < 100: break
        page += 1

    if args.sort == "stars":
        all_repos.sort(key=lambda r: r["stargazers_count"], reverse=True)
    elif args.sort == "size":
        all_repos.sort(key=lambda r: r["size"], reverse=True)

    total_stars = sum(r["stargazers_count"] for r in all_repos)
    total_size = sum(r["size"] for r in all_repos)
    langs = {}
    for r in all_repos:
        l = r.get("language") or "None"
        langs[l] = langs.get(l, 0) + 1

    for r in all_repos[:args.limit]:
        stars = f"⭐{r['stargazers_count']}" if r["stargazers_count"] else ""
        lang = r.get("language") or ""
        print(f"  {r['name']:30s} {lang:12s} {stars}")

    print(f"\n  {len(all_repos)} repos, {total_stars} total stars, {total_size/1024:.0f}MB")
    print(f"  Languages: {', '.join(f'{k}({v})' for k, v in sorted(langs.items(), key=lambda x: -x[1])[:5])}")


def cmd_repo(args):
    data = api(f"/repos/{args.repo}")
    print(f"  📦 {data['full_name']}")
    print(f"  📝 {data.get('description', 'N/A')}")
    print(f"  ⭐ Stars: {data['stargazers_count']}  🍴 Forks: {data['forks_count']}")
    print(f"  👁️  Watchers: {data['watchers_count']}  🐛 Issues: {data['open_issues_count']}")
    print(f"  📏 Size: {data['size']}KB  🔤 Language: {data.get('language', 'N/A')}")
    print(f"  📅 Created: {data['created_at'][:10]}  Updated: {data['updated_at'][:10]}")
    if data.get("license"):
        print(f"  📄 License: {data['license'].get('name', 'N/A')}")


def main():
    p = argparse.ArgumentParser(prog="repostat", description="GitHub statistics")
    sub = p.add_subparsers(dest="cmd")
    s = sub.add_parser("user", aliases=["u"], help="User profile"); s.add_argument("username")
    s = sub.add_parser("repos", aliases=["ls"], help="List repos")
    s.add_argument("username"); s.add_argument("-s", "--sort", choices=["updated", "stars", "size"], default="updated")
    s.add_argument("-n", "--limit", type=int, default=20)
    s = sub.add_parser("repo", aliases=["r"], help="Repo details"); s.add_argument("repo", help="owner/repo")
    args = p.parse_args()
    if not args.cmd: p.print_help(); return 1
    cmds = {"user": cmd_user, "u": cmd_user, "repos": cmd_repos, "ls": cmd_repos, "repo": cmd_repo, "r": cmd_repo}
    return cmds[args.cmd](args) or 0


if __name__ == "__main__":
    sys.exit(main())
