# WHAT IF? · 如果当初（人生推演沙盒）

![WHAT IF Cover](docs/submission/whatif_cover_16x9.png)

> **在现实付出代价前，先活一次另一条路。**  
> **Live the other path before you pay the real-world price.**

- **在线实机体验 (Live Web Application)**: https://getunfoldia.com/whatif/
- **65秒中文演示视频 (65s Promo & Gameplay Demo)**: https://getunfoldia.com/whatif/demo.mp4
- **完整产品说明计划书 (Product Plan Markdown & PDF)**: [docs/PRODUCT_PLAN_ZH.md](docs/PRODUCT_PLAN_ZH.md) · [WhatIf_产品说明计划书.pdf](docs/submission/WhatIf_%E4%BA%A7%E5%93%81%E8%AF%B4%E6%98%8E%E8%AE%A1%E5%88%92%E4%B9%A6.pdf)
- **出品团队 (Created by)**: **Unfoldia** (Bryan Tjandra 郑明恩 & Phan Ngoc Anh / Mia · 知乎黑客松第三季参赛项目)

---

## 1. 项目简介 (Overview)

**WHAT IF?（如果当初）** 是一款将 **知乎真实人类经验长文** 转化为 **3D 交互式人生分岔推演** 的决策沙盒。面对转行、去留一线城市、读研或独立开发等高成本人生抉择，用户不再只是被动阅读碎片化回答，而是带着自身约束走入两条平行路径，亲历关键节点、概率性现实波折与多维代价账单（储蓄、精力、关系、方向清晰度），最终收获一份绑定知乎真实回答出处的 **《人生推演回执》(Decision Receipt)**。

### 核心亮点
1. **知乎真实经验溯源 (Zhihu Real-Answer Provenance)**: 每一个分岔结果与现实权衡均锚定真实的 `zhihu.com` 问答与专栏亲历切片，拒绝空洞鸡汤与无根据幻觉。
2. **双层多模型概率推演引擎 (Two-Tier Probabilistic Engine)**: 结合实时知乎检索增强、多分支权重归一化（严格满足 $\sum P_i = 100\%$）与个人情境定制推演。
3. **知乎 OAuth 2.0 实名登录联动**: 在自定义推演 (`#/own`) 中接入知乎账号授权，保障高算力实时推演防刷与个性化回执归档。
4. **温暖等距 3D 沙盒交互**: 采用纪念碑谷式等距双门分岔视觉，支持中 / 英双语无缝切换与桌面、移动端即开即玩。

---

## 2. 系统架构 (System Architecture)

```mermaid
flowchart LR
    U["用户浏览器 (3D Web Sandbox)"] -->|"1. 知乎 OAuth 2.0 + PKCE"| ZAuth["知乎开放平台 OAuth"]
    U -->|"2. 提交真实处境与分岔选择"| Cloud["Unfoldia Protected Cloud Engine (whatif-ai)"]
    Cloud -->|"3. 实时问答与亲历证据检索"| ZSearch["知乎直答 / 真实问答库"]
    Cloud -->|"4. Tier-1 深度叙事生成 + Tier-2 概率校准"| LLM["Multi-Stage Reasoning Runtime"]
    LLM -->|"5. 校验 ScenarioContract & 100% 概率守恒"| Cloud
    Cloud -->|"6. 返回 3D 场景状态增量 + 知乎引文回执"| U
```

### 实机界面预览 (Screenshots)

| 首页精选与双门沙盒 | 分岔抉择与多维状态 |
|---|---|
| ![Home](docs/submission/home.png) | ![Beat](docs/submission/beat.png) |

| 知乎真实答主经验切片 | 推演终局与决策回执 |
|---|---|
| ![Voices](docs/submission/voices.png) | ![End](docs/submission/end.png) |

---

## 3. 仓库结构与开源边界说明 (Repository Scope & IP Architecture)

为保护原创核心知识产权（商业级多阶段提示词工程、3D 场景程序化构建管线及防刷安全策略），本项目采用黑客松通行的 **Open-Protocol + Cloud-Hosted Engine** 双仓架构：

- **本公开仓库 (`bryan273/what-if`)** 提供评审与技术核验所需的完整开放协议层：
  - `docs/PRODUCT_PLAN_ZH.md` & `docs/submission/` : 完整参赛计划书、架构说明与高清实机截图。
  - `whatif_protocol/zhihu_oauth.py` : 知乎 OAuth 2.0 + RFC 7636 PKCE 授权构造、CSRF `state` 常量时间校验与用户资料标准化模块。
  - `whatif_protocol/contracts.py` : 推演剧本契约 (`ScenarioContract`)、知乎引文域名白名单校验 (`ZhihuCitation`) 与分支概率严格守恒算法 (`normalize_outcome_weights`)。
  - `whatif_protocol/client.py` : 在线云端推演引擎 (`whatif-ai`) 只读健康检查与协议握手客户端。
  - `schemas/` & `samples/` : JSON Schema 规范及 2 组脱敏精选推演样本。
  - `tests/test_protocol_contracts.py` : 可直接本地运行的单元测试套件。
- **核心渲染与推演引擎仓库 (`what-if-private`)** 由 Unfoldia 私有托管并实时部署于线上环境，评审老师可直接访问 **https://getunfoldia.com/whatif/** 体验全部精选剧本与知乎登录实时自定义推演。

---

## 4. 本地协议与契约核验 (Quick Verification for Judges)

```bash
pip install -r requirements.txt
pytest -v
```

测试套件将自动核验：
1. 样本推演剧本与知乎引文出处的完整性；
2. 任意权重输入下的分支概率归一化守恒（精确等于 `100%`）；
3. 知乎引文 HTTPS 域名白名单拦截；
4. 知乎 OAuth 2.0 PKCE S256 挑战码生成与防伪造 `state` 校验。

---

## 5. 版权声明 (License)

Copyright © 2026 **Bryan Tjandra (郑明恩), Phan Ngoc Anh (Mia) & Unfoldia** (`https://getunfoldia.com`).  
All Rights Reserved. 本仓库仅供 **知乎黑客松第三季** 赛事评审浏览与技术核验使用，详见 [LICENSE](LICENSE)。
