"""执行工作区的安全原语（rc.4）。纯标准库。

沿用 rc.3 的做法：工作区及其上级不能是链接；状态文件原子替换、拒链接；新文件排他创建；
目录加锁防并发；只读写调用方给出的工作区和 package 的目标目录。"""
from __future__ import annotations

import contextlib
import datetime
import fcntl
import hashlib
import json
import os
import re
import secrets
import stat
from pathlib import Path

META = "WORKSPACE.json"
WS_SCHEMA = "litviz.exec-workspace/v2"
OLD_SCHEMA = "litviz.execution-workspace/v1"
# 工作区里由插件管理、不得是链接的固定项
FIXED = ("材料", "文字稿", "intents", "geometry", "版本", "差异", "出图输入", "facts.json", "版本登记.json",
         "核定记录.json", "材料登记.json", "交付记录.json", "selection.json", "核定单.md", ".litviz.lock", META)


class Stop(Exception):
    """可预期的停止：code 2 用法，3 HOLD，4 依赖或完整性。"""

    def __init__(self, msg: str, code: int = 3, details: list[str] | None = None):
        super().__init__(msg)
        self.code = code
        self.details = list(details or ())


def require(cond, msg: str, code: int = 3, details: list[str] | None = None) -> None:
    if not cond:
        raise Stop(msg, code, details)


def now() -> str:
    return datetime.datetime.now().astimezone().replace(microsecond=0).isoformat()


def today() -> str:
    return datetime.date.today().isoformat()


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def read_json(p: Path):
    require(not p.is_symlink(), f"{p.name} 是链接，已停止。")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise Stop(f"缺少 {p.name}。") from None
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise Stop(f"{p.name} 不是合法的 UTF-8 JSON：{exc}") from None


def xwrite(p: Path, data: bytes, mode: int = 0o600) -> None:
    """排他创建（不覆盖、不跟随链接）。"""
    require(not p.is_symlink(), f"{p.name} 是链接，已停止。")
    try:
        fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    except FileExistsError:
        raise Stop(f"{p.name} 已存在，不覆盖。") from None
    except OSError:
        raise Stop(f"无法创建 {p.name}（不接受链接）。") from None
    with os.fdopen(fd, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def put(p: Path, text: str) -> None:
    """原子替换工作区内的自有状态文件（拒链接）。"""
    require(not p.is_symlink(), f"{p.name} 是链接，已停止。")
    tmp = p.with_name(f".{p.name}.{secrets.token_hex(6)}.tmp")
    xwrite(tmp, text.encode("utf-8"))
    try:
        os.replace(tmp, p)
    except BaseException:
        with contextlib.suppress(OSError):
            tmp.unlink()
        raise


def read_nofollow(p: Path, limit: int) -> bytes:
    """只读一次、不跟随链接、只收普通文件，超过 limit 字节拒收。"""
    try:
        fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        raise Stop("文件无法读取（不存在，或是链接）。") from None
    with os.fdopen(fd, "rb") as h:
        require(stat.S_ISREG(os.fstat(h.fileno()).st_mode), "只接受普通文件。")
        data = h.read(limit + 1)
    require(len(data) <= limit, f"文件超过 {limit // (1024 * 1024)} MiB 上限。")
    return data


def abspath(arg: str) -> Path:
    return Path(os.path.abspath(os.path.expanduser(arg)))


def fresh_dir(arg: str, what: str = "工作区") -> Path:
    """全新目录：不存在（新建 0700）或空目录。目录及其上级不能是链接。"""
    d = abspath(arg)
    require(not d.is_symlink() and not d.parent.is_symlink(), f"{what}或其上级目录是链接，已停止。")
    require(d.parent.is_dir(), f"{what}的上级目录不存在。")
    if d.exists():
        require(d.is_dir() and not any(d.iterdir()), f"需要全新（不存在或空）的{what}，不覆盖已有内容。")
    else:
        d.mkdir(mode=0o700)
    return d


def workspace(arg: str) -> tuple[Path, dict]:
    """已有工作区：须有 v2 登记，固定项都不是链接。rc.3 的旧工作区明确拒收。"""
    ws = abspath(arg)
    require(not ws.is_symlink() and not ws.parent.is_symlink(), "工作区或其上级目录是链接，已停止。")
    require(ws.is_dir() and (ws / META).is_file(), "不是本插件的执行工作区（缺 WORKSPACE.json）。先用 execution init 新建。")
    for name in FIXED:
        require(not (ws / name).is_symlink(), f"工作区里的 {name} 是链接，已停止。")
    meta = read_json(ws / META)
    if meta.get("schema") == OLD_SCHEMA:
        raise Stop("这是 rc.3 的旧工作区（CSV 勾选、只出时间线的流程），rc.4 不再支持。请用 execution init 新建工作区，"
                   "把原来的材料重新 add-source。")
    require(meta.get("schema") == WS_SCHEMA and re.fullmatch(r"[0-9a-f]{16}", str(meta.get("token", ""))),
            "工作区登记 WORKSPACE.json 无效。")
    return ws, meta


LOCK_NAME = ".litviz.lock"


@contextlib.contextmanager
def locked(ws: Path):
    """对工作区加排他锁，防两个命令同时改同一案件。锁的是工作区里的专用锁文件，
    不锁目录本身（引擎冻结时会对目录加锁，锁同一个对象会互相等死）。"""
    lp = ws / LOCK_NAME
    require(not lp.is_symlink(), "工作区里的锁文件是链接，已停止。")
    fd = os.open(lp, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Stop("另一个命令正在使用这个工作区，稍后再试。") from None
        yield
    finally:
        os.close(fd)


def ensure_subdir(ws: Path, name: str) -> Path:
    d = ws / name
    require(not d.is_symlink(), f"工作区里的 {name} 是链接，已停止。")
    d.mkdir(mode=0o700, exist_ok=True)
    return d


def safe_name(name: str, limit: int = 60) -> str:
    """原文件名去掉路径分隔、控制字符和首尾点，过长截断（保留扩展名）。"""
    stem, dot, ext = name.rpartition(".")
    if not dot:
        stem, ext = name, ""
    stem = re.sub(r"[\x00-\x1f\x7f/\\:]+", "_", stem).strip(" .") or "材料"
    ext = re.sub(r"[^0-9A-Za-z]", "", ext)[:8]
    stem = stem[:limit]
    return f"{stem}.{ext}" if ext else stem
