# 企服服务协同 AI SaaS · 经理演示视频

此目录用于生成给管理层观看的 v2.2 产品方向演示视频。

## 产出文件

- `manager-demo-v2.2.mp4`：最终视频，中文旁白优先，已做响度标准化。
- `manager-demo-v2.2-voice-fixed.mp4`：同内容的兼容文件名版本，避免播放器缓存同名旧文件。
- `narration-check.mp3`：单独旁白音频，用于确认本机是否能听到解读。
- `manager-demo-v2.2-with-bgm-backup.mp4`：旧版带背景音乐备份。
- `silent-demo.mp4`：无声画面版本。
- `narration.txt`：旁白文案。
- `frames/`：由 Chrome headless 截取的关键画面。
- `segments/`：每个镜头的中间视频片段。

## 设计决策

- 角色：给经理看，用于判断“是否值得推进”，不是给开发者看技术细节。
- 哲学：信息建筑 + 克制型运营工作台。重点展示业务闭环、效率收益和商业化路径。
- 取舍：不做营销 hero，不突出通用 Agent Builder，不承诺全自动记账 / 报税 / 法律意见。
- 质量门：使用真实 v2.2 原型截图；AI 能力明确标注人工确认边界；最终版不混背景音乐，优先保证旁白解读在常见播放器中清晰可听。

## 重新生成

```bash
bash spec-driven-dev/demo/manager-demo-v2.2/build-manager-demo.sh
```
