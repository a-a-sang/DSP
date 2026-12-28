# 数字信号处理 · 135 题开卷资料

**[下载教师打印包穿插版（305 页）](https://raw.githubusercontent.com/a-a-sang/DSP/main/teacher-print/DSP-teacher-interleaved.pdf)**　[79 页专题目录](teacher-print/TOPICS.md)　[穿插版题号索引](teacher-print/INDEX.md)　[新旧页码对照](teacher-print/page-map.csv)　原书末尾 79 页已分入各章及相关题目之间。下方原版仍保留原页序。

**[下载扩展本（305 页）](https://raw.githubusercontent.com/a-a-sang/DSP/main/study/DSP-print.pdf)**　[下载精讲本（226 页）](https://raw.githubusercontent.com/a-a-sang/DSP/main/DSP-openbook.pdf)　[按题号查页码](study/INDEX.md)

**[单独下载开篇《四种变换的性质与典型变换对》](study/DSP-transforms.pdf)**　目录后第 5–24 页，单独打印时从 1 开始编号。每页上方可切换变换类型。

| 合订本页码 | 内容 | 课件核对记录 |
|---|---|---|
| 5–9 | DTFT 正交展开、整周期积分、对称、窗谱、线谱 | [DTFT](transforms/dtft.md) |
| 10–14 | DFT 三种理解、变换对、奇偶频、折叠与循环卷积 | [DFT](transforms/dft.md) |
| 15–19 | Z 变换对、收敛域、逆变换、稳定性与全通分解 | [Z](transforms/z.md) |
| 20–24 | Hilbert 实虚互推、解析信号、移相器及 I/Q | [Hilbert](transforms/hilbert.md) |

扩展本前 226 页包含精讲本全部内容。第 227–265 页为[专项例题](study/methods.pdf)，第 266–271 页为[十二专题公式与技巧](study/DSP-summary.pdf)，第 272–305 页为[考场速查](study/DSP-exam.pdf)。另有[有限字长专册](study/DSP-fixed.pdf)和[多采样率专册](study/DSP-rates.pdf)。

浅蓝色只用于每题的提示。红色标出各解法的突破口和推导中的关键步骤，答案、变式和专题总结的正文均用黑色。解法标题独占一行。建议对读第 46、63 页的奇频逆变换，再看第 78、83 页两种分块卷积怎样处理块边界。第 188 页比较共用舍入误差和独立误差，第 215–216 页讨论截止频率的可选区间。

## 备考

| 想做什么 | 打开 |
|---|---|
| 先自己做题 | [90 页修订题本](archive/open-book-263/DSP_纯题目版_修订.pdf) |
| 查完整解法、图和变式 | [226 页正文](DSP-openbook.pdf) · [下载十二分册 ZIP](https://raw.githubusercontent.com/a-a-sang/DSP/main/DSP-chapters.zip) |
| 判断能否用快解 | [135 题索引及 135 条公式与提示](study/INDEX.md) · [题间关系与变式](RELATIONS.md) |
| 对照容易混淆的条件 | [十二章分析与改进清单](study/REVIEW.md) · [24 页复习与推导](DSP-review.pdf) |
| 核对出处和编写原则 | [课件核对记录](PPT-CHECK.md) · [项目记忆](MEMORY.md) |

| 速查内容 | 打印版页码 |
|---|---:|
| 题型总表、带通采样、数字频谱与复向量 | 227–230 |
| DTFT、缺谱与补根、交织、分块卷积 | 231–235 |
| 等幅、全通、IIR 映射与实现 | 236–239 |
| 线性相位 FIR、Kaiser 估阶与验收 | 240–242 |
| Hilbert 核、窗法与解析信号两路对齐 | 243–245 |
| 字长、噪声通路、节点缩放 | 246–249 |
| 抽取、插零、I/Q、多相与重构 | 250–253 |
| DIT 与 DIF、系统辨识、希尔伯特符号 | 254–256 |
| 全通定点噪声、串并联通路、位线连接 | 257–259 |
| [六页速查](study/guide.pdf)含滑窗、谱因子、四型 FIR 适用条件 | 260–265 |
| 十二专题公式与条件对照 | 266–271 |
| 51 条题干线索与对应原题 | 272–274 |
| 15 组相似题对照 | 275–277 |
| 反推、反例与 17 条核心推导 | 278–282 |
| 采样、整周期积分、反射、IIR 与谱因子 | 283–286 |
| DFT、FFT、卷积、频谱、滑窗更新 | 287–293 |
| 四型 FIR、补根、Kaiser 与 Hilbert | 294–297 |
| 定点通路、节点比较、接线与信噪比 | 298–301 |
| 中间频谱、物理时间与多相支路 | 302–305 |

## 修订依据与历史版本

本轮依据[逐题审阅](审阅/逐题审阅.md)和[修订要求](审阅/本轮修订要求.md)，用仓库现有 TeX 源稿重新排版。导入的 243 页与 316 页文件没有配套排版源码，保留原件，页码独立。详见[更新日志](CHANGELOG.md)。

[原精讲版](materials/01-原题精讲版.pdf) · [原扩展本](materials/02-含专题与索引的扩展本.pdf) · [原索引](materials/参考/INDEX.md) · [修订题本](materials/修订题本) · [课件](materials/姚铮课件) · [作业原件](materials/作业原件) · [364 页历史构建](https://github.com/a-a-sang/DSP/blob/9cd777b/study/DSP-print.pdf)

## 源码与版本

- [重建说明](OPENBOOK.md) · [逐题 TeX 与分章底稿](edition/) · [补充图稿](supplements/) · [各章笔记](notes/)
- [原始版本 14c0a71](https://github.com/a-a-sang/DSP/tree/14c0a716260f383a1a0302f295271f1057b2d158) · [原始 Git 备份](archive/DSP-openbook.bundle)
- [原版 243 页与配套 24 件](archive/open-book-243/) · [原版专题与清单 7 件](archive/topics-14c0a71/) · [旧版 237 页](DSP-135.pdf)

本版已核查题面裁切、目录及部分数值。尚未逐小问独立复算，详见[核验范围](study/REVIEW.md)。
