"""检查更新：从 GitHub Releases 订阅源读取最新版本。

设计要点：
- 首选 https://github.com/<repo>/releases.atom（RSS/Atom 订阅源，不受 API 速率限制）
- API 接口作为兜底（未鉴权有 60 次/小时的配额，容易撞 403）
- 全部走标准库，不增加运行时依赖
"""

import json
import urllib.request
import xml.etree.ElementTree as ET

REPO = "MC-HUAIHUAI/BiliBili-Stream-Recording-and-Post"
ATOM_URL = f"https://github.com/{REPO}/releases.atom"
API_URL = f"https://api.github.com/repos/{REPO}/releases/latest"

NS = {"atom": "http://www.w3.org/2005/Atom"}


def _version_tuple(tag: str):
    tag = str(tag or "").strip().lstrip("vV")
    parts = []
    for p in tag.split("."):
        num = ""
        for ch in p:
            if ch.isdigit():
                num += ch
            else:
                break
        if num:
            parts.append(int(num))
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


def is_newer(current: str, latest_tag: str) -> bool:
    try:
        return _version_tuple(latest_tag) > _version_tuple(current)
    except Exception:
        return False


def _tag_from_link(link: str) -> str:
    if "/releases/tag/" in link:
        return link.rsplit("/", 1)[-1].strip()
    return ""


def check_via_atom(timeout: float = 15.0) -> dict:
    req = urllib.request.Request(ATOM_URL, headers={"User-Agent": "BiliStreamRecorder-updater"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        root = ET.fromstring(resp.read())
    for entry in root.findall("atom:entry", NS):
        title = (entry.findtext("atom:title", "", NS) or "").strip()
        link = entry.findtext("atom:link", "", NS) or ""
        if link:
            href = entry.find("atom:link", NS).get("href", "")
            tag = _tag_from_link(href)
            if tag:
                return {"tag": tag, "name": title, "url": href}
    return {}


def check_via_api(timeout: float = 15.0) -> dict:
    req = urllib.request.Request(
        API_URL,
        headers={
            "User-Agent": "BiliStreamRecorder-updater",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return {
        "tag": str(data.get("tag_name") or ""),
        "name": str(data.get("name") or ""),
        "url": str(data.get("html_url") or ""),
    }


def check_latest(timeout: float = 30.0) -> dict:
    """返回最新 Release 信息，失败返回空 dict。"""
    try:
        info = check_via_atom(timeout)
        if info.get("tag"):
            return info
    except Exception:
        pass
    try:
        info = check_via_api(timeout)
        if info.get("tag"):
            return info
    except Exception:
        pass
    return {}
