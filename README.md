# 数字信号处理 · 135 题开卷资料

**[下载打印版 · 300 页](https://raw.githubusercontent.com/a-a-sang/DSP/main/study/DSP-print.pdf)**　[单独下载 39 页专题](https://raw.githubusercontent.com/a-a-sang/DSP/main/study/methods.pdf)　[按题号查方法和页码](study/INDEX.md)

正文含封面与目录，共 227 页。第 228–266 页是专项例题，第 267–300 页是考场索引与对照推导。第 2–4 页可点击题号查原题、点击“从题干找方法”进入反向索引。原题后的“知识总结”可跳到对应专题。

**[34 页考场速查册](https://raw.githubusercontent.com/a-a-sang/DSP/main/study/DSP-exam.pdf)**　独立打印时，前三页括号中的页码对应 300 页打印本。共 51 条题干线索、15 组对比、10 个反例、17 条核心推导和分章图解。

**[45 页有限字长专册](https://raw.githubusercontent.com/a-a-sang/DSP/main/study/DSP-fixed.pdf)**　13 题及通路分析、缩放和接线。

**[43 页多采样率专册](https://raw.githubusercontent.com/a-a-sang/DSP/main/study/DSP-rates.pdf)**　17 题及逐级频谱、时钟与多相实现。

## 备考

| 想做什么 | 打开 |
|---|---|
| 先自己做题 | [90 页修订题本](archive/open-book-243/DSP_纯题目版_修订.pdf) |
| 查完整解法、图和变式 | [227 页正文](DSP-openbook.pdf) · [下载十二分册 ZIP](https://raw.githubusercontent.com/a-a-sang/DSP/main/DSP-chapters.zip) |
| 判断能否用快解 | [135 题索引及 135 条公式与提示](study/INDEX.md) · [题间关系与变式](RELATIONS.md) |
| 对照容易混淆的条件 | [十二章分析与改进清单](study/REVIEW.md) · [24 页复习与推导](DSP-review.pdf) |
| 核对出处和编写原则 | [课件核对记录](PPT-CHECK.md) · [项目记忆](MEMORY.md) |

单解题直接标“解”。有多种思路时，“法一：快解”先指出能简化计算的条件，再写出推导。其后列出法二、法三。每题保留原题和各小问，原有讨论之后再改变一个条件，给出相应推演。可先遮住变式答案，判断原解中哪一步先失效。

| 速查内容 | 打印版页码 |
|---|---:|
| 题型总表、带通采样、数字频谱与复向量 | 228–231 |
| DTFT、缺谱与补根、交织、分块卷积 | 232–236 |
| 等幅、全通、IIR 映射与实现 | 237–240 |
| 线性相位 FIR、Kaiser 估阶与验收 | 241–243 |
| Hilbert 核、窗法与解析信号两路对齐 | 244–246 |
| 字长、噪声通路、节点缩放 | 247–250 |
| 抽取、插零、I/Q、多相与重构 | 251–254 |
| DIT 与 DIF、系统辨识、希尔伯特符号 | 255–257 |
| 全通定点噪声、串并联通路、位线连接 | 258–260 |
| [六页速查](study/guide.pdf)含滑窗、谱因子、四型 FIR 适用条件 | 261–266 |
| 51 条题干线索与对应原题 | 267–269 |
| 15 组相似题对照 | 270–272 |
| 反推、反例与 17 条核心推导 | 273–277 |
| 采样、整周期积分、反射、IIR 与谱因子 | 278–281 |
| DFT、FFT、卷积、频谱、滑窗更新 | 282–288 |
| 四型 FIR、补根、Kaiser 与 Hilbert | 289–292 |
| 定点通路、节点比较、接线与信噪比 | 293–296 |
| 中间频谱、物理时间与多相支路 | 297–300 |

## 源码与版本

- [重建说明](OPENBOOK.md) · [逐题 TeX 与分章底稿](edition/) · [补充图稿](supplements/) · [各章笔记](notes/)
- [原始版本 14c0a71](https://github.com/a-a-sang/DSP/tree/14c0a716260f383a1a0302f295271f1057b2d158) · [原始 Git 备份](archive/DSP-openbook.bundle)
- [原版 243 页与配套 24 件](archive/open-book-243/) · [原版专题与清单 7 件](archive/topics-14c0a71/) · [旧版 237 页](DSP-135.pdf)

本版已核查题面裁切、目录及部分数值。尚未逐小问独立复算，详见[核验范围](study/REVIEW.md)。
