# gongwen-runtime

「公文助手」的离线**运行时资产**：PDF 所需的字体与授权文本。PDF 由应用内嵌的 Typst
引擎进程内排版，TeX 发行版与 `tectonic/`、`texbundle/` 自 v0.8 起不再随包。

本仓库不提交二进制大文件；资产在本地准备好后打成平台中立的 `runtime.zip`，用
GitHub Release 分发。

## Release 契约

应用仓库（`billowsand/gongwen`）的发布流水线只按 tag 下载一个中立包：

```text
runtime.zip
runtime.zip.sha256
```

`runtime.zip` 解开后直接落在应用仓库的 `runtime/` 目录下：

```text
fonts/GWFangSong.ttf            # 公文仿宋（方正仿宋_GBK + 仿宋_GB2312 非汉字）
fonts/GWKai.ttf                 # 公文楷体（方正楷体_GBK + 楷体_GB2312 非汉字）
fonts/FZHei.ttf                 # 黑体
fonts/FZShuSong.ttf             # 书宋（兜底）
fonts/XiaoBiaoSong.ttf          # 小标宋（标题）
fonts/GWEnclosedFangSong.ttf     # 扩展圈号 11–99 / 括号数字 21–99 子集（仿宋，DOCX 嵌入）
fonts/GWEnclosedKai.ttf          # 同上（楷体）
fonts/GWEnclosedHei.ttf          # 同上（黑体）
fonts/GWEnclosedSong.ttf         # 同上（书宋）
fonts/GWEnclosedXiaoBiaoSong.ttf # 同上（小标宋）
fonts/GWSimSunLatin.ttf         # 宋体字面的拉丁子集（页码数字）
fonts/JetBrainsMono-Regular.ttf # 研究报告代码
fonts/texgyretermes-*.otf       # 研究报告的西文与数字（四支）
licenses/…                      # 字体与组件授权文本
SHA256SUMS.txt                  # 与压缩包内容逐行一致，打包脚本据此校验
```

- 应用侧的 `RUNTIME_RELEASE_TAG`（`.github/workflows/ci.yml` 与 `release.yml`）指向本仓库的 tag，
  **只在资产真的变了时**才改；它与应用版本号无关。
- v0.8.3 起，五支中文字体补齐圈号 11–99（方案 C）与单字符括号数字 21–99，并新增
  五支 `GWEnclosed*.ttf` 极小子集供应用导出 DOCX 时嵌入（扩展编号字形与预览/PDF 一致）。
- `SHA256SUMS.txt` 是唯一权威清单：只列在清单里的文件才会进包，忘了登记，装完就缺文件。
- 公文仿宋 / 公文楷体的合成依据见应用仓库 `scripts/rename-merged-fonts.py`：汉字取方正
  GBK 系列，非汉字取 GB2312 字库，名字表改成 `GW FangSong` / `GW Kai`，不与本机安装的
  方正原版撞名。换字体时必须先改名再入包，否则排版引擎会与原版字体混淆。
- 库里的 `SHA256SUMS.<suffix>.txt` 与 `scripts/build-runtime-release.ps1` 是 TeX 时代的
  按平台打包路径，已无流水线使用，保留备查。

## 构建发布资产

1. 在应用仓库 `runtime/` 里准备好完整资产（字体、授权、`SHA256SUMS.txt`）。
2. 打中立包：

   ```bash
   python scripts/build-runtime-zip.py --source ../gongwen/runtime --output dist
   ```

   脚本逐个核对清单摘要，不符即停；输出 `dist/runtime.zip` 与 `dist/runtime.zip.sha256`。

3. `gh release create vX.Y.Z dist/runtime.zip dist/runtime.zip.sha256 -F <说明文件>`
   （说明手写，列清字体 / 授权的变化）。
4. 把应用仓库 `release.yml` 的 `RUNTIME_RELEASE_TAG` 改成本次 tag，随后应用发布即拉新包。

## 资产来源

- 中文字体：方正 GBK 系列（仿宋、楷体、黑体、书宋、小标宋）；仿宋与楷体为与
  GB2312 非汉字合成的版本。
- `GWSimSunLatin.ttf`：由宋体裁出的拉丁子集，`挂` 在页码字体链首。
- 研究报告：JetBrains Mono 与 TeX Gyre Termes（OFL / GUST 授权）。
- 字体为部署资产；再分发前需确认授权，授权文本随包分发。
