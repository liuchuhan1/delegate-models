# delegate-models

Antigravity 的多模型分工技能。当前会话的模型负责拆任务和最终验收，子代理并行处理代码、测试、写作、图片识别和独立复核。常规任务可以先交给符合要求的低成本模型，通过测试或明确反馈迭代，必要时再升级。

技能从当前运行环境读取可用模型或档位，用实时能力、成本和并发空位安排任务。[低成本模型目录](delegate-models/references/budget-models.md)提供参考。混合路由按一个可派发选项处理，已知共享上游配额的路由共用并发池。

## 安装

1. 从 GitHub 的 Releases 下载 `delegate-models-v1.0.0.zip` 并解压。也可以用 **Code → Download ZIP** 获取源码。
2. 找到解压后**内层**的 `delegate-models` 文件夹，里面直接有 `SKILL.md`、`references/` 和 `scripts/`，将这个文件夹复制到下列位置之一。

| 安装范围 | `delegate-models` 的目标位置 |
| --- | --- |
| 当前用户，Windows | `%USERPROFILE%\.gemini\config\skills\delegate-models` |
| 当前用户，macOS / Linux | `~/.gemini/config/skills/delegate-models` |
| 单个项目 | `<项目根目录>/.agents/skills/delegate-models` |

在 Antigravity 中开启新会话，或在 CLI 中用 `/skills reload` 刷新技能。Python 3 可用于运行并发排班脚本。脚本只使用标准库。没有 Python 时，主代理按相同约束手动排班。 [Antigravity 技能安装文档](https://antigravity.google/docs/skills)

## 用法

### 普通子代理

```text
/delegate-models 完成登录页改动、补测试并更新使用说明
```

主代理按实际需要提出选模题，例如「请选择本次任务中负责图片识别的模型」。支持原生多选的环境会显示聊天内多选框。普通子代理工具如果只开放模型档位，选择框也只展示这些档位。

### 原生 Swarm

```text
/swarm 使用 delegate-models，限时 30 秒，完成登录表单改动，补测试并检查界面
```

用 `/swarm` 启动当前会话的原生 Swarm，技能读取 Swarm 的实时模型目录、选择具体模型并安排 worker。也可以把「限时 30 秒」换成「自动选模」，按建议直接派发。原生 Swarm 需要从 Antigravity 输入框启动。 [Swarm 文档](https://antigravity.google/docs/swarm#start-a-swarm)

### 超时和迟到选择

限时模式依赖宿主的后台选择与定时通知能力。能力可用时，后台代理等候原生选择，主代理到期按已展示的默认方案开始派发。后来提交的选择优先用于本项目同角色、尚未派发的任务。已在运行的任务继续执行。原生选择框没有倒计时或自动提交接口，实际唤醒可能有延迟。若后台问题无法展示，技能使用聊天编号和会话定时器承接选择。 [运行说明](delegate-models/references/runtime.md)

## 并发和成本

- 先按输入类型、工具能力和预算过滤候选，给只能由少数模型处理的任务优先留出名额。
- 在同档合格候选之间平衡并发池占用，再比较预计达标成本。已运行的任务占用名额，池满后等待或切换到允许的候选。并发上限未知时，从每池一个试跑名额开始。
- 可验收的小任务建议先产出一轮，再按失败证据最多修订两轮。根据结果、耗时和预算决定是否升级，由主代理做最终验收。

## 文件

| 文件 | 用途 |
| --- | --- |
| [SKILL.md](delegate-models/SKILL.md) | 角色选择、调度与验收规则 |
| [budget-models.md](delegate-models/references/budget-models.md) | 低成本模型角色建议与公开报价快照 |
| [runtime.md](delegate-models/references/runtime.md) | 多选、定时回退和排班 JSON 样例 |
| [plan_dispatch.py](delegate-models/scripts/plan_dispatch.py) | 根据合格候选和并发限制计算本批安排及队列 |

把运行说明中的排班 JSON 保存为 `plan.json`，可从仓库根目录运行：

```console
python delegate-models/scripts/plan_dispatch.py plan.json
```

脚本输出分配、等待项和并发池占用。模型目录读取、派发和验收由当前宿主里的主代理完成。
