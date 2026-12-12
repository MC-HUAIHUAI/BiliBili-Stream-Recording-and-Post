"""B 站扫码登录（自实现，不依赖 bilibili_api 的解析逻辑）。

流程：
1. GET  passport-login/web/qrcode/generate  → 拿 qrcode_key + 二维码内容
2. 本地渲染二维码（qrcode + PIL）
3. 轮询 passport-login/web/qrcode/poll      → 86101 未扫 / 86090 已扫待确认 / 86038 过期 / 0 成功
4. 成功后用 requests.Session 访问返回的 crossDomain 地址，
   从服务器下发的 Set-Cookie 里取 SESSDATA / bili_jct / DedeUserID（比解析 URL 字符串可靠）
5. 补取 buvid3，把 5 个字段交给界面

之前用 bilibili_api.login_v2 时它的 DONE 分支按固定前缀切 URL 查 Cookie，
B 站改了返回格式后会解析出空串（状态却是登录成功），导致保存了空 Cookie。
"""

import io
import queue
import threading
import time
from urllib.parse import parse_qs, unquote, urlparse

import qrcode
import requests
from PIL import Image

# 事件类型
EV_QR = "qr"
EV_STATE = "state"
EV_DONE = "done"
EV_ERROR = "error"

# 状态（与 bilibili_api 的枚举保持同样的字符串语义，界面直接显示中文）
ST_WAIT = "wait"        # 未扫码
ST_SCAN = "scan"        # 已扫码待确认
ST_TIMEOUT = "timeout"  # 二维码过期
ST_DONE = "done"

STATE_TEXT = {
    ST_WAIT: "等待扫码",
    ST_SCAN: "已扫码，请在手机上确认登录",
    ST_TIMEOUT: "二维码已过期",
    ST_DONE: "登录成功",
}

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
BASE = "https://passport.bilibili.com/x/passport-login/web/qrcode"
SPI_URL = "https://api.bilibili.com/x/frontend/finger/spi"

COOKIE_KEYS = ("SESSDATA", "bili_jct", "DedeUserID")


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Referer": "https://www.bilibili.com/"})
    return s


def fetch_buvid3(session: requests.Session = None) -> str:
    """取一个 buvid3（扫码接口本身不返回，但录制拉流和投稿都要）。"""
    try:
        s = session or _session()
        d = s.get(SPI_URL, timeout=10).json()
        return str((d.get("data") or {}).get("b_3") or "")
    except Exception:
        return ""


def _cookies_from_url(url: str) -> dict:
    """兜底：万一 Set-Cookie 没拿到，从 crossDomain URL 的 query 里解析。"""
    out = {}
    try:
        decoded = unquote(url)
        q = parse_qs(urlparse(decoded).query)
        for key in COOKIE_KEYS:
            vals = q.get(key)
            if vals:
                out[key] = vals[0]
    except Exception:
        pass
    return out


def _cookie_value(jar, name: str) -> str:
    """从 cookie jar 里取某个 cookie。

    同名的 SESSDATA 可能同时存在于 .bilibili.com 和 passport.bilibili.com 两个域，
    requests 的 jar.get(name) 遇到重复会抛 CookieConflictError，所以这里手动挑。
    """
    try:
        items = [(getattr(c, "domain", "") or "", c.value or "") for c in jar if c.name == name]
    except Exception:
        return ""
    if not items:
        return ""
    # 优先主域 .bilibili.com（passport.bilibili.com 上的同名 cookie 可能是中间态）
    for want in (".bilibili.com", "bilibili.com"):
        for domain, value in items:
            if domain == want and value:
                return value
    for domain, value in items:
        if "bilibili.com" in domain and value:
            return value
    return items[0][1]


class QrLoginSession:
    """一次扫码登录会话，start() 后从 queue 读事件。"""

    def __init__(self, log=None, poll_interval: float = 2.0):
        self._log = log or (lambda msg: None)
        self.queue: "queue.Queue[dict]" = queue.Queue()
        self.poll_interval = poll_interval
        self._stop = threading.Event()
        self._thread = None

    @property
    def alive(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self) -> None:
        self._stop.clear()
        if self.alive:
            return
        self._thread = threading.Thread(target=self._run, name="qr-login", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def _emit(self, type_: str, **kw) -> None:
        self.queue.put({"type": type_, **kw})

    # ---------- 内部 ----------
    def _run(self) -> None:
        session = _session()
        try:
            gen = session.get(f"{BASE}/generate", timeout=15).json()
            if gen.get("code") != 0:
                raise RuntimeError(f"获取二维码失败: {gen.get('message')}")
            data = gen.get("data") or {}
            qr_url = data.get("url") or ""
            qr_key = data.get("qrcode_key") or ""
            if not qr_url or not qr_key:
                raise RuntimeError("二维码数据不完整")

            img = self._render_qr(qr_url)
            self._emit(EV_QR, image=img)
            self._log("[登录] 二维码已生成，请用 B站 手机客户端扫码。")

            last_state = None
            expired = False
            while not self._stop.is_set() and not expired:
                resp = session.get(
                    f"{BASE}/poll", params={"qrcode_key": qr_key, "source": "main-fe-header"}, timeout=15
                ).json()
                if resp.get("code") != 0:
                    raise RuntimeError(f"轮询失败: {resp.get('message')}")
                d = resp.get("data") or {}
                # 注意：外层 code 恒为 0，真正状态在内层 data.code
                inner = d.get("code")

                if inner == 0:
                    self._emit(EV_STATE, state=ST_DONE)
                    self._log("[登录] 状态：登录成功")
                    cred = self._collect_credentials(session, d)
                    if not cred.get("sessdata"):
                        raise RuntimeError("登录成功但没拿到 SESSDATA，请重试")
                    self._emit(EV_DONE, cred=cred)
                    return

                state = ST_WAIT
                if inner == 86090:
                    state = ST_SCAN
                elif inner == 86038:
                    state = ST_TIMEOUT
                    expired = True

                if state != last_state:
                    last_state = state
                    self._emit(EV_STATE, state=state)
                    self._log(f"[登录] 状态：{STATE_TEXT.get(state, state)}")
                if expired:
                    return

                time.sleep(self.poll_interval)
        except Exception as e:
            msg = str(e) or e.__class__.__name__
            if not self._stop.is_set():
                self._emit(EV_ERROR, msg=msg)
                self._log(f"[登录] 扫码登录失败: {msg}")

    def _collect_credentials(self, session: requests.Session, data: dict) -> dict:
        """优先用 Set-Cookie，拿不到再从 URL 解析。"""
        cross_url = str(data.get("url") or "")
        if cross_url:
            try:
                session.get(cross_url, allow_redirects=False, timeout=15)
            except Exception:
                pass

        cred = {
            "sessdata": _cookie_value(session.cookies, "SESSDATA"),
            "bili_jct": _cookie_value(session.cookies, "bili_jct"),
            "dedeuserid": _cookie_value(session.cookies, "DedeUserID"),
            "ac_time_value": str(data.get("refresh_token") or ""),
            "buvid3": "",
        }
        fallback = _cookies_from_url(cross_url)
        for k, v in fallback.items():
            key = {"SESSDATA": "sessdata", "bili_jct": "bili_jct", "DedeUserID": "dedeuserid"}[k]
            if not cred.get(key):
                cred[key] = v

        cred["buvid3"] = fetch_buvid3(session)
        if not cred["buvid3"]:
            self._log("[登录] 警告：未能取到 buvid3，投稿可能受影响。")
        return cred

    @staticmethod
    def _render_qr(content: str) -> Image.Image:
        qr = qrcode.QRCode(border=2)
        qr.add_data(content)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        return Image.open(buf).convert("RGB")


# ---------------- Cookie 自动续期 ----------------
# 扫码登录返回的 ac_time_value 就是 refresh_token，Cookie 过期后可以用它静默换一套新的，
# 用户扫一次码之后就不用再管（除非改密码等账号环境变化）。


def _cred_from_cfg(cfg: dict):
    from bilibili_api.utils.network import Credential

    return Credential(
        sessdata=cfg.get("sessdata") or None,
        bili_jct=cfg.get("bili_jct") or None,
        buvid3=cfg.get("buvid3") or None,
        dedeuserid=cfg.get("dedeuserid") or None,
        ac_time_value=cfg.get("ac_time_value") or None,
    )


def _cred_to_dict(cred) -> dict:
    return {
        "sessdata": cred.sessdata or "",
        "bili_jct": cred.bili_jct or "",
        "buvid3": cred.buvid3 or "",
        "dedeuserid": cred.dedeuserid or "",
        "ac_time_value": cred.ac_time_value or "",
    }


async def _refresh_async(cfg: dict):
    cred = _cred_from_cfg(cfg)
    if not (cred.ac_time_value and cred.sessdata):
        return None
    try:
        await cred.refresh()
    except Exception:
        return None
    return _cred_to_dict(cred)


def refresh_credential(cfg: dict) -> dict:
    """用 ac_time_value 静默续期 Cookie，失败返回 None。

    内部会新建事件循环，应在后台线程调用。
    """
    import asyncio

    try:
        return asyncio.run(_refresh_async(cfg))
    except Exception:
        return None
