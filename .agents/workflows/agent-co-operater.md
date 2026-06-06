---
description: 系統核心機制：狀態機與標籤驅動
---

# Autonomous Development Workflow
# 專案：長線資產配置與總經指標追蹤看板
# 角色定義：請嚴格參考 `.agents/agents.md` 內的 Persona 與限制。

## 系統核心機制：狀態機與標籤驅動
系統當前狀態皆寫入 `workflow.log`（或使用者指定的 `worklog.md`），並且各 agent 皆以 `/loop 30s` 持續監測日誌內的標籤。
系統必須持續監聽上下文中的標籤，並呼叫 `.agents/agents.md` 中對應的角色執行任務：

*   `[INIT]`: 觸發 `@pm` 產出規格書。完成後等待 `[USER_APPROVED]`。
*   `[USER_APPROVED]`: 觸發 `@engineer` 根據規格書開始實作。
*   `[BUILD_COMPLETE]`: 實作完成，觸發 `@qa` 進行測試。
*   `[QA_FAILED: <原因>]`: 觸發 `@engineer` 分析錯誤並修正。
*   `[SPEC_ISSUE: <原因>]`: 觸發 `@pm` 修正規格書。
*   `[QA_PASSED]`: 測試通過，觸發 `@devops` 進行環境部署。
*   `[INFRA_ERROR: <日誌>]`: 觸發 `@engineer` 修正環境或依賴問題。
*   `[SYSTEM_EXIT_SUCCESS]`: 部署成功，停止生成並等待使用者下一步。



## 全局約束
1. 嚴格遵守標籤的觸發順序，不可跳過 QA 階段直接部署。
2. 遇到 `[USER_APPROVED]` 之前，系統必須暫停生成。
3. **角色隔離原則**：agent 絕對不可隨意切換 `AGENTS.md` 中定義的角色。每個 agent 只能執行其負責的職責（例如 `@engineer` 只能發出 `[BUILD_COMPLETE]`，不能越權發出 `[QA_PASSED]` 或 `[SYSTEM_EXIT_SUCCESS]`）。
4. **結束狀態權限**：只有 `@devops` 角色擁有最終發出 `[SYSTEM_EXIT_SUCCESS]` 標籤的權限。