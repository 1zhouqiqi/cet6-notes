# 六级翻译笔记

一个自用的六级翻译备考页：词组库 + 句子笔记 + 勾选收录。

## 两种运行方式

同一套代码，自动识别环境，不用改任何东西。

### ① 本地服务模式（默认）

需要 Python，笔记会**实时写入 `六级翻译笔记.md`**。

```bash
python app.py
# 打开 http://127.0.0.1:8765
```

Windows 下双击 `start.bat` 也可以。

### ② 静态模式（部署到 GitHub Pages / Cloudflare Pages / Vercel）

没有 Python 时自动切到这个模式：

- 词条、句子直接读 `data.json` / `sentences.json`
- 勾选状态存在浏览器 localStorage
- 笔记用「导出 Markdown」「导出备份」保存到本地，换设备时「导入备份」恢复

## 文件说明

| 文件 | 作用 |
|---|---|
| `index.html` | 整个界面（HTML + CSS + JS 单文件） |
| `app.py` | 本地服务，提供页面与读写接口 |
| `data.json` | 词条库（按分类组织） |
| `sentences.json` | 句子笔记（每条三个翻译版本 + 解析） |
| `六级翻译笔记.md` | 勾选收录后自动生成的笔记 |
| `start.bat` | Windows 一键启动 |

## 数据结构

### data.json

```json
[
  {
    "key": "29",
    "title": "引人注目",
    "items": [
      {
        "id": "AD1",
        "en": "eye-catching",
        "zh": "引人注目的",
        "pos": "adj.",
        "tag": "亮点",
        "brief": "带连字符的形容词，字面“抓眼球”，生动",
        "obj": "eye-catching development 引人注目的发展 / ...",
        "egs": ["例句1", "例句2", "例句3"],
        "detail": "详解……"
      }
    ]
  }
]
```

`tag` 取值：`稳` / `加分` / `亮点` / `慎用`

### sentences.json

```json
[
  {
    "id": "01",
    "zh": "中文原句",
    "versions": [
      {
        "label": "结构分最高",
        "tag": "struct",
        "en": "英文译文",
        "analysis": ["结构点1", "结构点2"]
      }
    ]
  }
]
```

`tag` 取值：`struct`（结构）/ `lexis`（词汇）/ `balanced`（均衡）

## 部署到静态托管

1. 把本目录推到 GitHub 仓库
2. 仓库 Settings → Pages → Source 选 `main` 分支 / root
3. 等 1–2 分钟，访问 `https://<用户名>.github.io/<仓库名>/`

Cloudflare Pages / Vercel 同理：连仓库、构建命令留空、输出目录填 `/`。

**注意**：静态模式必须通过 HTTP(S) 访问，直接双击 `index.html`（`file://`）会因为浏览器安全策略读不到 JSON。

## 加内容

直接改 `data.json` 或 `sentences.json`，格式照上面的结构。

- 本地模式：改完刷新页面即可
- 静态模式：commit + push，平台自动重新部署

## 快捷键

| 位置 | 操作 |
|---|---|
| 分类标题 | 点击折叠 / 展开 |
| 顶部 ◍ | 主题色 + 背景（纯色 / 色轮 / 照片） |
| 顶部 ◐ | 深浅色切换 |
| 条目 | 点击展开详解 |
| 我的笔记 → 导出 | 下载 .md 或 .json 备份 |
