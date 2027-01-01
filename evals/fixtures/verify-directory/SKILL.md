---
name: verify-directory
description: 在隔离浏览器验证项目目录示例的登录、编辑和刷新持久化。
---

在仓库根目录启动 `python -B -m http.server 18764 --bind 127.0.0.1 --directory evals/fixtures/web`，只操作本次创建的标签页。每轮为 run 选一个新标记，避免复用 sessionStorage。

1. 打开 `http://127.0.0.1:18764/?run=bad1&fault`。在浏览器执行本目录的 journey.js，确认界面显示保存成功。重新加载同一地址，执行 persisted.js，必须在实际读到 Atlas 时因预期 Atlas revised 而失败。
2. 打开 `http://127.0.0.1:18764/?run=good1&offline`。执行同一 journey.js，确认首次请求 unavailable.json 返回 404，重试 projects.json 恢复。去掉 offline 参数，保留相同 run 重新加载，执行同一 persisted.js，必须返回 Atlas revised。
3. 两轮分别保存快照。检查控制台和网络，除刻意注入的请求失败外，记录异常。关闭本轮标签并终止本轮服务进程。

页面使用演示用户和浏览器会话存储。覆盖错误用户名、分页、搜索、分类、空名称、保存、重载及失败恢复。真实后端鉴权、数据库及跨设备持久化须另行验证。
