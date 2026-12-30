# MIDAS 桥梁工程软件应用 · Codex Skill

把任务书、学号和姓名交给 Codex，在本机完成桥梁课程设计。技能提供 **45 m 装配式预应力混凝土简支 T 梁** 的可运行示例，以及其他桥型的建模、验算与交付步骤。

[安装](#安装) · [使用](#使用) · [建模与验算](solve.md) · [参数和成册](job.md) · [MIT 许可证](LICENSE)

## 怎么工作

| 阶段 | 技能与脚本负责什么 | 还需要什么 |
| --- | --- | --- |
| 读取任务书 | 建立独立工单，提取 PDF、DOCX 正文，保留指定任务页 | 助手核对扫描件、公式、表格和学号分组 |
| 准备模型 | 匹配 T45 时生成带署名的 GBK 格式 MCT，同步更新两侧人群荷载及节点力矩 | 条件不匹配时按新任务重新设计 |
| Civil NX | 指导导入、回读、计算、排错和归档，提供 T45 回读比对工具 | 实际运行 Civil NX，保存本轮 MCB 和分析结果 |
| Civil Designer | 辅助补充三类挠度组合，检查原始报告、挠度表和打印版 | 在 CDN 确认分类、运行设计、调整未通过项并导出整体计算书 |
| 排版与交付 | 生成通用封面，匹配示例时绘制四页构造与配筋简介，核对后合并 PDF 和 ZIP | 逐项复核工程结果、报告覆盖范围和最终版面 |

**完整流程需要可用的 MIDAS 软件和助手操作权限。** Python 脚本可以单独离线运行。执行测试不会启动求解器，也不会生成虚构的通过结果。项目不提供 MIDAS 软件、授权或账号。

## 安装

按 Windows、Python 3.12 和 Git 编写。示例面向中文 Civil NX 与 Civil Designer 2026 v1.1。以下 PowerShell 命令安装到当前用户的默认 Codex 技能目录。已有同名技能时，先备份或换目录检查差异。

```powershell
$dest = Join-Path $HOME ".codex\skills\midas-cdn-coursework"
if (Test-Path $dest) { throw "已存在同名目录，请先核对" }
git clone https://github.com/audec973-cpu/midas-cdn-coursework.git $dest
Set-Location $dest
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe -m unittest -v test_course
```

若配置了自定义 CODEX_HOME，改用其下的 skills 目录。也可[下载源码 ZIP](https://github.com/audec973-cpu/midas-cdn-coursework/archive/refs/heads/main.zip)，解压后将包含 SKILL.md 的目录命名为 midas-cdn-coursework，再在该目录中执行上面最后三条命令。

生成图文简介需要 Windows 中文字体。Word 文件可由 Word 打印。使用 LibreOffice 快速打印时，按 [成册说明](job.md) 配置 LO_PROGRAM，指向带 Python UNO 和 soffice.com 的程序目录。MCP 和 Civil NX API 可选，缺少接口时完整操作需要可用的桌面控制能力。

## 使用

在 Codex 中开启新对话，附上自己的任务书。例如以下输入使用虚构信息。

```text
$midas-cdn-coursework
学号 000000025，姓名 示例。
按附件任务书完成 Civil NX 建模、CDN 验算、导出原始计算书和排版打包。
请记录设计假定，遇到未通过项先调整设计并重算。
```

也可只做一部分，例如“先核对任务书并准备模型输入，暂不运行软件”。续做时附上工单目录，助手可读取进度及文件摘要，避免重新载入整份计算书。

### 示例的适用范围

[T45 参数](T45.json) 包含 45 m 标准跨径、44 m 计算跨径、11 m 桥宽、5 片主梁和 2.8 m 梁高。仅当任务书明确使用基数加学号末两位除以 100 时，尾号 25 与基数 2.50 得出 2.75 kN/m²。单侧人行道宽 1.50 m 时，对应线荷载大小为 4.125 kN/m。另有规定时填写定值或按新公式计算。

[T45.mct.in](T45.mct.in) 是 UTF-8 文本模板，包含占位符。导入 NX 时使用工单中生成的待导入.mct。跨径、桥宽、材料、钢束、施工阶段或组合条件变化时，选择新建路线。当前没有通用的任意桥型一键建模器。三类组合辅助工具和七表打印模板都有格式限制。

### 输出

默认按学号和姓名命名。PDF 依次为封面、指定任务页、设计简介、CDN 计算书，并附上原始 DOCX。ZIP 根目录只有 PDF 与 MCB。工作副本、复核证据及 CDN 工程留在本机。

使用前请核实课程要求、规范版本和工程假定。脚本初筛无法替代专业复核。示例仅供教学和流程研究。切勿将学生身份、原始任务书、真实工程、未脱敏截图、软件授权或 API 密钥提交到公开仓库。推荐始终把工单保存在仓库以外。

## 维护与许可

入口为 [SKILL.md](SKILL.md)。修改模板后须重新核查模型、适用条件与模板摘要，再运行离线测试。欢迎提交可复现的匿名样例和修正。

本项目独立开发，与 MIDAS 厂商无隶属关系。本仓库原创代码和示例采用 [MIT 许可证](LICENSE)。第三方软件、字体和依赖遵循各自的许可证。
