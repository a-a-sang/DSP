# 从仓库重建开卷资料

在仓库根目录运行。依赖 Python 3、requirements.txt 中的 Python 包、XeLaTeX、TikZ、Noto Serif CJK SC。修订题本已放在 archive/open-book-252，不再依赖仓库外的附件目录。

```sh
python -m pip install -r requirements.txt
python review_chapters.py
python openbook.py
python check_openbook.py
python study/make_guide.py
python study/test_examples.py
python study/test_fixed.py
python study/make_exam.py
python study/index.py
python study/test_layout.py
python study/test_exam.py
```

openbook.py 读取 edition 下的十二分册底稿、DSP-review.pdf 和修订题本，生成 DSP-openbook.pdf 与 DSP-chapters.zip。layout.py 直接重排 edition/1.tex 至 135.tex，原分册底稿只用于题名及提取配图。window_details.py 生成窗函数的计算过程。解法顺序以逐题 TeX 为准。单解题使用一个 one 标记，排版为“解”。多解题依次使用 one、two、three。worked 目录的 txt 文件每行按题号、提示、变式分列。提示优先配合 worked/bridges.tex 的中间推导，其余题从 shortcuts.txt 补入含公式的提示。更新题目后检查 layout.py 的分页预留。

- recap*.json 存放原有知识总结，derivations.tex 补充十题推导，shortcuts.txt 按题号指定快解提示。
- diagrams*.json 存放图稿，deep*.json 和 depth.txt 存放进一步讨论。energy.tex 按分母加号约定推导噪声能量。
- variants.txt 每行一题，第一处分隔符左侧为题号。study/make_guide.py 统一专题版式，生成 methods.pdf 和最后六页的 guide.pdf。study/nav.py 维护专题页码。study/index.py 从实际书签生成检索表并把速查追加到正文末尾。修改页数后同步更新首页的速查页码。
- check_openbook.py 对照题本全宽文字、墨迹和跳转，核验分章并抽算频谱和噪声。study/test_examples.py 检验递推、多相和 Kaiser 数值。范围见 [复核说明](study/REVIEW.md)。

旧稿与重建前的版本均保留在 Git 历史中。若仅恢复原始源码，可下载 archive/DSP-openbook.bundle 后执行 `git clone -b dsp-openbook DSP-openbook.bundle DSP`。原始分支仍使用同级 attachments 目录。

variant_steps.tex 补充变式推演。study/fixed_examples.tex 为定点例题。study/index.py 同时输出 study/DSP-fixed.pdf。

cover.tex 绘制封面。layout.py 将 angles3.tex、angles4.tex、focus.tex 和 views.tex 中的 15 个法三合入相应题目。study/folios.py 在独立成册后编号，合订前移除分册页码。全部生成后运行 `python study/test_layout.py` 检查封面、章标题字号、方法顺序及页码。目录在第 2 至 4 页。

考场速查册由 exam 目录生成。find.txt 的每行给出条件、第一步和题号，make_exam.py 从当前正文取实际页码。先生成正文再编译速查，最后合订。题后扩展取自 exam/*.json。study/index.py 从正文、专题和考场速查册生成打印本、有限字长专册及多采样率专册。若专题调整顺序，须同步修改该脚本中抽取专册的页段。study/test_exam.py 核对反向索引、蝶形两套故障定位与分组滑窗的数值。
