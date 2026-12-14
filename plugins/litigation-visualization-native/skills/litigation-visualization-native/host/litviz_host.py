#!/usr/bin/env python3
"""litigation-visualization-native 宿主公开入口（标准库）。
  python3 host/litviz_host.py setup [--wheels <依赖伴包目录或 ZIP>] [--with-html]
      核锁内每个 wheel 的 sha256 → 在包外建受控 venv → 离线（--no-index）装入锁定 wheel → 真导入并核精确版本
  python3 host/litviz_host.py doctor
  python3 host/litviz_host.py vis-kit <上游直租工作区> <上游出件目录> <新可视化工作区> --case-id <ID>
      [--client-label …] [--matter-label …] [--materials-as-of YYYY-MM-DD] [--data-class identified|deidentified|synthetic]
  python3 host/litviz_host.py run <可视化工作区> <新输出目录> [--format pptx|html …] [--run-id …] [--failure-receipt …]
  python3 host/litviz_host.py vis-check <可视化工作区> <输出目录> --receipt <新JSON> [--compare <另一输出目录>]
  python3 host/litviz_host.py execution <子命令> …
      执行案件路线（rc.4，r4 全流程）：init / add-source / status / check / review / confirm / freeze / revise /
      build / verify / package / diff / demo。经受控 venv `python -I -B` 运行 host/execution/run_exec.py；默认 setup 即可。
      用法见 `execution` 不带子命令时的提示，以及 references/execution/00-总览.md。PDF/PNG 要本机 Google Chrome（--chrome 指路径）。
退出码：0 成功；2 用法；3 HOLD（业务/门/核对不通过）；4 依赖或插件完整性问题。
受控环境位置：$LITVIZ_NATIVE_HOME（缺省 ~/.litigation-visualization-native）；不改全局 Python/pip，不联网。"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
HOST = Path(__file__).resolve().parent
SKILL = HOST.parent
PACKAGE = SKILL / "package"
RUNNER = PACKAGE / "tools" / "run_client_delivery.py"
LOCK = HOST / "DEPS-LOCK.macos-arm64.json"
PINS = HOST / "SOURCE-PINS.json"
VERSION = "1.0.0-rc.5"
EXEC = HOST / "execution" / "run_exec.py"
PLUGIN = "litigation-visualization-native"


def say(msg: str) -> None:
    print(msg, file=sys.stderr)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def home() -> Path:
    return Path(os.environ.get("LITVIZ_NATIVE_HOME") or (Path.home() / ".litigation-visualization-native")).expanduser()


def load_lock() -> dict:
    return json.loads(LOCK.read_text(encoding="utf-8"))


def env_dir() -> Path:
    return home() / "envs" / f"py312-{sha(LOCK)[:16]}"


def env_python() -> Path:
    return env_dir() / "bin" / "python"


def verify_surface() -> list[str]:
    """r3 精确生产面 24 文件逐字节核对（源引擎不改）。"""
    pins = json.loads(PINS.read_text(encoding="utf-8"))
    bad = []
    for rel, digest in pins["production_surface"].items():
        p = SKILL / rel
        if not p.is_file() or p.is_symlink() or sha(p) != digest:
            bad.append(rel)
    return bad


def wheel_source(path: Path) -> dict:
    if path.is_dir():
        found = {w.name: w for w in path.rglob("*.whl")}
        return {n: (lambda w=w: w.read_bytes()) for n, w in found.items()}
    if path.is_file() and zipfile.is_zipfile(path):
        z = zipfile.ZipFile(path)
        return {n.rsplit("/", 1)[-1]: (lambda n=n: z.read(n)) for n in z.namelist() if n.endswith(".whl")}
    return {}


def default_wheels() -> Path | None:
    for cand in (SKILL.parent / "litigation-visualization-native-deps", SKILL / "deps"):
        if cand.exists():
            return cand
    return None


def cmd_setup(args: list[str]) -> int:
    with_html = "--with-html" in args
    src = None
    if "--wheels" in args:
        i = args.index("--wheels")
        if i + 1 >= len(args):
            say("用法：setup [--wheels <依赖伴包目录或 ZIP>] [--with-html]"); return 2
        src = Path(args[i + 1]).expanduser()
    else:
        src = default_wheels()
    if sys.version_info[:2] != (3, 12):
        say(f"依赖问题：本插件锁定 CPython 3.12（cp312 wheel），当前 {sys.version.split()[0]}；请用 python3.12 运行本入口"); return 4
    if src is None or not src.exists():
        say("依赖问题：未找到离线依赖伴包；请用 --wheels 指向 litigation-visualization-native-deps-macos-arm64-<版本>.zip 或其解压目录"); return 4
    bad = verify_surface()
    if bad:
        say(f"插件完整性问题：源引擎文件与钉值不符：{bad[:5]}"); return 4
    lock = load_lock()
    groups = ["pptx"] + (["html"] if with_html else [])
    want = [w for g in groups for w in lock["groups"][g]]
    have = wheel_source(src)
    staged = []
    tmp = Path(tempfile.mkdtemp(prefix="litviz-wheels-"))
    try:
        for w in want:
            if w["filename"] not in have:
                say(f"依赖问题：伴包缺少锁定 wheel {w['filename']}"); return 4
            data = have[w["filename"]]()
            if hashlib.sha256(data).hexdigest() != w["sha256"]:
                say(f"依赖问题：{w['filename']} 的 sha256 与锁不符（拒绝安装）"); return 4
            (tmp / w["filename"]).write_bytes(data); staged.append(tmp / w["filename"])
        env = env_dir()
        if not env_python().is_file():
            env.parent.mkdir(parents=True, exist_ok=True)
            r = subprocess.run([sys.executable, "-I", "-m", "venv", str(env)], capture_output=True, text=True)
            if r.returncode != 0:
                say("依赖问题：建受控 venv 失败：" + (r.stderr or r.stdout)[-400:]); return 4
        pip = [str(env_python()), "-I", "-m", "pip", "install", "--isolated", "--no-index", "--no-deps", "--no-cache-dir",
               "--disable-pip-version-check", "--only-binary", ":all:", *map(str, staged)]
        r = subprocess.run(pip, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": str(home()), "LANG": "C.UTF-8"})
        if r.returncode != 0:
            say("依赖问题：离线安装失败：" + (r.stderr or r.stdout)[-600:]); return 4
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    groups = sorted(set(groups) | set(env_groups()), key=["pptx", "html"].index)   # 本人复核：已装 html 后再次 setup 不得把组记少
    rep = probe(groups)
    if rep["status"] != "pass":
        say("依赖问题：安装后导入或版本不符：" + json.dumps(rep["problems"], ensure_ascii=False)); return 4
    receipt = {"schema": "litviz.env-receipt/v1", "plugin": PLUGIN, "version": VERSION, "lock_sha256": sha(LOCK), "env": str(env_dir()),
               "groups": groups, "python": rep["python"], "imports": rep["imports"], "wheels_source": str(src)}
    (env_dir() / "LITVIZ-ENV-RECEIPT.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"status": "pass", "env": str(env_dir()), "groups": groups}, ensure_ascii=False))
    return 0


PROBE = r"""
import importlib, importlib.metadata as m, json, sys
want = json.loads(sys.argv[1]); out = {"python": sys.version.split()[0], "imports": {}, "problems": []}
mods = {"python-pptx": "pptx", "Pillow": "PIL", "lxml": "lxml.etree", "XlsxWriter": "xlsxwriter", "typing-extensions": "typing_extensions",
        "jsonschema": "jsonschema", "attrs": "attrs", "jsonschema-specifications": "jsonschema_specifications", "referencing": "referencing",
        "rpds-py": "rpds", "playwright": "playwright.sync_api", "pyee": "pyee", "greenlet": "greenlet"}
for name, ver in want:
    try:
        got = m.version(name)
        importlib.import_module(mods[name])
        out["imports"][name] = got
        if got != ver: out["problems"].append(f"{name} 版本 {got} != 锁 {ver}")
    except Exception as e:
        out["problems"].append(f"{name}: {type(e).__name__}: {e}")
print(json.dumps(out, ensure_ascii=False))
"""


def probe(groups: list[str]) -> dict:
    if not env_python().is_file():
        return {"status": "fail", "problems": ["受控环境未安装：请运行 setup"], "python": None, "imports": {}}
    lock = load_lock()
    want = [(w["name"], w["version"]) for g in groups for w in lock["groups"][g]]
    r = subprocess.run([str(env_python()), "-I", "-B", "-c", PROBE, json.dumps(want)], capture_output=True, text=True)
    try:
        rep = json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:
        return {"status": "fail", "problems": ["受控环境导入探测失败：" + (r.stderr or "")[-300:]], "python": None, "imports": {}}
    rep["status"] = "pass" if r.returncode == 0 and not rep["problems"] else "fail"
    return rep


def env_groups() -> list[str]:
    p = env_dir() / "LITVIZ-ENV-RECEIPT.json"
    if not p.is_file():
        return []
    try:
        return json.loads(p.read_text(encoding="utf-8")).get("groups", [])
    except Exception:
        return []


def cmd_doctor(args: list[str]) -> int:
    rep = {"plugin": PLUGIN, "version": VERSION, "entry_sha256": sha(Path(__file__)), "lock_sha256": sha(LOCK),
           "runner_sha256": sha(RUNNER) if RUNNER.is_file() else None, "surface_mismatch": verify_surface(), "home": str(home()), "env": str(env_dir())}
    groups = env_groups()
    rep["installed_groups"] = groups
    rep["pptx"] = probe(["pptx"]) if "pptx" in groups else {"status": "fail", "problems": ["受控环境未安装：请运行 setup"]}
    if rep["pptx"]["status"] == "pass":
        r = subprocess.run([str(env_python()), "-I", "-B", str(PACKAGE / "client_delivery" / "pptx_writer.py"), "--doctor"], capture_output=True, text=True,
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        rep["pptx"]["writer_doctor_exit"] = r.returncode
        if r.returncode != 0:
            rep["pptx"]["status"] = "fail"; rep["pptx"]["problems"].append((r.stderr or r.stdout)[-300:])
    rep["html"] = {"status": "not_installed", "note": "HTML 为显式请求的条件依赖；未装时只影响 --format html，PPTX 不受影响"}
    if "html" in groups:
        h = probe(["html"])
        r = subprocess.run([str(env_python()), "-I", "-B", str(PACKAGE / "client_delivery" / "html_qa.py"), "--doctor"], capture_output=True, text=True,
                           env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        h["html_qa_doctor_exit"] = r.returncode
        h["html_qa_doctor_tail"] = (r.stdout or r.stderr).strip().splitlines()[-1:] if (r.stdout or r.stderr) else []
        if r.returncode != 0:
            h["status"] = "fail"
        rep["html"] = h
    print(json.dumps(rep, ensure_ascii=False, indent=1))
    if rep["surface_mismatch"]:
        return 4
    return 0 if rep["pptx"]["status"] == "pass" else 4


def opt(args: list[str], name: str, default=None):
    if name in args:
        i = args.index(name)
        if i + 1 < len(args):
            return args[i + 1]
        raise SystemExit(2)
    return default


def cmd_vis_kit(args: list[str]) -> int:
    pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i - 1].startswith("--"))]
    if len(pos) != 3 or not opt(args, "--case-id"):
        say("用法：vis-kit <上游直租工作区> <上游出件目录> <新可视化工作区> --case-id <ID> [--client-label …] [--matter-label …] [--materials-as-of YYYY-MM-DD] [--data-class …]")
        return 2
    sys.path.insert(0, str(HOST))
    import vis_bridge  # noqa: E402
    py = env_python() if env_python().is_file() else None
    return vis_bridge.run(Path(pos[0]), Path(pos[1]), Path(pos[2]), case_id=opt(args, "--case-id"), client_label=opt(args, "--client-label"),
                          matter_label=opt(args, "--matter-label"), materials_as_of=opt(args, "--materials-as-of"),
                          data_class=opt(args, "--data-class", "identified"), env_python=py, package=PACKAGE, host=HOST)


def cmd_run(args: list[str]) -> int:
    pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i - 1].startswith("--"))]
    if len(pos) != 2:
        say("用法：run <可视化工作区> <新输出目录> [--format pptx|html …] [--run-id …] [--failure-receipt …]"); return 2
    bad = verify_surface()
    if bad:
        say(f"插件完整性问题：源引擎文件与钉值不符：{bad[:5]}"); return 4
    if not env_python().is_file():
        say("依赖问题：受控环境未安装：请先运行 setup"); return 4
    vis = Path(pos[0]).expanduser()
    kit_p = vis / "VIS-KIT.json"
    if not kit_p.is_file():
        say("HOLD：可视化工作区缺 VIS-KIT.json（请先运行 vis-kit）"); return 3
    kit = json.loads(kit_p.read_text(encoding="utf-8"))
    argv = [str(env_python()), "-I", "-B", str(RUNNER), "--enable-client-delivery", "--case-id", kit["case_id"],
            "--frozen07-dir", str(vis / "frozen-07"), "--text-pass-receipt", str(vis / "TEXT-PASS-RECEIPT.json"),
            "--delivery-profile", str(vis / "CLIENT-DELIVERY-PROFILE.json"), "--out", pos[1]]
    i, rest = 0, [a for a in args if a not in pos]
    while i < len(rest):
        if rest[i] in ("--format", "--run-id", "--failure-receipt") and i + 1 < len(rest):
            argv += [rest[i], rest[i + 1]]; i += 2
        else:
            # 本人复核：未知选项不得静默忽略（如 --formats html 误写会悄悄只出 PPTX）
            say(f"用法错误：run 不认识的参数 {rest[i]!r}（可用 --format pptx|html、--run-id、--failure-receipt）"); return 2
    r = subprocess.run(argv, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    return r.returncode


def cmd_vis_check(args: list[str]) -> int:
    pos = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or not args[i - 1].startswith("--"))]
    if len(pos) != 2 or not opt(args, "--receipt"):
        say("用法：vis-check <可视化工作区> <输出目录> --receipt <新JSON> [--compare <另一输出目录>]"); return 2
    sys.path.insert(0, str(HOST))
    import vis_check  # noqa: E402
    return vis_check.run(Path(pos[0]), Path(pos[1]), Path(opt(args, "--receipt")), compare=Path(opt(args, "--compare")) if opt(args, "--compare") else None)


def cmd_execution(args: list[str]) -> int:
    # 子命令和参数由 run_exec.py 逐项校验（未知子命令退 2 并打印用法），入口只管环境与完整性
    bad = verify_surface()
    if bad:
        say(f"插件完整性问题：源引擎文件与钉值不符：{len(bad)} 个"); return 4
    if not env_python().is_file() or "pptx" not in env_groups():
        say("依赖问题：execution 需要受控环境（默认 pptx 组，含 jsonschema）：请运行 setup --wheels <伴包>"); return 4
    if not EXEC.is_file() or EXEC.is_symlink():
        say("插件完整性问题：缺 host/execution/run_exec.py"); return 4
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "LV4_"))}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run([str(env_python()), "-I", "-B", str(EXEC), *args], env=env).returncode


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__); return 2
    cmd, rest = argv[0], argv[1:]
    table = {"setup": cmd_setup, "doctor": cmd_doctor, "vis-kit": cmd_vis_kit, "run": cmd_run, "vis-check": cmd_vis_check,
             "execution": cmd_execution}
    if cmd not in table:
        print(__doc__); return 2
    return table[cmd](rest)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
