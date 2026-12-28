# 教师打印包 · 305 页穿插版

[下载 PDF](https://raw.githubusercontent.com/a-a-sang/DSP/main/teacher-print/DSP-teacher-interleaved.pdf) · [79 页专题目录](TOPICS.md) · [按题号查页](INDEX.md) · [新旧页码对照](page-map.csv)

取自 `DSP-teacher-print.zip` 内最大的文件 `01-彩印及索引/DSP-print.pdf`。原第 1–226 页保留相对顺序，原第 227–305 页按主题整页插入。跨章的总表放在四种变换之后，多题共用的专题只放一次。例如第 30 页讲采样与折叠，紧接第 31 页的 1-2。第 32 页讲带通采样区间，紧接第 33 页的 1-3。第 25 页“专题内页”栏按新版 PDF 的实际页码查找。

79 页专题在页顶留白处加印“专题总结”及具体主题，书签同步标注。正文保留原排版。页脚、目录和反查表中的定位数字已更新，书签和内部链接按新页序定位。配套索引仅适用于此版。

## 复核

在本目录运行 `python reorder.py /path/to/DSP-teacher-print.zip`。依赖 PyMuPDF、NumPy、fonttools 、Noto Sans CJK 和 Liberation Serif 字体。原 PDF 的 SHA-256 为 `00aaff3d754f387c47b0eba3742f6eabcb3b9fd94f500bf25a736722c801a66d`。

脚本检查所有原页恰好出现一次，核对书签、页脚和 991 个内部链接的区域及目标页。按 144 dpi 渲染新旧对应页，排除新增专题页眉、页脚数字及替换的索引数字区域后，305 页的 RGB 像素完全相同。
