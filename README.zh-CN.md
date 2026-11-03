# MM-DPE：多模态动态提示编辑器

[English](README.md) · [方法](docs/METHOD.md) · [安装](docs/INSTALL.md) · [数据处理](docs/DATA_PREPARATION.md) · [输入格式](docs/INPUT_SCHEMA.md)

当前为 **Private 私有预发布版**，整理推理组件与复现说明。论文尚未公开；不标注虚构的会议、DOI 或 arXiv 链接。

![MM-DPE 结构图](assets/overview.svg)

MM-DPE 以已有的说话人日志为初稿，结合冻结的音频、Face、Lip 表示、候选说话人证据和动态提示，由同一个 Editor 预测 Keep / Add / Remove。时间注意力与候选间注意力汇聚上下文，最后通过联合解码选择同时活动的说话人。身份纠正是联合 Add＋Remove，不是第四个外挂网络。

## 可以直接运行什么

```bash
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
mm-dpe demo --output outputs/demo
```

打开 `outputs/demo/index.html`。演示包含播放、暂停、拖动进度与本地视频加载；视频只在浏览器里打开，不上传。示意活动和 GIF 为人工构造，明确不冒称真实模型预测。

实际神经推理入口为 `mm-dpe infer`，需要外部提供匹配的权重和已经绑定候选身份的特征包。保留了 1,215,299 参数 ConfidenceEditor 及原物理时间联合解码。**本版尚不提供从任意原始视频自动重建所有编码器特征、Primary 候选与注册证据的一键流水线**。这些外部依赖和处理步骤逐项写在数据文档中。

## 冻结结果

MSDWild 使用 0.25 秒 collar、包含 overlap、完整录制 UEM；每行均为单独冻结的配套方案。

| 条件 | 配套 Primary DER% | MM-DPE DER% |
|---|---:|---:|
| 官方框 Few490 | 10.9180 | 7.4250 |
| 官方框 Many177 | 25.3845 | 19.4230 |
| 自动框 Few490 | 11.4199 | 8.8221 |
| 自动框 Many177 | 28.1772 | 21.9159 |

这些数字来自冻结研究结果，未使用本次仓库重新评测。MISP 官方 Primary 的起点为 13.358542633349108%（13.36%）；Keep 门禁不等于 DPE 增益，本仓库不报告新的 MISP 改善。

## 文件范围

本仓库只包含经筛选的推理组件、输入校验、数据清单工具、文档、原创矢量图和合成示意动画。不包含训练入口、损失、优化器、数据集音视频、标注、特征缓存或权重。四组权重仅登记文件名与 SHA256，实际任务权重在服务器独立打包；不会由脚本自动下载。

真实 SD_demo 案例继续保留在原本地项目页，本次未将数据集片段复制进 Git。代码沿用仓库所有者创建时选择的 MIT License；仓库仍保持 Private，数据和外部权重的许可另行适用，不自动发布 Pages。

