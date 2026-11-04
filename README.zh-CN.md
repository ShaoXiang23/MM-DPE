<h1 align="center"><img src="project-page/assets/favicon.svg" width="32" height="32" alt=""> MM-DPE</h1>
<p align="center"><strong>面向音视频说话人日志的<br>多模态动态提示编辑器</strong></p>
<p align="center">Shaoxiang Guo &nbsp;·&nbsp; Susanto Rahardja<br><sub>浙江大学 · 信息与电子工程学院</sub></p>

<div align="center">

[🎬 项目页](project-page/README.md) &nbsp;·&nbsp; [方法](#方法) &nbsp;·&nbsp; [📊 结果](#结果) &nbsp;·&nbsp; [快速开始](#快速开始) &nbsp;·&nbsp; [English](README.md)

</div>

<p align="center">
<a href="project-page/assets/v2/keep-local.jpg"><img src="project-page/assets/v2/keep-local.jpg" width="258" alt="Keep 保留 S2 和 S3 的重叠语音。"></a>
<a href="project-page/assets/v2/add-local.jpg"><img src="project-page/assets/v2/add-local.jpg" width="258" alt="Add 恢复漏掉的 S3 语音。"></a>
<a href="project-page/assets/v2/remove-local.jpg"><img src="project-page/assets/v2/remove-local.jpg" width="258" alt="Remove 移除多余的 S2 激活并保留 S1。"></a>
</p>

**Keep · Add · Remove。** 中间的样例中，初稿漏掉了 S3 的一段语音，MM-DPE 恢复了这 1.595 秒发言。点击图片可以查看细节，[本地项目页](project-page/README.md)可播放带声音的片段和时间轴。

## 摘要

音视频说话人日志回答“谁在什么时候说话”。多人同时开口时，初稿可能只识别出一位说话人，也可能把语音分给已经停止发言的人。MM-DPE 将预测的重叠模式与说话人组成变化编码为连续结构提示，用它从相邻窗口聚合与候选身份对齐的语音、面部和唇动证据。时间注意力和说话人间注意力为每位候选人计算 Keep、Add、Remove 分数，联合解码器据此选出修正后的活动说话人集合。

## 方法

[![Figure 2，音视频前端、动态提示、两个注意力方向及活动说话人联合解码。](assets/method.png)](assets/method.png)

**Figure 2.** 时间注意力跟踪同一候选人在相邻窗口中的活动，说话人间注意力比较同一时刻的不同候选人。两者共同支持保留重叠语音，也能通过移除一个候选人并加入另一个来纠正身份。[网络结构与解码](docs/METHOD.md)

## 结果

每行比较同一条件下的 **MM Primary 初稿**和 **MM-DPE 编辑结果**。**DER 降低值 = 初稿 DER − 编辑后 DER**。例如，AVA-AVD 使用参考 VAD 时，按两位小数显示为 **19.46 − 16.98 = 2.48**。表格先用完整精度计算差值，再保留四位小数。

### AMI 与 AVA-AVD

| 测试集 | 条件 | MM Primary | MM-DPE | DER 降低值 |
|:--|:--|--:|--:|--:|
| AMI SDM · Test16 | 参考 VAD | 14.2527 | 9.9936 | **4.2591** |
| AMI SDM · Test16 | 预测 VAD | 19.6330 | 15.8012 | **3.8317** |
| AVA-AVD · Test54 | 参考 VAD | 19.4575 | 16.9793 | **2.4782** |
| AVA-AVD · Test54 | 预测 VAD | 34.3591 | 32.6732 | **1.6860** |

参考 VAD 下，AMI 的漏检从 **9.55** 降至 **4.35**，AVA-AVD 的说话人混淆从 **16.54** 降至 **14.22**。[开发集和验证集成绩](docs/EVALUATION.md#development-and-validation-splits)

### MSDWild

| 测试集 | 条件 | MM Primary | MM-DPE | DER 降低值 |
|:--|:--|--:|--:|--:|
| MSDWild · Few490 | 官方框／轨迹 | 10.9180 | 7.4250 | **3.4930** |
| MSDWild · Few490 | 自动框／轨迹 | 11.4199 | 8.8221 | **2.5979** |
| MSDWild · Many177 | 官方框／轨迹 | 25.3845 | 19.4230 | **5.9614** |
| MSDWild · Many177 | 自动框／轨迹 | 28.1772 | 21.9159 | **6.2613** |

各组均使用 0.25 秒 collar，计入重叠语音，对完整音频评分。AVD 和 AMI 在两种 VAD 条件下均保留原有标注辅助视觉关联。MSDWild 使用预测语音活动，分别配套官方或自动轨迹。第二张图展示 Few490，表格另列 Many177 的两组结果。[协议与误差分项](docs/EVALUATION.md) · [完整精度](docs/results.json)

<p align="center">
<a href="assets/results-ref-vad.pdf"><img src="assets/results-ref-vad.png" width="385" alt="使用参考 VAD"></a>
<a href="assets/results-system-vad.pdf"><img src="assets/results-system-vad.png" width="385" alt="无参考 VAD"></a>
</p>

[使用参考 VAD · PDF](assets/results-ref-vad.pdf) &nbsp;·&nbsp; [无参考 VAD · PDF](assets/results-system-vad.pdf)

## 快速开始

克隆私有仓库后，在本地打开项目页即可查看三个选定案例及对应时间轴。

```bash
git clone https://github.com/ShaoXiang23/MM-DPE.git
cd MM-DPE
node project-page/preview.mjs 8768
```

浏览器打开 `http://127.0.0.1:8768/`。也可以在 Python 3.10–3.12 环境中运行合成时间轴示例。

```bash
python -m pip install -r requirements.txt
python -m pip install -e . --no-deps
mm-dpe demo --output outputs/demo
```

打开 `outputs/demo/index.html` 可播放、拖动时间轴，并查看导出的两份 RTTM。[Demo 指南](docs/DEMO.md)

### 神经网络推理

随库提供的四套配置接收**已绑定候选身份的 MSDWild 特征包**及配套权重。先按[安装指南](docs/INSTALL.md)准备 PyTorch，再按[输入规范](docs/INPUT_SCHEMA.md)准备 NPZ 与元数据。

```bash
mm-dpe validate-inputs --features /local/features/recording.npz \
  --metadata /local/features/recording.json
mm-dpe infer --features /local/features/recording.npz \
  --metadata /local/features/recording.json --scheme configs/GT_Few490.json \
  --checkpoint-root /local/model_bundle --output outputs/recording.rttm --device cpu
```

CLI 校验 Editor 哈希后输出 RTTM 和来源记录。AVD、AMI 各自沿用对应的外部前端与专用推理入口。[发布范围](docs/RELEASE_SCOPE.md)

## 数据处理

先固定录制清单和数据划分，对齐音频与视觉轨迹，用 mask 记录缺失的面部或唇动观测。运行配套 Primary，按其预测身份绑定候选证据，校验特征包后执行编辑，将保存的 RTTM 交给独立评分程序。[数据准备步骤](docs/DATA_PREPARATION.md) · [权重配套关系](docs/CHECKPOINTS.md)

已有检查详见[验证记录](docs/VALIDATION.json)。论文准备中。[代码许可](LICENSE) · [相关资源](THIRD_PARTY.md)
