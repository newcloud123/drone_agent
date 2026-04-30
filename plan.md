envir: wsl2(ubuntu22.04)+ue+ros2+px4
想法：通过运行在wsl2上的agent，通过mavsdk python去对ue中的px4进行控制，实现如下功能：
0.在当前目录创建venv虚拟环境，写一个readme.md文件，在虚拟环境中通过lanchin-core以及langraph实现agent，我的api信息如下：1. Base URL：https://api.minimaxi.com/anthropic
模型ID：MiniMax-M2.7  模型名称就是MiniMax-M2.7  apikey:
sk-cp-Rh2lGpsni6rcb6tCi5LK9oIuiedZtZk7np1Vi6q35EbMpnZTFr1KA3dC5Msvu-Pah1XEMnnSE0xWil551K0bGYTEEGLueR3Ja2X1fItKdQx1eg65StRGZ8s

1.解锁，takeoff,land,mission飞行（航点），offboard飞行
2.态势汇报：当前位置（经纬高，电量等无人机可获取的信息）
3.绕某个经纬度坐标进行绕圈飞行，按照一定半径画圆，并且机头对准目标
