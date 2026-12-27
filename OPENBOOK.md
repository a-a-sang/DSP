# 从仓库重建开卷资料

在仓库根目录运行。依赖 Python 3、requirements.txt 中的 Python 包、XeLaTeX、TikZ、Noto Serif CJK SC。修订题本已放在 archive/open-book-252，不再依赖仓库外的附件目录。

```sh
python -m pip install -r requirements.txt
python openbook.py
python check_openbook.py
mkdir -p cache/guide
export XDG_CACHE_HOME="$PWD/cache"
for pass in 1 2
do
    xelatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=cache/guide study/guide.tex
done
cp cache/guide/guide.pdf study/guide.pdf
python study/test_examples.py
python study/index.py
```

openbook.py 读取 edition 下的十二分册底稿、DSP-review.pdf 和修订题本，生成 DSP-openbook.pdf 与 DSP-chapters.zip。6-2 由 edition/53.tex 单独重排。其余旧答案 TeX 修改后，需要先更新相应的分册底稿。不能直接把 edition 下的 PDF 当作当前打印版。

- recap*.json 存放原有知识总结，derivations.tex 补充十题推导，shortcuts.txt 按题号指定快解提示。
- diagrams*.json 存放图稿，deep*.json 和 depth.txt 存放进一步讨论。energy.tex 按分母加号约定推导噪声能量。
- study/guide.tex 是独立六页速查。study/index.py 从实际书签生成检索表并把速查追加到正文末尾。修改页数后同步更新首页的速查页码。
- check_openbook.py 对照题本全宽文字、墨迹和跳转，核验分章并抽算频谱和噪声。study/test_examples.py 检验递推、多相和 Kaiser 数值。范围见 [复核说明](study/REVIEW.md)。

旧稿与重建前的版本均保留在 Git 历史中。若仅恢复原始源码，可下载 archive/DSP-openbook.bundle 后执行 `git clone -b dsp-openbook DSP-openbook.bundle DSP`。原始分支仍使用同级 attachments 目录。
