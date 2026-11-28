<h1 align="center"><img src="project-page/assets/favicon.svg" width="32" height="32" alt=""> MM-DPE</h1>
<p align="center"><strong>面向音视频说话人日志的<br>多模态动态提示编辑器</strong></p>
<p align="center">Shaoxiang Guo &nbsp;·&nbsp; Zhen Xue &nbsp;·&nbsp; Xue Wen &nbsp;·&nbsp; Susanto Rahardja<br><sub>浙江大学 · 信息与电子工程学院</sub></p>

<div align="center">

[🎬 项目页](project-page/README.md) &nbsp;·&nbsp; [方法](#方法) &nbsp;·&nbsp; [📊 结果](#结果) &nbsp;·&nbsp; [定性评估](#定性评估与例子) &nbsp;·&nbsp; [快速开始](#快速开始) &nbsp;·&nbsp; [English](README.md)

</div>

<p align="center">
<a href="project-page/assets/v2/keep-local.gif"><img src="project-page/assets/v2/keep-local.gif" width="258" alt="Keep 保留 S2 和 S3 的重叠语音。"></a>
<a href="project-page/assets/v2/add-local.gif"><img src="project-page/assets/v2/add-local.gif" width="258" alt="Add 恢复漏掉的 S3 语音。"></a>
<a href="project-page/assets/v2/remove-local.gif"><img src="project-page/assets/v2/remove-local.gif" width="258" alt="Remove 移除多余的 S2 激活并保留 S1。"></a>
</p>

**Keep · Add · Remove。** 中间的样例中，初稿漏掉了 S3 的一段语音，MM-DPE 恢复了这 1.595 秒发言。点击 GIF 可以查看细节，[本地项目页](project-page/README.md)可播放带声音的片段和时间轴。

## 摘要

音视频说话人日志回答“谁在什么时候说话”。多人同时开口时，初稿可能只识别出一位说话人，也可能把语音分给已经停止发言的人。MM-DPE 将预测的重叠模式与说话人组成变化编码为连续结构提示，用它从相邻窗口聚合与候选身份对齐的语音、面部和唇动证据。时间注意力和说话人间注意力为每位候选人计算 Keep、Add、Remove 分数，联合解码器据此选出修正后的活动说话人集合。

## 方法

[![Figure 2，音视频前端、动态提示、两个注意力方向及活动说话人联合解码。](assets/method.png)](assets/method.png)

**Figure 2.** 时间注意力跟踪同一候选人在相邻窗口中的活动，说话人间注意力比较同一时刻的不同候选人。两者共同支持保留重叠语音，也能通过移除一个候选人并加入另一个来纠正身份。[网络结构与解码](docs/METHOD.md)

## 结果

### AMI 与 AVA-AVD

| 测试集 | VAD | Collar | MM-DPE DER |
|:--|:--|--:|--:|
| AMI far-field · Test16 | 参考 VAD | 0.25 s | **6.23** |
| AMI far-field · Test16 | 预测 VAD | 0.25 s | **11.14** |
| AVA-AVD · Test54 | 参考 VAD | 0.25 s | **15.97** |
| AVA-AVD · Test54 | 预测 VAD | 0.25 s | **30.23** |

AMI 使用 DOVER-Lap 融合四路远场麦克风的预测。在 AVA-AVD Test54 的参考 VAD 条件下，MM-DPE 将 DER 从 18.05 降到 15.97，降低了 2.08。[AVA-AVD 消融结果](docs/EVALUATION.md#ablations)

### MSDWild

| 测试集 | VAD | Collar | MM-DPE DER |
|:--|:--|--:|--:|
| MSDWild · Few490 | 预测 VAD | 0.25 s | **6.96** |
| MSDWild · Many177 | 预测 VAD | 0.25 s | **19.27** |
| MSDWild · Few490 | 预测 VAD | 0 s | **14.99** |

MSDWild 使用自动检测的人脸轨迹。所有成绩均计入重叠语音。[评测口径](docs/EVALUATION.md) · [结果数据](docs/results.json)

<p align="center">
<a href="assets/figure-5.png"><img src="assets/figure-5.png" alt="论文评测设置下 AVA-AVD 与 MSDWild 的 DER"></a><br>
<sub>图 5. AVA-AVD 和 MSDWild 上的 DER。</sub>
</p>

## 定性评估与例子

论文案例展示了 MM-DPE 如何在 MSDWild 和 AMI 补回漏掉或提前结束的重叠语音，以及如何调整 AVA-AVD 的说话人边界。图 6 并排对照初始结果、编辑结果和参考标注。

<p align="center">
<a href="assets/figure-6.png"><img src="assets/figure-6.png" alt="六个片段的初始、编辑后和参考说话人时间轴"></a><br>
<sub>图 6. MSDWild、AMI 和 AVA-AVD 的定性示例。</sub>
</p>

## 快速开始

在仓库根目录启动本地项目页，即可查看三个示例。

```bash
node project-page/preview.mjs 8768
```

项目页提供全景片段、有声视频和完整录制的时间轴。

[打开本地预览](http://127.0.0.1:8768/) · [项目页说明](project-page/README.md)

[代码许可](LICENSE) · [上游资源](THIRD_PARTY.md)
