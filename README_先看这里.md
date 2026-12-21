# MenuMate 小组项目使用说明

## 当前状态

这是可运行的课程原型和配套材料初稿，不是已经做完真实用户研究的最终成果。
成员姓名和学号已填写；组号为第 11 组。分工是计划，须由成员按实际完成情况核对。
没有代填分工、签名、访谈、餐厅授权或模型准确率。

已完成：网页原型、示例菜单流程、预算计算、命名食材筛查、粤语点单卡、
21 项单元测试、真实浏览器功能检查、报告、A0 海报、12 页 PPT、三分钟视频。

未完成：接入本人 API 后的真实菜单图片识别测试、真实用户测试、实际贡献确认。
所有材料明确披露这些限制。文件名 DRAFT 表示仍需小组补充和审核。

## 打开应用

先解压整个项目包，不要直接在 ZIP 里运行。
Windows 双击 Start_MenuMate.cmd。需要 Python 3.10 以上。
程序会打开 http://127.0.0.1:8765 。关闭窗口或按 Ctrl+C 停止。
也可在项目目录执行 `python run.py`。程序不需要安装第三方 Python 包。
若端口被占用，先停止之前的程序；原型不应直接暴露到公网。

点击 Try sample menu，检查菜单，勾选确认，保留 HK$60 和不吃牛肉，
点击 Find meal options。第一份应为 HK$42 番茄炒蛋饭和 HK$18 热咖啡。
勾选 Peanut 后会出现给店员的花生问题。预算改为 1 会显示无可选餐饮。
示例菜单是明确标注的人工编写数据，不是真实菜单或 AI 识别结果。

## 可选的真实图片识别

由你们在本机设置 OPENAI_API_KEY 环境变量后启动程序，不要将密钥发到聊天、
写进源码、截图或交给 Moodle。默认模型名 MENUMATE_MODEL 为 gpt-4.1-mini，
可用你们账号支持的图像模型替换。API 调用会产生提供商费用。
原型没有自动读取 .env 文件，也没有内置 API 密钥。

图片限 JPG/PNG/WebP、5MB。上传菜单前去除人脸和个人资料，勾选发送授权。
识别会把图片发送到 OpenAI API。之后必须核对菜名、价格和套餐条件。
本版本接口已实现，但没有实际使用外部凭据测试，不保证模型可用性或效果。
没有密钥时，示例流程和粘贴菜单 JSON 流程仍可完整演示。

## 需要补完的研究

evaluation/Evaluation_Protocol.md 给出完整步骤。
真实菜单表和用户反馈表都只有表头，等待实际填写，不是假数据。
收集 10-15 张获得许可的菜单，两人核对标准答案。记录模型实际输出。
邀请 5-8 位同意参与的非粤语用户，匿名记录完成情况、用时与反馈。
用实际观察更新报告、海报和 PPT 的 pending 部分。
这两个样本量是建议方案，不是老师硬性规定或已经完成的人数。

## 提交到哪里

根据 Lecture 08，全部交 Moodle，每组每项提交一份，不交 Kaggle。
11 月 21 日 23:59 前：A0 海报 PDF、3 分钟视频、PPT。
12 月 1 日 23:59 前：最终报告，正文最多 8 页，封面/参考文献/附录不计。
汇报为 12 分钟和 3 分钟问答。详细要求如有更新，以老师新通知为准。
deliverables/ 内是材料，不要把 work/ 构建目录或 API 密钥交上去。
完整项目 ZIP 是便于你们保存和分工的包，不代表老师要求将所有文件合为一个 ZIP。
如 Moodle 分别设置上传位置，应分别上传对应文件。

## 文件

- deliverables/MenuMate_Project_Report_DRAFT.pdf：英文报告，6 页含封面。
- deliverables/MenuMate_A0_Poster_DRAFT.pdf：A0 竖版单页海报。
- deliverables/MenuMate_Presentation_Group11_DRAFT.pptx：可编辑 12 页 PPT，含讲者备注。
- deliverables/MenuMate_3min_Group11_DRAFT.mp4：180 秒页面导览及合成英文旁白。
- deliverables/MenuMate_Demo_Subtitles.srt：英文字幕。
- deliverables/Presentation_Guide.md：汇报时间、英文讲稿和问答准备。
- app/：原型完整源代码，包含真实图片识别接口和示例菜单。
- tests/：可运行的核心测试。
- evaluation/：测试证据及真实菜单/用户评估模板。

## 复现测试

在根目录执行 `python -m unittest discover -s tests -v`。
evaluation/automated_test_log.txt 是实际执行日志。
21 个测试方法中的一个包含 100 个预算随机样例，不能写成 121 次独立研究。
浏览器检查使用本机的无头 Edge，不能代替真实用户研究。

## 分工建议

分工只作为待分配计划：需求和菜单来源、界面体验、模型与提示词、预算与校验、
测试与分析、汇报材料。5 人时可以合并两项。由成员本人确认实际承担的工作后
填写贡献记录，不能直接声称这些贡献已经发生。

测试执行表见 evaluation/Team11_Test_Run_Checklist.md。
