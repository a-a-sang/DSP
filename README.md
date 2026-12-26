# DSP 数字信号处理 · 135 题
[彩印开卷答案册 · 252 页](DSP-openbook.pdf)　[查阅与重建说明](OPENBOOK.md)

[开卷资料全套（24 个文件）](archive/open-book-252/) · [答案册（252 页）](archive/open-book-252/DSP-开卷答案册-252页.pdf) · [纯题版（90 页）](archive/open-book-252/DSP_纯题目版_修订.pdf)

[十二章复习与推导 · 24 页彩印审阅稿](DSP-review.pdf)　·　第 3–6 页 DFT 三种视角与蝶形，第 7–12 页卷积与分块，第 13–15 页频谱与变式，第 22–23 页舍入误差。

[题间关系与变式设计](RELATIONS.md) · 新版各题独立完整作答，以下原合订本的分类只供选题。

[新版十二部分 PDF 与逐章进度](PROGRESS.md)　·　[分章源稿](edition/)

新版分章编写采用 [最新要求与样稿经验](MEMORY.md)。可先查看 [第一批样稿](DSP-12-examples.pdf) 和 [第二批样稿](DSP-examples-02.pdf)。以下为原合订本。

按合订本原顺序整理，共 12 部分，246 页。

- [阅读逐题详解](DSP-135.pdf)　从第 2 页按章节进入，或在第 3 至 8 页直接点题号。PDF 书签和页脚也可用于跳转。
- [查母题和变式](DISCUSSION.md)　每题包含作答起点、关键式、需要改变的步骤和关联题。
- [核对课件](PPT-CHECK.md)　按题号查课件出处、数值核验和适用条件。8-6 的附加前提单独列出。
- [项目记忆](MEMORY.md)　记录以后增补题目沿用的解法约定与易错点。

|分类|数量|复习时怎样使用|
|---|---:|---|
|A 完整母题|76|独立写完从课件定义到结果的过程|
|B 局部展开|30|指出与关联题共用的部分，完整计算变化之处|
|C 简略变式|20|直接代入新条件并检查结论|
|D 独立简答|9|说清条件、依据和结论|

例如 4-12 和 4-13 都用重叠相加，改短序列长度即可重算分组数。到 4-17 改用重叠保留，必须重新确定有效区间，还要为完整卷积补算最后一块。

## 复现

直接阅读上述文件无需安装依赖。重新排版时，使用 Python 3.11 或更高版本、XeLaTeX 及 Noto Sans CJK SC、Noto Serif CJK SC 字体。排版脚本按 Linux 的 Noto CJK 字体目录配置。把合订本、课件和补充资料放入同一输入目录或其子目录，保留原始文件名。仓库中未重复打包原始 PDF。

```bash
python -m pip install -r requirements.txt
export DSP_INPUT=/path/to/inputs
export DSP_OUT=./export
python extract.py "$DSP_INPUT/DSP_135题_逐题复习与详解(1).pdf"
python mathpages.py
python build.py
python publish.py
python verify.py
```

- `notes/` 和 `extra.txt` 存放每道题的讨论、关键公式和补充演算。`source.py` 合并题面信息及课件定位。
- `references.py` 存放关联课件页，`windows.py` 计算窗设计及通、阻带误差。
- `verify.py` 检查题号顺序、正文覆盖、公式块、引用页与 PDF 链接，渲染每一页，并独立复算若干关键数值与恒等式。数值检查没有覆盖所有证明题。

合订本含用户提供的题面、部分演算、题图和课件摘录，供个人复习使用。
