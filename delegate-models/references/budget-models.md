# 低成本模型参考目录

这页只给自动选模提供证据和建议。先匹配实时目录中的确切型号、路由和思考档位，再使用这里的信息。遇到新模型可根据厂商模型卡、网关元数据或实测评估。`Flash`、`Free`、某个家族名称或路由名都不足以确定价格、速度、并发或图像能力。

## 按角色找候选

| 角色 | 低成本起点 | 必须验证的条件 |
| --- | --- | --- |
| 写作与编辑 | Hy4 flash、Qwen Flash、实测过的轻量路由 | 语种、文风、模板、必要的上下文。可让主代理按要求审一轮 |
| 代码与测试 | DeepSeek V4.1 Flash、MiMo Flash、MiniMax M3.1 Flash、同类代码代理 | 工具调用、可处理的代码范围、测试结果和实际写权限 |
| 图片识别与视觉验收 | Hy4 flash、MiMo Flash、Qwen Flash、MiniMax M3.1 Flash 中支持该类素材的路由 | 在当前接入方式能传递具体输入。区分图片、扫描 PDF、视频和音频。混合路由要覆盖可能用到的上游 |
| 资料检索与任务分类 | Hy4 flash、Qwen Flash、GPT‑6 Luna 或当前目录中的快速轻量档 | 答案可查证、结构化输出符合约定、首答和任务完成耗时合理 |
| 决策与独立复核 | 主代理负责最终决策。复杂问题按需选择具备深度推理能力的模型做独立复核 | 能比较约束、给出证据和反例。日常校验可先用低价候选，必要时再升级 |

## 公开报价参考

2026 年 12 月 1 日 OpenRouter 公共目录的普通按量报价快照，单位为美元／百万 token，输入为未缓存输入。提供商、时段及上下文档可能不同。实际派发使用用户的路由配置、价格和订阅额度。 [公开目录](https://openrouter.ai/api/v1/models)

| 公开型号 | 输入 | 输出 | 参考用途与来源 |
| --- | ---: | ---: | --- |
| DeepSeek V4.1 Flash 1017 | 0.020 | 0.200 | 测试驱动的小型修复、代码检索，具备图像能力。 [模型卡](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1017) · [官方分时价格](https://api-docs.deepseek.com/quick_start/pricing/) |
| Hy4 flash | 0.070 | 0.281 | 文档、摘要、图文提取和批量初查。 [模型卡](https://huggingface.co/tencent/Hy4-flash) |
| MiMo‑V2.6‑Flash | 0.140 | 0.280 | 视觉相关前端、图片和视频初查、局部代码。 [模型卡](https://huggingface.co/XiaomiMiMo/MiMo-V2.6-Flash-RL) |
| MiniMax M3.1 Flash | 0.150 | 0.600 | 代码、工具调用和看图。 [模型卡](https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash) · [官方定价](https://platform.minimax.io/docs/pricing/overview) |
| Qwen3.7 Flash | 0.030 | 0.130 | 短上下文价。可试分类、中文草稿和改写。 [报价分档](https://openrouter.ai/api/v1/models/qwen/qwen3.7-flash/endpoints) |
| Qwen3.8 Flash | 0.150 | 0.470 | 多模态和中文任务候选。 [官方定价](https://www.alibabacloud.com/help/en/model-studio/model-pricing) |
| Step 3.7 Flash | 0.200 | 1.150 | 工具调用和视觉候选。 [报价](https://openrouter.ai/api/v1/models/stepfun/step-3.7-flash/endpoints) |
| Step 5 | 1.000 | 2.700 | 复杂代码和多模态的升级候选。 [报价](https://openrouter.ai/api/v1/models/stepfun/step-5/endpoints) |

速度以同样任务的首答时间、整轮耗时和达标耗时比较。公开评测可用作起点，路由组里的上游、思考档和每次工具等待会影响结果。记录同一任务的实际轮次、token、工具费与耗时，再比较先用 Flash 迭代和一次升级哪种更合适。 [Artificial Analysis](https://artificialanalysis.ai/leaderboards/models)

## 混合路由

一个路由可能在多个上游模型之间分配请求。按实际可派发的路由 ID 选模，并在能核实时记录命中的上游。遇到图片等特殊输入，确认可能命中的上游都支持该输入，或者选择能保证输入能力的专用路由。报价表只对应列出的公开型号，路由的实际扣费和并发上限以当前配置为准。 [Magpie 路由说明](https://github.com/yetone/magpie#routing-groups)
