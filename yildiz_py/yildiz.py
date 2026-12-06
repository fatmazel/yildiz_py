#!/usr/bin/env python3
"""Turtlesim kaplumbağasıyla 5 köşeli yıldız çizen ROS 2 düğümü.

Akış:
  1. go_to_goal ile (3.0, 3.0) noktasına git
  2. Yönü 0° yap
  3. (Bonus) /clear servisini çağırarak ekranı temizle
  4. 5 kez: `kenar` birim ileri git, 144° sola dön
"""
import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty


def aci_normalize(aci):
    """Açıyı [-pi, pi] aralığına getirir."""
    return math.atan2(math.sin(aci), math.cos(aci))


def sinirla(deger, en_kucuk, en_buyuk):
    return max(en_kucuk, min(en_buyuk, deger))


class YildizCizici(Node):

    def __init__(self):
        super().__init__('yildiz_cizici')

        # Parametre: kenar uzunluğu (varsayılan 4.0)
        self.declare_parameter('kenar', 4.0)
        self.kenar = float(self.get_parameter('kenar').value)

        self.hedef_x = 3.0
        self.hedef_y = 3.0
        self.donus_acisi = math.radians(144.0)

        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.create_subscription(Pose, '/turtle1/pose', self.pose_cb, 10)
        self.clear_client = self.create_client(Empty, '/clear')

        self.pose = None
        self.durum = 'HEDEFE_GIT'
        self.ciziln_kenar = 0
        self.baslangic = None
        self.hedef_aci = 0.0
        self.clear_future = None
        self.bitti = False

        self.create_timer(0.02, self.dongu)  # 50 Hz kontrol döngüsü
        self.get_logger().info(
            f'Yıldız çizici başladı, kenar = {self.kenar:.2f}')

    def pose_cb(self, msg):
        self.pose = msg

    # ---------- Yardımcı hareketler ----------

    def hedefe_git(self, cmd):
        """go_to_goal: (hedef_x, hedef_y) noktasına oransal kontrolle gider."""
        dx = self.hedef_x - self.pose.x
        dy = self.hedef_y - self.pose.y
        mesafe = math.hypot(dx, dy)
        if mesafe < 0.02:
            return True
        aci_hata = aci_normalize(math.atan2(dy, dx) - self.pose.theta)
        cmd.angular.z = sinirla(4.0 * aci_hata, -3.0, 3.0)
        # Hedefe dönük değilken yavaşla, tersse ilerleme
        cmd.linear.x = min(1.5 * mesafe, 2.0) * max(0.0, math.cos(aci_hata))
        return False

    def aciya_don(self, cmd, hedef):
        """Kaplumbağayı yerinde `hedef` açısına döndürür."""
        hata = aci_normalize(hedef - self.pose.theta)
        if abs(hata) < 0.003:
            return True
        cmd.angular.z = sinirla(4.0 * hata, -2.0, 2.0)
        return False

    def ileri_git(self, cmd):
        """Başlangıç noktasından `kenar` kadar düz ilerler."""
        gidilen = math.hypot(self.pose.x - self.baslangic[0],
                             self.pose.y - self.baslangic[1])
        kalan = self.kenar - gidilen
        if kalan < 0.005:
            return True
        cmd.linear.x = sinirla(2.0 * kalan, 0.05, 2.0)
        # Yönü sabit tut (sapmayı düzelt)
        cmd.angular.z = 4.0 * aci_normalize(self.hedef_aci - self.pose.theta)
        return False

    # ---------- Durum makinesi ----------

    def dongu(self):
        if self.pose is None or self.bitti:
            return
        cmd = Twist()

        if self.durum == 'HEDEFE_GIT':
            if self.hedefe_git(cmd):
                self.get_logger().info('(3.0, 3.0) noktasına ulaşıldı')
                self.durum = 'YONU_SIFIRLA'

        elif self.durum == 'YONU_SIFIRLA':
            if self.aciya_don(cmd, 0.0):
                self.get_logger().info('Yön 0° yapıldı')
                self.durum = 'TEMIZLE'

        elif self.durum == 'TEMIZLE':
            # Bonus: çizime başlamadan önce /clear
            if self.clear_client.service_is_ready():
                self.clear_future = self.clear_client.call_async(
                    Empty.Request())
                self.durum = 'TEMIZLE_BEKLE'
            else:
                self.get_logger().info(
                    '/clear servisi bekleniyor...', throttle_duration_sec=1.0)

        elif self.durum == 'TEMIZLE_BEKLE':
            if self.clear_future.done():
                self.get_logger().info('Ekran temizlendi, çizim başlıyor')
                self.hedef_aci = 0.0
                self.baslangic = (self.pose.x, self.pose.y)
                self.durum = 'ILERI'

        elif self.durum == 'ILERI':
            if self.ileri_git(cmd):
                self.ciziln_kenar += 1
                self.hedef_aci = aci_normalize(
                    self.hedef_aci + self.donus_acisi)
                self.durum = 'DON'

        elif self.durum == 'DON':
            if self.aciya_don(cmd, self.hedef_aci):
                if self.ciziln_kenar >= 5:
                    self.get_logger().info('Yıldız tamamlandı!')
                    self.bitti = True
                else:
                    self.baslangic = (self.pose.x, self.pose.y)
                    self.durum = 'ILERI'

        self.cmd_pub.publish(cmd)


def main(args=None):
    rclpy.init(args=args)
    dugum = YildizCizici()
    try:
        while rclpy.ok() and not dugum.bitti:
            rclpy.spin_once(dugum, timeout_sec=0.1)
        dugum.cmd_pub.publish(Twist())  # kaplumbağayı durdur
    except KeyboardInterrupt:
        pass
    finally:
        dugum.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
