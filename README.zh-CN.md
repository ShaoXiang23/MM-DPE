<div align="center">

# MM-DPE
### 面向音视频说话人日志的多模态动态提示编辑器

**Shaoxiang Guo · Susanto Rahardja**  
浙江大学 · 信息与电子工程学院

[**项目网页**](project-page/README.md) &nbsp; / &nbsp; [**方法**](#方法) &nbsp; / &nbsp; [**结果**](#结果) &nbsp; / &nbsp; [**快速开始**](#快速开始) &nbsp; / &nbsp; [**Demo**](docs/DEMO.md) &nbsp; / &nbsp; [**English**](README.md)

<sub>论文准备中 · 私有研究仓库</sub>

<br>

<a href="assets/method.png"><img src="assets/method.png" width="100%" alt="论文 Figure 2：音视频前端、动态结构提示、说话人编码、上下文聚合、时间与说话人注意力，以及联合 Keep/Add/Remove 解码。"></a>

**保留正确活动 · 恢复遗漏语音 · 移除错误激活**  
<sub>直接采用本地论文 Figure 2，点击可查看完整分辨率</sub>

</div>

## 摘要

音视频说话人日志利用语音和视觉线索判断“谁在什么时候说话”。重叠语音、说话人组成变化以及视觉缺失，使稳定的身份归属与活动检测具有挑战。**MM-DPE** 将初始日志的细化建模为结构化编辑，用动态会话结构和身份对齐的多模态证据共同指导修正。

预测的重叠模式与说话人组成关系形成连续结构提示，引导说话人编码以及相邻窗口中音频、Face、Lip 证据的聚合。统一 Editor 通过时间注意力和说话人间注意力输出 **Keep、Add、Remove** 分数，再联合解码活动说话人集合。下面在 AVA-AVD、AMI 和 MSDWild 上，仅比较各自配套的 MM Primary 与 MM-DPE。

## 方法

1. **描述会话结构：** 从多模态观测中预测重叠与说话人组成。
2. **聚合说话人证据：** 用动态提示引导编码及上下文聚合，保留模态缺失 mask。
3. **统一编辑与解码：** 联合时间和说话人信息，以 Keep/Add/Remove 细化初稿。

动态提示是连续结构向量，图中文字只是语义示意。身份纠正由 Remove 与 Add 协同表达。[网络与推理细节 →](docs/METHOD.md)

## 结果

**只做自身配套对比：MM Primary → MM-DPE。** DER 单位为 %，越低越好。所有行均为 0.25 秒 collar、计入重叠、完整音频 UEM。直接复用本地已完成的误差分解图；表格保留冻结记录的四位小数。

### 使用 Ref-VAD

<a href="assets/results-ref-vad.png"><img src="assets/results-ref-vad.png" width="100%" alt="AMI 与 AVA-AVD 使用 Ref-VAD 时的自身误差分解对比。"></a>

| 数据集 | 测试集 | MM Primary ↓ | MM-DPE ↓ | 降低百分点 |
|:--|:--|--:|--:|--:|
| AVA-AVD | 54 段 | 19.4575 | **16.9793** | 2.4782 |
| AMI SDM · Array01 | 16 场 | 14.2527 | **9.9936** | 4.2591 |

### 不使用 Ref-VAD

<a href="assets/results-system-vad.png"><img src="assets/results-system-vad.png" width="100%" alt="无 Ref-VAD 条件下 AMI、AVA-AVD 与 MSDWild Few 的自身误差分解对比。"></a>

| 数据集 | 评测条件 | MM Primary ↓ | MM-DPE ↓ | 降低百分点 |
|:--|:--|--:|--:|--:|
| AVA-AVD · Test54 | 预测时间 VAD | 34.3591 | **32.6732** | 1.6860 |
| AMI SDM · Test16 | 预测时间 VAD | 19.6330 | **15.8012** | 3.8317 |
| MSDWild · Few490 | 官方框／轨迹 | 10.9180 | **7.4250** | 3.4930 |
| MSDWild · Few490 | 自动框／轨迹 | 11.4199 | **8.8221** | 2.5979 |
| MSDWild · Many177 | 官方框／轨迹 | 25.3845 | **19.4230** | 5.9614 |
| MSDWild · Many177 | 自动框／轨迹 | 28.1772 | **21.9159** | 6.2613 |

**协议说明：** AVD/AMI 保留原有标注辅助视觉关联；替换时间 VAD 不意味着取消这些辅助。MSDWild 官方框只表示视觉几何条件，不等于使用参考语音活动。每行仅在其配套条件内比较；Many177 的两组结果补充在原 Few490 图之后。

以上是已有冻结结果，此次没有重新训练或重评数据集。AVD 保持原 MAP 路线，AMI 使用最终统一 Editor 与固定校准风险解码，MSDWild 四行各有配套配置。[完整精度](docs/results.json) · [分项、协议与选模历史](docs/EVALUATION.md) · [来源哈希](docs/results_provenance.json)

## 快速开始

使用 Python 3.10–3.12；离线示意 demo 只需要 NumPy：

```bash
git clone https://github.com/ShaoXiang23/MM-DPE.git
cd MM-DPE
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
mm-dpe demo --output outputs/demo
```

打开 `outputs/demo/index.html`，可以播放、暂停、拖动时间轴，并查看导出的两份示意 RTTM。该示例使用合成数据，不需要权重。

<details>
<summary><strong>展开 Keep / Add / Remove 动图示意</strong></summary>

<br>
<img src="assets/actions.gif" width="100%" alt="合成初稿与编辑后时间轴的动作示意。">

这里展示动作语义，不代表实测模型结果。[Demo 指南 →](docs/DEMO.md)

</details>

### 实际神经网络推理

先按[安装文档](docs/INSTALL.md)准备 PyTorch，单独提供配套权重，并按[输入规范](docs/INPUT_SCHEMA.md)准备已绑定候选身份的特征包：

```bash
mm-dpe validate-inputs --features /local/features/recording.npz \
  --metadata /local/features/recording.json
mm-dpe infer --features /local/features/recording.npz \
  --metadata /local/features/recording.json \
  --scheme configs/GT_Few490.json --checkpoint-root /local/model_bundle \
  --output outputs/recording.rttm --device cuda:0
```

无 CUDA 时可用 `--device cpu`。CLI 检查 Editor SHA256，输出 RTTM 和来源记录。**当前随库提供的是 MSDWild 特征包到 RTTM 的稳定推理配置。** AVD/AMI 表格记录原研究系统的结果；原始媒体前端、注册和各自专用推理入口仍需外部配套实现。

## 数据处理与文档

| 文档 | 内容 |
|:--|:--|
| [安装与依赖](docs/INSTALL.md) | 固定版本、CPU/CUDA 环境、可选工具 |
| [数据准备](docs/DATA_PREPARATION.md) | 划分、音视频同步、裁剪、mask、特征和候选证据 |
| [输入规范](docs/INPUT_SCHEMA.md) | 张量形状、时间边界及校验 |
| [权重配套](docs/CHECKPOINTS.md) | 配置与 SHA256，不含权重文件 |
| [评测说明](docs/EVALUATION.md) | 数据条件、DER 分项与结果边界 |
| [发布范围](docs/RELEASE_SCOPE.md) | 当前代码能力与外部依赖 |

处理顺序为：**本地数据 → 同步观测 → 冻结编码器特征 → Primary 与候选证据 → 输入校验 → MM-DPE → 独立评分**。替换数据集、视觉条件或 Primary 前，请先检查完整处理指南。

## 实现与引用

包含 **1,215,299 参数的 ConfidenceEditor**、三个 Primary 神经组件、MSDWild 物理视窗联合解码、输入校验与 RTTM 导出。已有 8 项 CPU 检查，以及四套 Editor 在合成输入上与原实现的逐元素一致性记录，见[验证凭据](docs/VALIDATION.json)。

推理包不包含训练代码、数据集、标签、特征缓存和权重；论文结构图经作者授权加入。仓库保持 **Private**，不开启 Pages。论文正式元信息确定后补充 BibTeX。代码沿用作者选择的 [MIT License](LICENSE)，外部资源遵循各自许可。

## 私有项目网页

[project-page/](project-page/README.md) 保存这一版学术项目页，以及真实 Keep、Add、Remove 的 6 个 GIF、6 个带声音片段、3 个完整 SD_demo 录制与展示时间轴。从仓库根目录运行 `node project-page/preview.mjs 8768`，再打开 `http://127.0.0.1:8768/` 即可本地预览。大媒体按无损分块保存，启动时自动校验 SHA256 并还原。

这些精选展示素材是推理包媒体排除规则的有限例外，沿用原数据/媒体条款，不由 MIT 代码许可证重新授权。项目网页与推理代码分目录维护，保持 Private，不开启 Pages。

首页延续项目网页的风格，并参考 [SuGaR](https://github.com/Anttwo/SuGaR)、[Nerfies](https://github.com/google/nerfies) 与 [Segment Anything](https://github.com/facebookresearch/segment-anything) 的研究仓库组织方式。这里的方法图和结果图均来自本项目已有图件。
