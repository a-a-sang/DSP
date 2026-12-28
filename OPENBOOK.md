# 从仓库重建开卷资料

在仓库根目录运行。依赖 Python 3、requirements.txt 中的 Python 包、XeLaTeX、TikZ、Noto Serif CJK SC。修订题本已放在 archive/open-book-252，不再依赖仓库外的附件目录。

```sh
python -m pip install -r requirements.txt
python review_chapters.py
python verify_review.py
python make_transforms.py
python openbook.py
python check_openbook.py
python study/make_guide.py
python study/make_summary.py
python study/test_examples.py
python study/test_fixed.py
python study/make_exam.py
python study/index.py
python study/test_layout.py
python study/test_transforms.py
python study/test_exam.py
python study/test_revision.py
```

openbook.py 读取 edition 下的十二分册底稿、DSP-review.pdf 和修订题本，生成 DSP-openbook.pdf 与 DSP-chapters.zip。layout.py 直接重排 edition/1.tex 至 135.tex，原分册底稿只用于题名及提取配图。window_details.py 生成窗函数的计算过程。解法顺序以逐题 TeX 为准。单解题使用一个 one 标记，排版为“解”。多解题依次使用 one、two、three。每题的提示和核心变式在 worked/core1.tex、core3.tex、core6.tex、core10.tex 中维护，每行依次为题号、提示和条件推导，用竖线分隔。旧版的多层扩写不再逐段追加。

study/summary.tex 每页排两个专题。study/make_summary.py 生成六页独立册。合订次序为正文、专项例题、十二专题、考场速查。每次正文页数变化都要重新生成速查、合订本和索引，并更新首页页码。

check_openbook.py 检查题面与跳转，study/test_revision.py 抽查积分、缺失频点、蝶形、分段卷积、舍入及截止频率。详见[核验范围](study/REVIEW.md)。

旧稿与重建前的版本均保留在 Git 历史中。若仅恢复原始源码，可下载 archive/DSP-openbook.bundle 后执行 `git clone -b dsp-openbook DSP-openbook.bundle DSP`。原始分支仍使用同级 attachments 目录。

study/fixed_examples.tex 为定点例题。study/index.py 同时输出 study/DSP-fixed.pdf。

cover.tex 绘制封面。layout.py 将 angles3.tex、angles4.tex、focus.tex 和 views.tex 中的 15 个法三合入相应题目。study/folios.py 在独立成册后编号，合订前移除分册页码。全部生成后运行 `python study/test_layout.py` 检查封面、章标题字号、方法顺序及页码。目录在第 2 至 4 页。

考场速查册由 exam 目录生成。find.txt 的每行给出条件、第一步和题号，make_exam.py 从当前正文取实际页码。先生成正文再编译速查，最后合订。study/index.py 从正文、专题和考场速查册生成打印本、有限字长专册及多采样率专册。若专题调整顺序，须同步修改该脚本中抽取专册的页段。study/test_exam.py 核对反向索引、蝶形两套故障定位与分组滑窗的数值。

开篇由 transforms/base.tex 和四份分稿构成。make_transforms.py 生成独立编号的 study/DSP-transforms.pdf，合订时去除独立页码，保留页顶四个跳转。十二分册仍按章节独立编号。更改开篇后重建正文、考场速查与索引。核对记录见 transforms 下的四份 Markdown。
