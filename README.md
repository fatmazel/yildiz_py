# yildiz_py — Kaplumbağayla Yıldız Çizme

Turtlesim kaplumbağasını önce `go_to_goal` ile **(3.0, 3.0)** noktasına götürüp yönünü **0°** yapan, ardından **5 kez `kenar` birim ileri + 144° sola dönüş** ile 5 köşeli yıldız çizen ROS 2 (Python) paketi.

- Kenar uzunluğu `kenar` parametresiyle ayarlanır (varsayılan **4.0**).
- **Bonus:** Çizime başlamadan önce `/clear` servisi çağrılır.

## Bağımlılıklar

`rclpy`, `geometry_msgs`, `turtlesim`, `std_srvs` (bonus `/clear` servisi için)

## Paketin oluşturulması

```bash
cd ~/ros2_ws/src
ros2 pkg create --build-type ament_python yildiz_py \
  --dependencies rclpy geometry_msgs turtlesim std_srvs \
  --node-name yildiz
```

## Derleme

```bash
cd ~/ros2_ws
colcon build --packages-select yildiz_py
source install/setup.bash
```

## Çalıştırma

1. terminal:

```bash
ros2 run turtlesim turtlesim_node
```

2. terminal:

```bash
source ~/ros2_ws/install/setup.bash
ros2 run yildiz_py yildiz
```

Farklı kenar uzunluğuyla:

```bash
ros2 run yildiz_py yildiz --ros-args -p kenar:=3.0
```

## Ekran görüntüsü

![Turtlesim yıldız](turtlesim_yildiz.png)
