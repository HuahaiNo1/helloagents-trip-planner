# Chapter13 智能旅行助手阅读清单（面试可复述版）

> 项目路径：`chapter13/helloagents-trip-planner`  
> 目标：30~45 分钟内走完一遍主链路，能讲清「架构、技术栈、调用流程、改进点」。

---

## 使用方式

- 按顺序阅读每个文件。  
- 每个文件只回答后面的 **3 个问题**（写成你自己的话）。  
- 全部完成后，你会得到一份可直接用于面试表达的项目理解稿。

---

## 1) 项目总览与运行入口（先搭框架）

### 1. `README.md`
**你要看什么**
- 项目功能、技术栈、API 列表、运行步骤。  

**3 个问题**
1. 这个项目的核心价值是什么？（一句话）  
2. 前后端分别负责什么？  
3. 项目里的 Agent 与 MCP 分别解决哪一类问题？

### 2. `backend/run.py`
**你要看什么**
- 后端启动方式（uvicorn + app 入口）。

**3 个问题**
1. 后端是如何启动 FastAPI 的？  
2. host/port/reload/log_level 从哪里来？  
3. 为什么启动脚本要和 app 主文件分开？

### 3. `frontend/src/main.ts`
**你要看什么**
- 前端应用入口与路由（Home / Result）。

**3 个问题**
1. 前端页面路由有哪些？  
2. `App.vue` 和两个 `views` 的职责怎么分？  
3. 为什么这里要全局注册 Ant Design Vue？

---

## 2) 后端主链路（最关键）

### 4. `backend/app/api/main.py`
**你要看什么**
- FastAPI app 创建、CORS、中间件、路由挂载、startup/shutdown。  

**3 个问题**
1. 这个文件如何把 `trip/map/poi` 路由拼成完整 API？  
2. CORS 为什么要在这里统一配置？  
3. startup 时为什么要先 `validate_config()`？

### 5. `backend/app/config.py`
**你要看什么**
- 环境变量加载、`Settings`、配置校验、调试打印。  

**3 个问题**
1. 哪些配置是必须的，哪些是可选的？  
2. 为什么同时兼容 `LLM_API_KEY` 和 `OPENAI_API_KEY`？  
3. `pydantic-settings` 在这个项目里带来了什么好处？

### 6. `backend/app/api/routes/trip.py`
**你要看什么**
- `POST /api/trip/plan` 的请求进入点。  

**3 个问题**
1. 这个接口的输入模型和输出模型是什么？  
2. 请求是如何交给 Agent 系统处理的？  
3. 异常时返回给前端的行为是什么？

### 7. `backend/app/agents/trip_planner_agent.py`（重中之重）
**你要看什么**
- 多 Agent 初始化、共享 MCPTool、`plan_trip` 执行流程、响应解析与 fallback。  

**3 个问题**
1. 为什么要拆成 4 个 Agent，而不是 1 个大 Agent？  
2. `plan_trip` 的 4 个步骤各自产出什么中间结果？  
3. 当 LLM 输出 JSON 不规范时，系统怎么兜底？

### 8. `backend/app/models/schemas.py`
**你要看什么**
- 请求/响应 Pydantic 模型：`TripRequest`、`TripPlan`、`DayPlan`、`WeatherInfo`、`Budget`。  

**3 个问题**
1. 为什么要为前后端定义同构的数据结构？  
2. `WeatherInfo` 的温度校验器解决了什么实际问题？  
3. 模型校验失败会暴露哪类问题（prompt、解析、数据源）？

---

## 3) 服务层与工具接入（MCP + 外部 API）

### 9. `backend/app/services/llm_service.py`
**你要看什么**
- `HelloAgentsLLM` 单例创建与复用。  

**3 个问题**
1. 为什么做成单例？  
2. LLM 配置是显式传参还是环境变量自动读取？  
3. 这个文件在分层架构里的位置是什么？

### 10. `backend/app/services/amap_service.py`
**你要看什么**
- `MCPTool` 初始化、`search_poi/get_weather/plan_route/get_poi_detail`。  

**3 个问题**
1. MCP 在这里怎么被封装成业务服务？  
2. 为什么 `auto_expand=True` 对 Agent 体验有帮助？  
3. 文件中的 `TODO`（返回空列表/空字典）说明了什么工程状态？

### 11. `backend/app/services/unsplash_service.py`
**你要看什么**
- 图片检索服务，给景点补图。  

**3 个问题**
1. 这个服务属于核心链路还是体验增强链路？  
2. 失败时为什么返回空而不是直接抛错？  
3. 如果图片 API 限流，前端应该怎么退化？

### 12. `backend/app/api/routes/map.py` + `backend/app/api/routes/poi.py`
**你要看什么**
- 地图相关 API、POI 详情/图片 API。  

**3 个问题**
1. 为什么既有 Agent 自动调工具，又保留独立地图 API？  
2. 哪些接口更适合前端直接调，哪些更适合只给 Agent 用？  
3. `health` 接口在部署运维中有什么价值？

---

## 4) 前端主流程（从输入到展示）

### 13. `frontend/src/services/api.ts`
**你要看什么**
- Axios 实例、拦截器、`generateTripPlan()`。  

**3 个问题**
1. 为什么要统一封装 `apiClient`？  
2. 120 秒超时是为了解决什么？  
3. 错误信息是如何“翻译”给 UI 层的？

### 14. `frontend/src/types/index.ts`
**你要看什么**
- 与后端 schema 对齐的 TS 类型。  

**3 个问题**
1. 这里的类型是否与后端 Pydantic 字段一致？  
2. 若字段不一致会出现什么问题？  
3. 类型约束如何提升迭代安全性？

### 15. `frontend/src/views/Home.vue`
**你要看什么**
- 表单、日期联动计算天数、提交请求、加载进度、跳转结果页。  

**3 个问题**
1. 表单数据是如何转换成后端需要的格式的？  
2. 为什么结果先存 `sessionStorage` 再跳页？  
3. 这个页面体现了哪些“用户体验优化”？

### 16. `frontend/src/views/Result.vue`
**你要看什么**
- 行程展示、编辑、地图渲染、导出图片/PDF。  

**3 个问题**
1. 地图标点和路线是如何从 `TripPlan` 中生成的？  
2. 编辑模式改动如何持久化？  
3. 导出功能（html2canvas + jsPDF）有哪些易踩坑？

---

## 5) 技术栈复盘（读完后 10 分钟总结）

请你用自己的话写一页总结，至少覆盖：

1. **架构**：前后端分离 + 后端多 Agent 编排 + MCP 工具接入。  
2. **主链路**：`Home.vue` -> `/api/trip/plan` -> `MultiAgentTripPlanner` -> `Result.vue`。  
3. **技术栈与角色**：FastAPI、HelloAgents、MCPTool、Pydantic、Vue3、Axios、高德 JS API。  
4. **鲁棒性设计**：配置校验、结构化 schema、JSON 解析兜底、fallback 行程。  
5. **可改进点**：服务层 TODO、健康检查细节、工具调用稳健性。

---

## 6) 面试速答模板（可直接练）

- **一句话介绍项目**：这是一个基于 HelloAgents 的多智能体旅行规划系统，后端通过 MCP 接高德地图能力，前端提供可视化和可编辑行程。  
- **最有价值的技术点**：把外部地图能力协议化为工具，交给 Agent 按任务自动调用。  
- **你做/能做的改进**：补齐 `amap_service` 的结果解析，把空返回改成结构化数据并加失败重试与日志打点。

---

## 7) 建议阅读时长

- 全量阅读：45~70 分钟。  
- 面试冲刺版：优先看第 6、7、8、10、13、15、16 项（约 30 分钟）。

---

*适配目标：Agent 开发实习岗（初学者深度）*
