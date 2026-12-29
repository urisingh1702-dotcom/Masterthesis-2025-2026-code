import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray
from geometry_msgs.msg import Twist
from geometry_msgs.msg import WrenchStamped
import math
import time


class AdmittanceController(Node):
    def __init__(self):
        super().__init__('admittance_controller')


        self.declare_parameters(
            namespace='',
            parameters=[
                ('dt', 0.01),

                ('M', 50.0),
                ('B', 30.0),
                ('I', 50.0),
                ('B_I', 30.0),

                #('loadcell_distance', 0.455),
                ('K_T', 0.5),

                ('V_MAX', 1.5),
                ('OMEGA_MAX', 0.4),

                ('force_deadband', 5.0),

            ]
        )

        self.dt = self.get_parameter('dt').value

        self.M = self.get_parameter('M').value
        self.B = self.get_parameter('B').value
        self.I = self.get_parameter('I').value
        self.B_I = self.get_parameter('B_I').value

        #self.W = self.get_parameter('loadcell_distance').value
        self.K_T = self.get_parameter('K_T').value

        self.V_MAX = self.get_parameter('V_MAX').value
        self.OMEGA_MAX = self.get_parameter('OMEGA_MAX').value

        self.force_deadband = self.get_parameter('force_deadband').value

        # self.test_force = self.get_parameter('test_force').value
        # self.test_force1 = self.get_parameter('test_force1').value

        #self.subscription = self.create_subscription(WrenchStamped,'force_doosan', self.force_callback,10)
        self.subscription = self.create_subscription(Float32MultiArray,  'array_loadcells', self.force_callback,10)

        # Publisher for velocity
        self.cmd_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        #self.force_pub = self.create_publisher(Float32MultiArray, 'forces', 10)

        self.Fx = 0.0
        self.Fy = 0.0
        self.T = 0.0
        # Initialize variables
        self.vx_cmd = 0.0
        self.vy_cmd = 0.0
        self.omega_cmd = 0.0
        self.t = 0.0

        # Timer for periodic updates
        self.t0 = self.get_clock().now()
        self.timer = self.create_timer(self.dt, self.control_loop)


    def force_callback (self,ft_msg):
        # self.Fx = ft_msg.wrench.force.x
        # self.Fy = ft_msg.wrench.force.y
        # self.T = ft_msg.wrench.torque.z
        self.Fx = ft_msg.data[0]
        self.Fy = ft_msg.data[1]
        self.T = ft_msg.data[2]

        # Deadband
        # self.Fx = 0 if abs(Fx) < self.force_deadband else self.x
        # self.Fy = 0 if abs(Fy) < self.force_deadband  else self.Fy
        # self.T  = 0 if abs(T)  < self.force_deadband  else self.T

    def control_loop(self):
        now = self.get_clock().now()
        self.t = (now - self.t0).nanoseconds * 1e-9
        #F = [0.0]*8
    #forward/backward motion
        # if self.t < 3.0:
        #     self.F_ext = 20.0
        # elif self.t < 7.0:
        #     self.F_ext = 60.0
        # elif self.t < 9.0:
        #     self.F_ext = 80.0
        # elif self.t < 15.0:
        #     self.F_ext = -30.0
        # else:
        #     self.F_ext = 0.0
    #with turning and forward/bachward motion
        # if self.t < 3.0:
        #     F1 = 20.0
        #     F2 = 20.0
        # elif self.t < 7.0:
        #     F1 = 40.0
        #     F2 = 20.0   # turn
        # elif self.t < 10.0:
        #     F1 = 20.0
        #     F2 = 40.0   # turn other way
        # else:
        #     F1 = 0.0
        #     F2 = 0.0
    #only turning
        # if  self.t < 3.0:
        #     self.F1 = 40.0
        #     self.F2 = 20.0
        # elif self.t < 7.0:
        #     self.F1 = 20
        #     self.F2 = -40   # turn
    #moving in X direction
        # if self.t < 4.0:
        #     F = [0,0,0,0,0,0,0,0]

        # elif self.t < 14.0:
        #     F = [20.0, 20.0, 0.0, 0.0, -0, 0, 0.0, 0.0]

        # elif self.t < 24.0:
        #     F = [50.0, 20.0, 0.0, 0.0, 0, 0, 0.0, 0.0]

        # elif self.t < 34.0:
        #     F = [50,15,0,0,0,0,15,50]

        # elif self.t < 44.0:
        #     F = [40.0, 20.0, 0.0, 0.0, 0, 0, 10.0, 20.0]

        # elif self.t < 54.0:
        #     F = [20.0, 20.0, 0.0, 0.0, 0, 0, 10.0, 40.0]

        # elif self.t < 60.0:
        #     F = [0.0, 0.0, -40.0, 40.0, 0, 0, 0.0, 0.0]

        # else:
        #     F = [0.0, 0.0, 0.0, 0.0, 0, 0, 0.0, 0.0]

            
        

        # Equations 2 law Newton
        # Fx = (F[0] + F[1] - F[4] - F[5])/2
        # Fy = (-F[2] - F[3] + F[6] + F[7])/2
        # T = self.K_T * sum([
        #     F[0]*self.W, -F[1]*self.W, F[2]*self.W, -F[3]*self.W,
        #     F[4]*self.W, -F[5]*self.W, F[6]*self.W, -F[7]*self.W
        # ])


        # Deadband
        # Fx = 0 if abs(Fx) < self.force_deadband else Fx
        # Fy = 0 if abs(Fy) < self.force_deadband  else Fy
        # T  = 0 if abs(T)  < self.force_deadband  else T
        

        # Compute acceleration using admittance equation
        vx_old = self.vx_cmd
        a = (self.Fx - self.B * vx_old) / self.M
        vx_new = vx_old + a* self.dt

        vy_old = self.vy_cmd
        a = (self.Fy - self.B * vy_old) / self.M
        vy_new = vy_old + a* self.dt
        
        omega_old = self.omega_cmd
        dw = ((self.T- self.B_I * omega_old) / self.I) *self.dt
        omega_new = omega_old + dw 
        

        # Clip velocity for safety
        vx_new = max(min(vx_new, self.V_MAX), -self.V_MAX)
        vy_new = max(min(vy_new, self.V_MAX), -self.V_MAX)
        omega_new = max(min(omega_new, self.OMEGA_MAX), -self.OMEGA_MAX)

        self.vx_cmd = vx_new
        self.vy_cmd = vy_new
        self.omega_cmd = omega_new

        # self.vx_cmd += ((Fx - B*self.vx_cmd)/M) * dt
        # self.vy_cmd += ((Fy - B*self.vy_cmd)/M) * dt
        # self.omega_cmd += ((T - B_I*self.omega_cmd)/I) * dt

        # # Saturation
        # self.vx_cmd = max(min(self.vx_cmd, V_MAX), -V_MAX)
        # self.vy_cmd = max(min(self.vy_cmd, V_MAX), -V_MAX)
        # self.omega_cmd = max(min(self.omega_cmd, OMEGA_MAX), -OMEGA_MAX)

        # Publish robot velocity
        msg = Twist()
        msg.linear.x = self.vx_cmd
        msg.linear.y = self.vy_cmd
        msg.angular.z = self.omega_cmd
        self.cmd_pub.publish(msg)

        # msgF = Float32MultiArray()
        # msgF.data = [float(x) for x in  F]
        # self.force_pub.publish(msgF)

        

        # Optional: print to console
        self.get_logger().info(f'vx_cmd: {self.vx_cmd:.3f},vy_cmd: {self.vy_cmd:.3f}, omega_cmd: {self.omega_cmd:.3f}')

        # Increment time
        #self.t += self.dt
        


def main(args=None):
    rclpy.init(args=args)
    node = AdmittanceController()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

       

if __name__ == '__main__':
    main()
