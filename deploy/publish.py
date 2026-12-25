"""Flex 静态站发布入口。SSH 只能触发 publish，回退由服务器本地执行。"""
import fcntl
import hashlib
import io
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

SITE = Path("/www/wwwroot/todo-flex")
HOST = "flex.huberyyang.site"
ASSET = re.compile(r"assets/[\w.-]+-[\w-]{8,}\.(js|css|svg|png|json)", re.ASCII)


def receive(stream, stage):
    header = re.fullmatch(rb"([a-f0-9]{40}) ([a-f0-9]{64})\n", stream.readline(107))
    data = stream.read(8 * 1024**2 + 1)
    if not header or len(data) > 8 * 1024**2 or hashlib.sha256(data).hexdigest() != header[2].decode():
        raise ValueError("发布包格式或摘要错误")
    (stage / "assets").mkdir()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        if len(entries) > 512 or sum(item.file_size for item in entries) > 32 * 1024**2:
            raise ValueError("解压超限")
        for item in entries:
            name = item.filename
            if name == "assets/" and item.is_dir():
                continue
            if name != "index.html" and not ASSET.fullmatch(name):
                raise ValueError("只接受首页和指纹资源")
            if not item.file_size or (stage / name).exists():
                raise ValueError("文件为空或重名")
            (stage / name).write_bytes(archive.read(item))
    html = (stage / "index.html").read_text()
    refs = re.findall(r'(?:src|href)="(/[^"]+)"', html)
    if not any(ref.endswith(".js") for ref in refs) or any(
        not ASSET.fullmatch(ref[1:]) or not (stage / ref[1:]).is_file() for ref in refs
    ):
        raise ValueError("首页引用不完整")
    return header[1].decode()


def health(path):
    for file in [path / "index.html", *(path / "assets").iterdir()]:
        uri = "" if file.name == "index.html" else file.relative_to(path)
        data = subprocess.check_output([
            "curl", "-q", "-fsS", "--max-time", "5", "--noproxy", "*",
            "--resolve", f"{HOST}:443:127.0.0.1", f"https://{HOST}/{uri}",
        ])
        if data != file.read_bytes():
            raise RuntimeError("线上资源与发布包不一致")


def pointer(link, releases):
    if not os.path.lexists(link):
        return None
    if not link.is_symlink() or not re.fullmatch("[0-9a-f]{40}", link.resolve().name):
        raise ValueError("版本指针异常")
    target = link.resolve(strict=True)
    if target.parent != releases or not target.is_dir():
        raise ValueError("非本站版本")
    return target


def deploy(site, stream, rollback=None, check=health):
    site = site.resolve(strict=True)
    releases, live = site / "releases", site / "current"
    releases.mkdir(exist_ok=True)
    if releases.is_symlink():
        raise ValueError("版本根目录异常")
    with (site / ".lock").open("a") as lock, tempfile.TemporaryDirectory(dir=site) as temp:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        current = pointer(live, releases)
        old = pointer(current / "previous", releases) if current else None
        stage = Path(temp) / "dist"
        if rollback:
            if not old or current.name != rollback:
                raise ValueError("无上一版本或版本已变更")
            target = old
        else:
            stage.mkdir()
            target = releases / receive(stream, stage)
            if target == current:
                check(current)
                return
            if os.path.lexists(target):
                raise ValueError("版本已存在，请检查发布状态")
            stage.rename(target)

        # 先准备上一版资源回查，再一次性切换。健康检查失败则恢复原指针。
        swap = Path(temp) / "swap"
        try:
            if current:
                (target / "previous").symlink_to(current)
            swap.symlink_to(target)
            swap.replace(live)
            check(target)
        except BaseException:
            if live.is_symlink() and live.resolve() == target:
                if current:
                    swap.symlink_to(current)
                    swap.replace(live)
                else:
                    live.unlink()
            (target / "previous").unlink(missing_ok=True)
            if not rollback:
                shutil.rmtree(target)
            raise
        if current:
            (current / "previous").unlink(missing_ok=True)
        if old and old != target:
            shutil.rmtree(old)


def handle_interrupts():
    # SSH 中断也必须经过回退流程，恢复期间不再接受重复中断。
    signals = (signal.SIGHUP, signal.SIGTERM, signal.SIGINT)

    def interrupt(number, frame):
        for sig in signals:
            signal.signal(sig, signal.SIG_IGN)
        raise InterruptedError("发布中断")

    for sig in signals:
        signal.signal(sig, interrupt)


if __name__ == "__main__":
    handle_interrupts()
    os.umask(0o022)
    if sys.argv[1:] == ["publish"] and os.getenv("SSH_ORIGINAL_COMMAND") == "publish":
        deploy(SITE, sys.stdin.buffer)
    elif len(sys.argv) == 3 and sys.argv[1] == "rollback":
        deploy(SITE, None, sys.argv[2])
    else:
        sys.exit("仅接受 publish 或本机 rollback <当前完整提交号>")
    print("Flex 演示现役版本", (SITE / "current").resolve().name)
