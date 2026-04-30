"""Drone Agent 主入口"""
import asyncio

from drone_agent.drone import DroneController
from drone_agent.agent import create_drone_agent, run_agent_async
from drone_agent.tools import set_drone_controller, set_main_loop


async def main():
    # 创建无人机控制器并连接
    controller = DroneController()

    print("正在连接到 PX4 飞行控制器...")
    try:
        await controller.connect("udp://:14540")
        print("连接成功!")
    except Exception as e:
        print(f"连接失败: {e}")
        print("将以模拟模式运行...")
        # 不退出，继续运行agent

    # 设置全局控制器和主事件循环
    set_drone_controller(controller)
    set_main_loop(asyncio.get_running_loop())

    # 创建 Agent
    agent = create_drone_agent()

    print("\n=== 无人机控制智能体 ===")
    print("输入指令控制无人机，输入 'quit' 退出\n")

    while True:
        try:
            user_input = input("> ")
            if user_input.lower() in ["quit", "exit", "q"]:
                break

            if not user_input.strip():
                continue

            # 运行 Agent
            response = await run_agent_async(agent, user_input)
            print(f"\n{response}\n")

        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"错误: {e}")

    # 断开连接
    print("\n正在断开连接...")
    await controller.disconnect()
    print("已退出")


if __name__ == "__main__":
    asyncio.run(main())