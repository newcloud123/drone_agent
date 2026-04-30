"""LangGraph Agent 定义"""
import asyncio
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage
from .tools import TOOLS

# API 配置
API_KEY = "sk-cp-Rh2lGpsni6rcb6tCi5LK9oIuiedZtZk7np1Vi6q35EbMpnZTFr1KA3dC5Msvu-Pah1XEMnnSE0xWil551K0bGYTEEGLueR3Ja2X1fItKdQx1eg65StRGZ8s"
BASE_URL = "https://api.minimaxi.com/v1"
MODEL = "MiniMax-M2.7"

# 系统提示词
SYSTEM_PROMPT = """你是一个无人机控制智能体，可以通过 MAVSDK 控制 PX4 飞行控制器。

你具有以下能力：
1. 解锁、起飞、降落无人机
2. 执行任务飞行（多个航点）
3. 启动和停止 Offboard 控制模式
4. 获取无人机状态（位置、电池等）
5. 绕某个坐标点做圆周飞行，机头对准圆心

所有操作都是异步的，请等待操作完成后再响应用户。

当用户要求绕圈飞行时，使用 fly_in_circle 工具绕指定坐标飞行。

回答请简洁明了。"""


def create_drone_agent():
    """创建无人机控制 Agent"""
    llm = ChatOpenAI(
        api_key=API_KEY,
        base_url=BASE_URL,
        model=MODEL,
    )

    agent = create_react_agent(llm, TOOLS, state_modifier=SYSTEM_PROMPT)
    return agent


async def run_agent_async(agent, user_message: str) -> str:
    """异步运行 Agent 处理用户消息"""
    print(f"[DEBUG] run_agent called with: {user_message}")
    try:
        response = await agent.ainvoke(
            {"messages": [HumanMessage(content=user_message)]},
            config={"recursion_limit": 100},
        )
        print(f"[DEBUG] agent.ainvoke completed, response keys: {response.keys()}")
    except Exception as e:
        print(f"[DEBUG] agent.ainvoke error: {e}")
        import traceback
        traceback.print_exc()
        raise

    if response.get("messages"):
        last_message = response["messages"][-1]
        if hasattr(last_message, "content"):
            return last_message.content
    return str(response)