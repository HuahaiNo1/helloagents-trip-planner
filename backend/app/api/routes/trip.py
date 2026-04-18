"""旅行规划API路由

主题 A（非阻塞）说明 — 阻塞调用链（均在 worker 线程执行，不占用 ASGI 事件循环）：
- ``MultiAgentTripPlanner.plan_trip`` → 各子 ``SimpleAgent.run`` → LLM HTTP → ``MCPTool``/高德子进程
- 上述路径在 CPython 中均为同步阻塞；通过 ``asyncio.to_thread`` 整段放入默认线程池。

主题 B：``plan_trip`` 内景点 / 天气 / 酒店三步默认线程池并行；可用 ``TRIP_SUBAGENTS_PARALLEL=false`` 改完全串行，或用 ``TRIP_MCP_MAX_CONCURRENT=1`` 在并行线程内串行化共享 MCP 的 ``run``（见 ``Settings.trip_*``）。
主题 C：构建规划查询前对三步原文做可配置压缩（见 ``planner_context_compress`` 与 ``Settings.planner_compress_*``）。
"""

import asyncio
import logging
import time
import uuid
from typing import Any

from fastapi import APIRouter, HTTPException

from ...config import get_settings
from ...models.schemas import (
    TripRequest,
    TripPlanResponse,
)
from ...agents.trip_planner_agent import get_trip_planner_agent

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/trip", tags=["旅行规划"])


def _plan_trip_in_worker(agent: Any, request: TripRequest) -> Any:
    """在线程池中执行的同步规划入口（供 ``asyncio.to_thread`` 调用）。"""
    return agent.plan_trip(request)


@router.post(
    "/plan",
    response_model=TripPlanResponse,
    summary="生成旅行计划",
    description="根据用户输入的旅行需求,生成详细的旅行计划"
)
async def plan_trip(request: TripRequest):
    """
    生成旅行计划

    Args:
        request: 旅行请求参数

    Returns:
        旅行计划响应
    """
    request_id = str(uuid.uuid4())
    t0 = time.monotonic()
    settings = get_settings()

    try:
        print(f"\n{'='*60}")
        print(f"📥 收到旅行规划请求 [{request_id}]:")
        print(f"   城市: {request.city}")
        print(f"   日期: {request.start_date} - {request.end_date}")
        print(f"   天数: {request.travel_days}")
        print(f"{'='*60}\n")

        print("🔄 获取多智能体系统实例...")
        agent = get_trip_planner_agent()

        print(f"🚀 开始生成旅行计划（worker 线程）[{request_id}]...")
        timeout = settings.trip_plan_timeout_seconds
        if timeout and timeout > 0:
            trip_plan = await asyncio.wait_for(
                asyncio.to_thread(_plan_trip_in_worker, agent, request),
                timeout=float(timeout),
            )
        else:
            trip_plan = await asyncio.to_thread(_plan_trip_in_worker, agent, request)

        elapsed = time.monotonic() - t0
        logger.info(
            "trip plan ok request_id=%s city=%s elapsed_s=%.2f",
            request_id,
            request.city,
            elapsed,
        )
        print(f"✅ 旅行计划生成成功 [{request_id}] elapsed={elapsed:.2f}s\n")

        return TripPlanResponse(
            success=True,
            message="旅行计划生成成功",
            data=trip_plan
        )

    except asyncio.TimeoutError:
        elapsed = time.monotonic() - t0
        logger.warning(
            "trip plan timeout request_id=%s city=%s elapsed_s=%.2f timeout_s=%s",
            request_id,
            request.city,
            elapsed,
            settings.trip_plan_timeout_seconds,
        )
        print(f"⏱️ 旅行规划超时 [{request_id}] elapsed={elapsed:.2f}s\n")
        raise HTTPException(
            status_code=504,
            detail="生成旅行计划超时，请稍后重试或缩小行程范围。",
        )
    except Exception as e:
        elapsed = time.monotonic() - t0
        logger.exception(
            "trip plan failed request_id=%s city=%s elapsed_s=%.2f err=%s",
            request_id,
            request.city,
            elapsed,
            e,
        )
        print(f"❌ 生成旅行计划失败 [{request_id}]: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"生成旅行计划失败: {str(e)}"
        )


@router.get(
    "/health",
    summary="健康检查",
    description="检查旅行规划服务是否正常"
)
async def health_check():
    """健康检查"""
    try:
        planner = get_trip_planner_agent()

        return {
            "status": "healthy",
            "service": "trip-planner",
            "orchestrator": "MultiAgentTripPlanner",
            "agent_name": planner.planner_agent.name,
            "tools_count": len(planner.attraction_agent.list_tools()),
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"服务不可用: {str(e)}"
        )
