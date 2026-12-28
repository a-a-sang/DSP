# 数字信号处理 · 135 题开卷资料 · 本地源码备份

本分支保存了本地工作区中找到的相关源稿。由此重建的精讲本为 229 页，扩展本为 308 页。上传的教师打印包分别为 226 页和 305 页，详见[逐题比对记录](TEACHER-CHECK.md)。

[逐题源稿](edition/) · [排版脚本](layout.py) · [合订脚本](openbook.py) · [构建方法](OPENBOOK.md)

**[下载扩展本（308 页）](https://raw.githubusercontent.com/a-a-sang/DSP/teacher-source-local/study/DSP-print.pdf)**　[下载精讲本（229 页）](https://raw.githubusercontent.com/a-a-sang/DSP/teacher-source-local/DSP-openbook.pdf)　[按题号查页码](study/INDEX.md)

**[单独下载开篇《四种变换的性质与典型变换对》](study/DSP-transforms.pdf)**　目录后第 5–24 页，单独打印时从 1 开始编号。每页上方可切换变换类型。

| 合订本页码 | 内容 | 课件核对记录 |
|---|---|---|
| 5–9 | DTFT 正交展开、整周期积分、对称、窗谱、线谱 | [DTFT](transforms/dtft.md) |
| 10–14 | DFT 三种理解、变换对、奇偶频、折叠与循环卷积 | [DFT](transforms/dft.md) |
| 15–19 | Z 变换对、收敛域、逆变换、稳定性与全通分解 | [Z](transforms/z.md) |
| 20–24 | Hilbert 实虚互推、解析信号、移相器及 I/Q | [Hilbert](transforms/hilbert.md) |

扩展本前 229 页包含精讲本全部内容。第 230–268 页为[专项例题](study/methods.pdf)，第 269–274 页为[十二专题公式与技巧](study/DSP-summary.pdf)，第 275–308 页为[考场速查](study/DSP-exam.pdf)。另有[有限字长专册](study/DSP-fixed.pdf)和[多采样率专册](study/DSP-rates.pdf)。

浅蓝色只用于每题的提示。红色标出各解法的突破口和推导中的关键步骤，答案、变式和专题总结的正文均用黑色。解法标题独占一行。建议对读第 46、63 页的奇频逆变换，再看第 78、83 页两种分块卷积怎样处理块边界。第 188 页比较共用舍入误差和独立误差，第 218–219 页讨论截止频率的可选区间。

## 备考

| 想做什么 | 打开 |
|---|---|
| 先自己做题 | [90 页修订题本](archive/open-book-266/DSP_纯题目版_修订.pdf) |
| 查完整解法、图和变式 | [229 页正文](DSP-openbook.pdf) · [下载十二分册 ZIP](https://raw.githubusercontent.com/a-a-sang/DSP/teacher-source-local/DSP-chapters.zip) |
| 判断能否用快解 | [135 题索引及 135 条公式与提示](study/INDEX.md) · [题间关系与变式](RELATIONS.md) |
| 对照容易混淆的条件 | [十二章分析与改进清单](study/REVIEW.md) · [24 页复习与推导](DSP-review.pdf) |
| 核对出处和编写原则 | [课件核对记录](PPT-CHECK.md) · [项目记忆](MEMORY.md) |

| 速查内容 | 打印版页码 |
|---|---:|
| 题型总表、带通采样、数字频谱与复向量 | 230–233 |
| DTFT、缺谱与补根、交织、分块卷积 | 234–238 |
| 等幅、全通、IIR 映射与实现 | 239–242 |
| 线性相位 FIR、Kaiser 估阶与验收 | 243–245 |
| Hilbert 核、窗法与解析信号两路对齐 | 246–248 |
| 字长、噪声通路、节点缩放 | 249–252 |
| 抽取、插零、I/Q、多相与重构 | 253–256 |
| DIT 与 DIF、系统辨识、希尔伯特符号 | 257–259 |
| 全通定点噪声、串并联通路、位线连接 | 260–262 |
| [六页速查](study/guide.pdf)含滑窗、谱因子、四型 FIR 适用条件 | 263–268 |
| 十二专题公式与条件对照 | 269–274 |
| 51 条题干线索与对应原题 | 275–277 |
| 15 组相似题对照 | 278–280 |
| 反推、反例与 17 条核心推导 | 281–285 |
| 采样、整周期积分、反射、IIR 与谱因子 | 286–289 |
| DFT、FFT、卷积、频谱、滑窗更新 | 290–296 |
| 四型 FIR、补根、Kaiser 与 Hilbert | 297–300 |
| 定点通路、节点比较、接线与信噪比 | 301–304 |
| 中间频谱、物理时间与多相支路 | 305–308 |

## 修订依据与历史版本

本轮依据[逐题审阅](审阅/逐题审阅.md)和[修订要求](审阅/本轮修订要求.md)，用仓库现有 TeX 源稿重新排版。导入的 243 页与 316 页文件没有配套排版源码，保留原件，页码独立。详见[更新日志](CHANGELOG.md)。

[原精讲版](materials/01-原题精讲版.pdf) · [原扩展本](materials/02-含专题与索引的扩展本.pdf) · [原索引](materials/参考/INDEX.md) · [修订题本](materials/修订题本) · [课件](materials/姚铮课件) · [作业原件](materials/作业原件) · [364 页历史构建](https://github.com/a-a-sang/DSP/blob/9cd777b/study/DSP-print.pdf)

## 源码与版本

- [重建说明](OPENBOOK.md) · [逐题 TeX 与分章底稿](edition/) · [补充图稿](supplements/) · [各章笔记](notes/)
- [原始版本 14c0a71](https://github.com/a-a-sang/DSP/tree/14c0a716260f383a1a0302f295271f1057b2d158) · [原始 Git 备份](archive/DSP-openbook.bundle)
- [原版 243 页与配套 24 件](archive/open-book-243/) · [原版专题与清单 7 件](archive/topics-14c0a71/) · [旧版 237 页](DSP-135.pdf)

本版已核查题面裁切、目录及部分数值。尚未逐小问独立复算，详见[核验范围](study/REVIEW.md)。
