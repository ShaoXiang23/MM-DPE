<h1 align="center"><img src="project-page/assets/favicon.svg" width="32" height="32" alt=""> MM-DPE</h1>
<p align="center"><strong>面向音视频说话人日志的<br>多模态动态提示编辑器</strong></p>
<p align="center">Shaoxiang Guo &nbsp;·&nbsp; Zhen Xue &nbsp;·&nbsp; Xue Wen &nbsp;·&nbsp; Susanto Rahardja<br><sub>浙江大学 · 信息与电子工程学院</sub></p>

<div align="center">

[📊 定量评估](#定量评估) &nbsp;·&nbsp; [🎬 定性评估与例子](#定性评估与例子) &nbsp;·&nbsp; [English](README.md)

</div>

MM-DPE 根据语音重叠和说话人组成的变化，结合音频、人脸与唇动证据编辑初始日志，保留正确活动、恢复漏检语音，并移除错误归属。

## 定量评估

| 数据集 | Collar | 参考 VAD | 预测 VAD |
|:--|--:|--:|--:|
| AMI far-field · Test16 | 0.25 s | 6.23 | 11.14 |
| AVA-AVD · Test54 | 0.25 s | 15.97 | 30.23 |
| MSDWild · Few490 | 0.25 s | — | 6.96 |
| MSDWild · Many177 | 0.25 s | — | 19.27 |
| MSDWild · Few490 | 0 s | — | 14.99 |
| MISP 2022 · Dev10 | 0 s | 7.05 | — |

AMI 使用四路远场麦克风并通过 DOVER-Lap 融合预测。MSDWild 使用自动检测的人脸轨迹。MISP 2022 在 Dev10 上采用官方参考 VAD 口径。所有成绩均计入重叠语音。

<p align="center">
<a href="assets/results-ref-vad.pdf"><img src="assets/results-ref-vad.png" width="385" alt="DER with reference VAD"></a>
<a href="assets/results-system-vad.pdf"><img src="assets/results-system-vad.png" width="385" alt="DER with predicted VAD"></a>
</p>

[特征与模块消融](docs/EVALUATION.md#ablations) · [参考 VAD 图（PDF）](assets/results-ref-vad.pdf) · [预测 VAD 图（PDF）](assets/results-system-vad.pdf)

## 定性评估与例子

定性分析展示了 MM-DPE 如何在 MSDWild 和 AMI 上补回漏掉或过早结束的重叠语音。在 AVA-AVD 短重叠片段中，联合调整两位说话人的起止边界可以恢复重叠。这些案例也说明，即使人数相同，说话人组成的变化仍可能需要不同的编辑。

下方三个 MSDWild 实例对应 **Keep、Add、Remove**。点击缩略图可查看时间轴细节。带声音的片段和完整录制预览见[项目页](project-page/README.md)。

<p align="center">
<a href="project-page/assets/v2/keep-local.jpg"><img src="project-page/assets/v2/keep-local.jpg" width="258" alt="Keep 保留已有的重叠语音。"></a>
<a href="project-page/assets/v2/add-local.jpg"><img src="project-page/assets/v2/add-local.jpg" width="258" alt="Add 补回漏掉的语音。"></a>
<a href="project-page/assets/v2/remove-local.jpg"><img src="project-page/assets/v2/remove-local.jpg" width="258" alt="Remove 移除错误的说话人归属。"></a>
</p>
