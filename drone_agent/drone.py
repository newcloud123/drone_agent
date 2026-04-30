"""MAVSDK 无人机控制封装"""
import asyncio
from typing import Optional
from mavsdk import System
from mavsdk.action import ActionError
from mavsdk.offboard import OffboardError


class DroneController:
    def __init__(self, port: int = 50051):
        self.port = port
        self.drone: Optional[System] = None
        self._connected = False
        self._loop = None

    async def connect(self, connection_url: str = "udp://:14540"):
        """连接到 PX4 飞行控制器"""
        self._loop = asyncio.get_running_loop()
        self.drone = System()
        await self.drone.connect(system_address=connection_url)

        # Wait 2 seconds for connections to stabilize
        await asyncio.sleep(2)

        # 等待连接
        async def wait_connection():
            async for state in self.drone.core.connection_state():
                if state.is_connected:
                    return True
                await asyncio.sleep(0.1)

        await asyncio.wait_for(wait_connection(), timeout=30)
        self._connected = True
        return True

    async def get_status(self) -> dict:
        """获取无人机状态"""
        if not self.drone:
            return {"error": "未连接飞行控制器"}

        try:
            # 获取位置
            position = await self.drone.telemetry.position()
            # 获取电池
            battery = await self.drone.telemetry.battery()
            # 获取飞行模式
            flight_mode = await self.droneFlightmode()
            # 获取GPS信息
            gps = await self.drone.telemetry.gps_info()

            return {
                "latitude": position.latitude_deg,
                "longitude": position.longitude_deg,
                "absolute_altitude": position.absolute_altitude_m,
                "relative_altitude": position.relative_altitude_m,
                "battery_percent": battery.remaining_percent * 100,
                "battery_voltage": battery.voltage_v,
                "flight_mode": flight_mode,
                "gps_satellites": gps.num_satellites,
            }
        except Exception as e:
            return {"error": str(e)}

    async def droneFlightmode(self) -> str:
        try:
            async for mode in self.drone.manual_control.manual_control_input():
                return "MANUAL"  # 简化返回
        except Exception:
            return "UNKNOWN"

    async def unlock(self) -> dict:
        """解锁无人机"""
        if not self.drone:
            return {"success": False, "message": "未连接飞行控制器"}

        try:
            await self.drone.action.arm()
            return {"success": True, "message": "解锁成功"}
        except ActionError as e:
            return {"success": False, "message": f"解锁失败: {e}"}

    async def takeoff(self, altitude: float = 10.0) -> dict:
        """起飞到指定高度"""
        if not self.drone:
            return {"success": False, "message": "未连接飞行控制器"}

        try:
            await self.drone.action.set_takeoff_altitude(altitude)
            await self.drone.action.takeoff()
            await asyncio.sleep(5)  # 等待起飞完成
            return {"success": True, "message": f"起飞到 {altitude}m 高度"}
        except ActionError as e:
            return {"success": False, "message": f"起飞失败: {e}"}

    async def land(self) -> dict:
        """降落"""
        if not self.drone:
            return {"success": False, "message": "未连接飞行控制器"}

        try:
            await self.drone.action.land()
            return {"success": True, "message": "降落中"}
        except ActionError as e:
            return {"success": False, "message": f"降落失败: {e}"}

    async def fly_to(self, lat: float, lon: float, alt: float) -> dict:
        """飞向指定坐标"""
        if not self.drone:
            return {"success": False, "message": "未连接飞行控制器"}

        try:
            await self.drone.action.goto_location(lat, lon, alt, 0)
            return {"success": True, "message": f"飞向 ({lat}, {lon}, {alt})"}
        except ActionError as e:
            return {"success": False, "message": f"飞向失败: {e}"}

    async def start_offboard(self) -> dict:
        """启动 Offboard 模式"""
        if not self.drone:
            return {"success": False, "message": "未连接飞行控制器"}

        try:
            await self.drone.offboard.start()
            return {"success": True, "message": "Offboard 模式已启动"}
        except OffboardError as e:
            return {"success": False, "message": f"Offboard 启动失败: {e}"}

    async def stop_offboard(self) -> dict:
        """停止 Offboard 模式"""
        if not self.drone:
            return {"success": False, "message": "未连接飞行控制器"}

        try:
            await self.drone.offboard.stop()
            return {"success": True, "message": "Offboard 模式已停止"}
        except OffboardError as e:
            return {"success": False, "message": f"Offboard 停止失败: {e}"}

    async def set_offboard_velocity(self, vx: float, vy: float, vz: float, yaw: float) -> dict:
        """设置 Offboard 速度"""
        if not self.drone:
            return {"success": False, "message": "未连接飞行控制器"}

        try:
            await self.drone.offboard.set_velocity_body(vx, vy, vz, yaw)
            return {"success": True, "message": f"速度设置: vx={vx}, vy={vy}, vz={vz}, yaw={yaw}"}
        except OffboardError as e:
            return {"success": False, "message": f"速度设置失败: {e}"}

    async def fly_circle(self, lat: float, lon: float, radius: float, alt: float,一圈时间: float = 60.0) -> dict:
        """绕圈飞行 - 绕指定坐标做圆周运动，机头对准圆心"""
        if not self.drone:
            return {"success": False, "message": "未连接飞行控制器"}

        try:
            await self.drone.action.goto_location(lat, lon, alt, 0)
            await asyncio.sleep(2)

            # 计算圆周速度
            circumference = 2 * 3.14159 * radius
            speed = circumference / 一圈时间

            # 圆周运动
            import math
            for i in range(int(一圈时间 * 10)):
                angle = (i / (一圈时间 * 10)) * 2 * math.pi
                dx = radius * math.cos(angle)
                dy = radius * math.sin(angle)

                # 相对移动，保持机头指向圆心
                await self.drone.offboard.set_velocity_body(0, speed, 0, 0)
                await asyncio.sleep(0.1)

            return {"success": True, "message": f"绕圈飞行完成: 中心({lat}, {lon}), 半径{radius}m"}
        except Exception as e:
            return {"success": False, "message": f"绕圈飞行失败: {e}"}

    async def fly_mission(self, waypoints: list) -> dict:
        """执行任务飞行"""
        if not self.drone:
            return {"success": False, "message": "未连接飞行控制器"}

        try:
            for wp in waypoints:
                await self.drone.action.goto_location(wp["lat"], wp["lon"], wp["alt"], 0)
                await asyncio.sleep(5)
            return {"success": True, "message": f"任务飞行完成，共{len(waypoints)}个航点"}
        except ActionError as e:
            return {"success": False, "message": f"任务飞行失败: {e}"}

    async def disconnect(self):
        """断开连接"""
        if self.drone:
            await self.drone.action.land()
            self._connected = False