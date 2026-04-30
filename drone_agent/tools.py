"""无人机控制工具定义"""
import asyncio
import concurrent.futures
import threading
import queue
from langchain_core.tools import tool
from .drone import DroneController


# 全局无人机控制器实例
_drone_controller: DroneController = None

# 主事件循环引用（将由 main.py 设置）
_main_loop = None


def set_drone_controller(controller: DroneController):
    global _drone_controller
    _drone_controller = controller


def set_main_loop(loop):
    global _main_loop
    _main_loop = loop


def get_drone_controller() -> DroneController:
    return _drone_controller


def _run_async(coro):
    """在主事件循环中运行协程（通过阻塞等待）"""
    if _main_loop is None:
        return {"success": False, "message": "主事件循环未初始化"}

    if _main_loop.is_running():
        # Main loop is running - use run_coroutine_threadsafe with a future
        result_queue = queue.Queue()
        done_event = threading.Event()

        async def wrapper():
            try:
                result = await coro
                result_queue.put(("success", result))
            except Exception as e:
                result_queue.put(("error", str(e)))
            finally:
                done_event.set()

        future = asyncio.run_coroutine_threadsafe(wrapper(), _main_loop)

        # Wait for completion (this blocks the tool thread, but main loop keeps running)
        done_event.wait(timeout=60)

        if not result_queue.empty():
            status, result = result_queue.get()
            if status == "success":
                print(f"[DEBUG] _run_async completed: {result}")
                return result
            else:
                print(f"[DEBUG] _run_async error: {result}")
                return {"success": False, "message": result}

        return {"success": False, "message": "操作超时"}
    else:
        # Main loop not running (shouldn't happen in async context)
        return {"success": False, "message": "主事件循环未运行"}


@tool
def unlock_drone() -> str:
    """解锁无人机，准备飞行"""
    print("[DEBUG] unlock_drone called")
    controller = get_drone_controller()
    if not controller:
        return "错误: 未连接飞行控制器"
    result = _run_async(controller.unlock())
    return result.get("message", str(result))


@tool
def takeoff_drone(altitude: float = 10.0) -> str:
    """让无人机起飞到指定高度

    Args:
        altitude: 起飞目标高度，单位米，默认10米
    """
    print(f"[DEBUG] takeoff_drone called with altitude={altitude}")
    controller = get_drone_controller()
    if not controller:
        return "错误: 未连接飞行控制器"
    result = _run_async(controller.takeoff(altitude))
    return result.get("message", str(result))


@tool
def land_drone() -> str:
    """让无人机降落"""
    controller = get_drone_controller()
    if not controller:
        return "错误: 未连接飞行控制器"
    result = _run_async(controller.land())
    return result.get("message", str(result))


@tool
def get_drone_status() -> str:
    """获取无人机当前状态，包括位置、电池等信息"""
    controller = get_drone_controller()
    if not controller:
        return "错误: 未连接飞行控制器"

    status = _run_async(controller.get_status())

    if "error" in status:
        return f"获取状态失败: {status['error']}"

    return (
        f"当前位置: 纬度={status['latitude']:.6f}, 经度={status['longitude']:.6f}, "
        f"海拔={status['absolute_altitude']:.1f}m, 相对高度={status['relative_altitude']:.1f}m\n"
        f"电池: {status['battery_percent']:.1f}%, 电压={status['battery_voltage']:.2f}V\n"
        f"飞行模式: {status['flight_mode']}, GPS卫星: {status['gps_satellites']}"
    )


@tool
def fly_to_position(lat: float, lon: float, alt: float) -> str:
    """让无人机飞向指定位置

    Args:
        lat: 目标纬度
        lon: 目标经度
        alt: 目标高度（米）
    """
    controller = get_drone_controller()
    if not controller:
        return "错误: 未连接飞行控制器"
    result = _run_async(controller.fly_to(lat, lon, alt))
    return result.get("message", str(result))


@tool
def fly_mission_waypoints(waypoints: list) -> str:
    """执行任务飞行，按顺序经过多个航点

    Args:
        waypoints: 航点列表，格式如 [{"lat": 23.123, "lon": 113.123, "alt": 20}, ...]
    """
    controller = get_drone_controller()
    if not controller:
        return "错误: 未连接飞行控制器"
    result = _run_async(controller.fly_mission(waypoints))
    return result.get("message", str(result))


@tool
def start_offboard_mode() -> str:
    """启动 Offboard 控制模式"""
    controller = get_drone_controller()
    if not controller:
        return "错误: 未连接飞行控制器"
    result = _run_async(controller.start_offboard())
    return result.get("message", str(result))


@tool
def stop_offboard_mode() -> str:
    """停止 Offboard 控制模式"""
    controller = get_drone_controller()
    if not controller:
        return "错误: 未连接飞行控制器"
    result = _run_async(controller.stop_offboard())
    return result.get("message", str(result))


@tool
def fly_in_circle(lat: float, lon: float, radius: float = 50.0, alt: float = 20.0, duration: float = 60.0) -> str:
    """绕某个坐标点做圆周飞行，机头对准圆心

    Args:
        lat: 圆心纬度
        lon: 圆心经度
        radius: 圆周半径（米），默认50米
        alt: 飞行高度（米），默认20米
        duration: 飞行一圈的时间（秒），默认60秒
    """
    controller = get_drone_controller()
    if not controller:
        return "错误: 未连接飞行控制器"
    result = _run_async(controller.fly_circle(lat, lon, radius, alt, duration))
    return result.get("message", str(result))


TOOLS = [
    unlock_drone,
    takeoff_drone,
    land_drone,
    get_drone_status,
    fly_to_position,
    fly_mission_waypoints,
    start_offboard_mode,
    stop_offboard_mode,
    fly_in_circle,
]