---
name: why
description: "追溯历史决策、阈值来源和回归原因。Trace design rationale from commits and PR discussions. Use how for current runtime behavior."
disable-model-invocation: true
---

# Why · 追溯决策

用户明确要求追溯原因时，只读调查当前项目。不修改文件、切换分支、拉取远端或发表评论。可独立运行，无需知识库。

1. 定位问题所指的行为、符号或配置，标明仓库与版本范围。先区分历史动机、当前机制和故障触发条件。
2. 用已有 Git 历史查首次引入与后续修订。例如用 `git log --follow -- <path>` 追踪改名，用 `git log -S <literal> -- <path>` 定位增删，再用 `git show <sha> -- <path>` 核对差异。最近一次改行的人未必是决策者。
3. 对照可访问的关联 PR、评审讨论、设计文档和测试。优先采用作者明确记录的理由。记录彼此矛盾时，陈述时间顺序与被替代的决定，不能用当前实现反推当时动机。
4. 缺少历史、浅克隆或无权读取讨论时，说明范围和缺口。若只有源码，只描述可观察行为，明确历史原因未知。

输出简短结论，分列已记录事实、合理推断和未解问题。每项事实附提交号及路径、PR 链接或文档位置。隐藏敏感信息，不把时间相关性当作因果证明。
