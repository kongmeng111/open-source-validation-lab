# 十项开源贡献：验证和发布判断

核查日期：2026-12-08。下表的「本地」指云端 Linux，而非你的 Windows、树莓派或 ESP32-S3。未创建任何上游 PR，未发送 issue 评论。已存在的上游 PR 不当作本次交付。

| 项目 | 记录与合适的下一步 |
| --- | --- |
| [Transformers.js #1972](https://github.com/huggingface/transformers.js/issues/1972) | 上游已有新版关于 MaxPool 和诊断输出的反馈；原验证包含独立 Worker 探针；JS 做了语法检查，未跑浏览器推理。原生 CPU 加载确认 BiRefNet 模型要求固定 1024×1024 输入，完整推理未完成。该 issue 未标记 `contributions-welcome`，不投 PR。 |
| [PaddleOCR #18524](https://github.com/PaddlePaddle/PaddleOCR/issues/18524) | 同题已有 [PR #18525](https://github.com/PaddlePaddle/PaddleOCR/pull/18525)。用合成 DOCX 独立核对了该 PR：正文行内控件已恢复，页眉和页脚的同类文本仍缺失；这是非阻塞的范围说明。此前 GitHub 集成写入返回 403；这不影响正文与页眉页脚的测试结果。 |
| [ncnn](https://github.com/Tencent/ncnn/wiki/how-to-be-a-contributor.zh) | 本包跑通合成 ONNX → PNNX → ncnn Linux x86-64 CPU，三组最大绝对误差为 1.19×10⁻⁷，拆分了 I/O、预处理、推理和后处理。Windows 转换和树莓派 ARM 未实测，不能引用云端速度作为树莓派跑分。 |
| [faster-whisper #1396](https://github.com/SYSTRAN/faster-whisper/issues/1396) | 独立合成普通话样本在普通模式分 4 段，批量默认分 1 段；批量打开解码时间戳后恢复为与普通模式一致的 4 段。原验证包含代码与原始记录。上游已有人提到 `without_timestamps=False`；没有新证据就不重复回复。 |
| [Matplotlib #29173](https://github.com/matplotlib/matplotlib/issues/29173) | Linux 上 Matplotlib 3.10.8 比较了 PNG、SVG 和 PDF；中文纯文本正常，同一标题混排公式会触发缺字。用候选提交 `3c8747a4e` 构建后，同样样例的 4 个中文字符恢复，PNG 对应缺字提醒消失，SVG 和 PDF 检查也通过。上游有 [PR #31766](https://github.com/matplotlib/matplotlib/pull/31766)，[政策](https://matplotlib.org/devdocs/devel/contribute.html#use-of-generative-ai)不允许代理直接发表。 |
| [Playwright #44577](https://github.com/microsoft/playwright/issues/44577) | 已有上游定位与候选修复；[贡献流程](https://github.com/microsoft/playwright/blob/main/CONTRIBUTING.md)要求先获分派或批准再投 PR。独立 Linux 测试在 Firefox 159.0 的 one-shot 模式记录 3/65 次漏事件，另两种对照各 65/65 通过；Chromium 三种模式各 24/24 通过。 |
| [OpenCV #31386](https://github.com/opencv/opencv/issues/31386) | 5.1.0 Linux wheel 的 6 个对照通过，12 个边界分支用例都覆盖了掩码外的初始化像素；候选补丁应用试跑通过，未编译；[政策](https://github.com/opencv/opencv/blob/5.x/AI_POLICY.md)需要人审阅并按规定披露 AI 协助。 |
| [ROS 2 #7482](https://github.com/ros2/ros2_documentation/issues/7482) | 有文档 [PR #7505](https://github.com/ros2/ros2_documentation/pull/7505) 与示例源码 [PR #479](https://github.com/ros2/examples/pull/479)。对照了接口、依赖与链接，静态核查不能替代发行版上的 `colcon build` 和节点运行。 |
| [DOLFINx #4632](https://github.com/FEniCS/dolfinx/issues/4632) | DOLFINx 0.11.0 串行运行了双材料一侧面积分，左右热流为 −2、+2，净值约 0；云端 MPI 初始化受限，未验证 3 进程；维护者要求先讨论接口，[贡献规则](https://github.com/FEniCS/dolfinx/blob/main/CONTRIBUTING.md)要求人负责测试、复核与披露。 |
| [Arduino-ESP32 #13137](https://github.com/espressif/arduino-esp32/issues/13137) | 上游已有最小复现与 [PR #13138](https://github.com/espressif/arduino-esp32/pull/13138)。本包提供独立的初始化后健康对照和版本矩阵，没有板卡实测，不替候选修复背书。 |

本仓库独立发布验证记录和 ncnn 示例，不代表上游合并。涉及上游候选补丁及其产物的材料不在公开附件内。
