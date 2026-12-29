# P6 · 多期限预测的可识别性

只有三个累计预测时，哪些分段收益可以识别，哪些取决于先验？

**2026-12-29 · 合成路径**　P5 的累计预测能约束三个分段。广义 Ridge 在本模拟降低分段误差，单边 10 bp 下两种方法净效用仍为负。

[首轮结果与复现命令](RESULTS.md) · [跨组审查](https://github.com/mengmeng12/alpha-research-inputs/blob/main/REVIEW.md)

[研究计划](PLAN.md) · [输入契约](https://github.com/mengmeng12/alpha-research-inputs/blob/main/CONTRACT.md) · [研究协议](https://github.com/mengmeng12/alpha-research-inputs/blob/main/PROTOCOL.md) · [六组进度](https://github.com/mengmeng12/alpha-research-inputs)


## 本地复核

本轮使用 Python 3.13.5，依赖版本见 [requirements.txt](requirements.txt)。先将 [P5](https://github.com/mengmeng12/alpha-decay-modeling) 克隆到同级目录 alpha-decay-modeling，复用其模拟接口。

```sh
python -B -m unittest discover -v
```
