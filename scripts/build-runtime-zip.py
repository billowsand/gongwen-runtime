#!/usr/bin/env python3
"""把一份准备好的 runtime 目录打成平台中立的 `runtime.zip`。

应用仓库（`billowsand/gongwen`）的发布流水线只下载这一个包：Windows 安装包、
Linux deb 与 Arch 包都从它取字体与授权文本。压缩包里的内容与
`SHA256SUMS.txt` 逐行一致，清单本身也进包（放在根目录），应用打包脚本据此校验。

用法：

    python scripts/build-runtime-zip.py --source ../gongwen/runtime --output dist

步骤：

1. 读 `--source/SHA256SUMS.txt`（`<大写 SHA-256>  <相对路径>`，`#` 开头为注释）；
2. 逐个文件核对摘要，不符就中止——清单与文件对不上时不做包；
3. 按清单顺序写入 `runtime.zip`（路径一律正斜杠），最后附上清单；
4. 写 `runtime.zip.sha256`（`<小写摘要>  runtime.zip`）。

库里另有 `build-runtime-release.ps1`（按平台清单打 `runtime-<suffix>.zip`），是
TeX 时代的遗留路径；v0.8 起发布只用本脚本的中立包。
"""

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path


def read_manifest(path: Path) -> list[tuple[str, Path]]:
    entries: list[tuple[str, Path]] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            sys.exit(f"清单行无法解析：{raw!r}")
        digest, relative = parts[0].upper(), parts[1].strip()
        asset = path.parent / relative
        if not asset.is_file():
            sys.exit(f"清单里的文件不存在：{asset}")
        actual = hashlib.sha256(asset.read_bytes()).hexdigest().upper()
        if actual != digest:
            sys.exit(f"SHA-256 不符：{relative}\n清单 {digest}\n实际 {actual}")
        entries.append((relative, asset))
    if not entries:
        sys.exit("清单是空的")
    return entries


def main() -> None:
    parser = argparse.ArgumentParser(description="打平台中立的 runtime.zip")
    parser.add_argument("--source", required=True, help="准备好的 runtime 目录（含 SHA256SUMS.txt）")
    parser.add_argument("--output", default="dist", help="输出目录，默认 dist")
    args = parser.parse_args()

    source = Path(args.source).resolve()
    manifest = source / "SHA256SUMS.txt"
    if not manifest.is_file():
        sys.exit(f"缺少校验清单：{manifest}")
    entries = read_manifest(manifest)

    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    archive = output / "runtime.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
        for relative, asset in entries:
            bundle.write(asset, relative.replace("\\", "/"))
        bundle.write(manifest, "SHA256SUMS.txt")

    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    # 显式 LF：Windows 上文本模式会把 \n 写成 \r\n，Linux 侧 sha256sum -c 会读不到文件。
    (output / "runtime.zip.sha256").write_text(
        f"{digest}  runtime.zip\n", encoding="utf-8", newline="\n"
    )
    print(f"{archive}  {archive.stat().st_size} bytes  {digest}")


if __name__ == "__main__":
    main()
