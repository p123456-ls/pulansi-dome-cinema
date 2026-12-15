# 文件清单与推送说明

## 一、文本文件（可直接推送到本仓库）

| 文件 | 说明 |
|---|---|
| `README.md` | 仓库首页与项目总览 |
| `01_项目分析与策划/十堰四四厢遇_项目资料分析与总结.md` | 十堰项目事实梳理与总结 |
| `01_项目分析与策划/十堰四四厢遇_项目宣传方向参考.html` | 自媒体宣传方向 |
| `01_项目分析与策划/普莲斯_优势总结与推广计划.html` | 公司优势与推广计划 |
| `03_宣传视频脚本/动感影院宣传视频脚本_V1.md` ~ `_V4_能力外延版.md` | 宣传片脚本四个版本 |
| `04_Seedance分镜_V3/*` | V3 分镜 spec、分镜表、纯中文提示词、试镜包、配音稿、连续性、预算等 |
| `08_制作脚本/build_promo_v3.py` | 成片合成源码 |

## 二、二进制文件（本仓库不含，保留在本地归档目录）

由于 GitHub 连接器仅支持文本推送，以下二进制成果未能上传，均完整保存在本地：

**本地归档路径**：`G:\workbuddy\output\GitHub归档_pulansi-dome-cinema\`

| 文件 | 大小 | 本地原始位置 |
|---|---|---|
| `02_PPT演示/十堰四四厢遇项目介绍.pptx` | 2.69 MB | `output\十堰四四厢遇项目介绍\` |
| `02_PPT演示/12米球幕动感影院产品介绍.pptx` | 2.68 MB | `output\12米球幕动感影院产品介绍\` |
| `05_宣传片成片/动感影院宣传片_V3_应用场景版_第一版.mp4` | 28.27 MB | `output\动感影院宣传视频\成片\` |
| `06_案例图片册/内球显示案例_行业应用与图片.docx` | 33.44 MB | `output\球形屏内球显示案例图片册\` |
| `06_案例图片册/内球显示_10个尺寸梯度精选案例.docx` | 2.52 MB | `output\内球显示精选案例_10例\` |
| `06_案例图片册/内球观影场景_10个优质项目精选.docx` | 3.87 MB | `output\内球观影场景_精选10项目\` |
| `07_CAVE安装示意视频/安装生长_稳定屏体_无吊机（确认版）.mp4` | 12.11 MB | `output\CAVE安装生长视频\` |
| `07_CAVE安装示意视频/安装生长_推近聚焦_拉远变宽.mp4` | 12.54 MB | `output\CAVE安装生长视频\` |
| `07_CAVE安装示意视频/安装生长过程_网孔透视对照帧.jpg` | 0.42 MB | `output\CAVE安装生长视频\` |

## 三、如需把二进制文件也入库

在你本机（能直连 GitHub 的环境）执行：

```bash
cd "G:/workbuddy/output/GitHub归档_pulansi-dome-cinema"
git init
git remote add origin https://github.com/p123456-ls/pulansi-dome-cinema.git
git add .
git commit -m "archive full deliverables incl. binaries"
git branch -M main
git push -u origin main
```

> 注意：单个 GitHub 仓库文件上限 100MB，本归档最大单文件 33.44MB，符合限制。
