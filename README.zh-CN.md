<p align="center">
  <img src="assets/readme/haoxiang-arc.jpg" alt="《好想爱这个世界啊》的四帧：从昏暗的房间到彩色的山坡" width="100%" />
</p>

<h1 align="center">atelier</h1>

<p align="center">
  <em>用智能体创作的工作室：影片、文章，以及之后的一切。</em>
</p>

<p align="center">
  <a href="CHANGELOG.md"><img alt="status: work in progress" src="https://img.shields.io/badge/status-WIP-626C7E"></a>
  <a href="https://www.python.org"><img alt="python 3.14" src="https://img.shields.io/badge/python-3.14-355ACF.svg"></a>
  <a href="https://github.com/kyamagu/skia-python"><img alt="drawn with skia" src="https://img.shields.io/badge/drawn%20with-skia-355ACF.svg"></a>
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>中文</strong>
</p>

这里存的每件作品都是源头而不是成片：画出它的代码、决定它的设计笔记，以及它所回应的素材。影片可以从本仓库逐帧重新渲染出来；视频本身不入库，而是归档在谷歌云盘的 `atelier/<作品>/` 下。

## 作品

<table>
  <tr>
    <td width="34%"><img src="assets/readme/haoxiang-arc.jpg" alt=""></td>
    <td>
      <b>《好想爱这个世界啊》</b> · 华晨宇 · 音乐影片，4 分 19 秒<br>
      一个患抑郁症的孩子的故事，画成孩子自己在深色纸上的粉笔画：一镜到底、没有剪切，
      完全踩着录音室版的时间轴。阴霾是一团黑色涂鸦；朋友、颜色和开阔的傍晚一步步回来。<br>
      <sub><code>hx/</code>（第 4 版，代码绘制）· <code>gx/</code>（动漫生成版，仅作参考）·
      <a href="docs/works/haoxiang.md">作品页</a></sub>
    </td>
  </tr>
  <tr>
    <td width="34%"><img src="assets/readme/buchongfeng-arc.jpg" alt=""></td>
    <td>
      <b>《不重逢》</b> · 华晨宇 · 音乐影片，5 分 37 秒<br>
      用漫画风格的小人和手绘布景，讲一条路上的一生：乡下的童年、县城的中学、离家的火车、大学和大城市。
      每长大一段，他都把八岁的自己落得更远一点；直到一个夜晚，在天桥上，那个小男孩把草帽还给他，
      沿着他们走过的路一路跑回了家。<br>
      <sub><code>bc/</code>（Motion Canvas，TypeScript 在 Canvas 2D 上绘制）·
      <a href="docs/works/buchongfeng.md">作品页</a></sub>
    </td>
  </tr>
</table>

## 一部影片怎么做出来

### 先选工具链

同样是用智能体做视频，有人做出来像动画电影，有人做出来却像 PPT，差别主要在工具链。下面用同一个场景展示四种常见的制作方案，从左到右：

<p align="center">
  <img src="assets/readme/four-toolchains.gif" alt="同一个场景（云、山坡和纸飞机）的四种做法：Python、Motion Canvas、Three.js、Blender" width="100%" />
</p>

| 工具链 | 画面 | 适合 |
| --- | --- | --- |
| **Python**（skia + numpy） | 风格自由，可实现手绘质感 | 艺术动画、数学演示、数据可视化 |
| **Motion Canvas** | 画面干净、动画流畅 | 知识科普、技术教程；同类的 **Remotion** 基于 React，更适合批量生成模板化视频 |
| **Three.js** | 网页实时渲染 | 交互式 3D 场景、沉浸式视觉效果 |
| **Blender** | 完整的 3D 建模与渲染 | 电影级光影、运镜和产品展示；渲染时间最长 |

每件作品在自己的作品页写明所用工具链，规则见 [AGENTS.md › Choosing a toolchain](AGENTS.md#choosing-a-toolchain)。《好想爱这个世界啊》用 Python 画成粉笔画，《不重逢》用 Motion Canvas 画成手绘布景上的漫画小人。

### 步骤

- **先备齐素材。** 录音和带时间轴的歌词下载到 `reference/<作品>/`，然后测量一次，得到时间线：段落、每句歌词的时间点、拍子和起音（`hx/data/timeline.json`）。
- **故事贴着歌词。** 每一句歌词都有对应的画面，用行号和时间来指代（[分镜](hx/STORYBOARD.md)）。
- **全部由代码绘制。** 用选定的工具链绘制（`hx/` 用 skia 和 numpy）；人物在骨架上表演；每一帧都只取决于录音的时间。
- **分块渲染。** 多个进程把原始帧送进 ffmpeg 编码；录音原样从 0 秒开始合入。

## 快速开始

```bash
python3.14 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m hx.still --t 230 --scale 0.5 --out hx/_review/x.jpg     # 渲染一帧
.venv/bin/python -m hx.render --out output/haoxiang-mv.mp4 --audio           # 整片，最终画质
```

加 `--draft` 出 960x540 预览，`--t0`/`--t1` 只渲染一段，加 `--lyrics reference/haoxiangaizhegeshijie/haoxiangaizhegeshijie.lrc` 把歌词烧进画面。

## 文档

| | |
| --- | --- |
| **作品** | [《好想爱这个世界啊》](docs/works/haoxiang.md) · [《不重逢》](docs/works/buchongfeng.md) · [《我离孤单几公里》](docs/works/woligudan.md) |
| **hx 影片** | [设计](hx/DESIGN.md) · [分镜](hx/STORYBOARD.md) · [粉笔工具包](hx/chalk/README.md) · [场景编写指南](hx/scenes/README.md) |
| **bc 影片** | [设计](bc/DESIGN.md) · [分镜](bc/STORYBOARD.md) · [运行与渲染](bc/README.md) |
| **共享代码** | [`mv/engine`](mv/engine/__init__.py) 颜色与绘图基础 · [`mv/encode.py`](mv/encode.py) 编码 |

全部页面见[文档索引](docs/README.md)。

## 参与

给人和智能体的规则（创作约定、代码风格、验证方式、如何使用智能体）在 [AGENTS.md](AGENTS.md)。

## 版权

保留所有权利。`reference/` 下的录音和歌词归其权利人所有，作为参考资料保存于此。
