### vergelijkt de get_tool_force(DR_BASE) en get_tool_force(DR_TOOL) om de fout eruit te halen
import rclpy
import time
import csv
import datetime
import os
import math

from rclpy.logging import get_logger

ROBOT_ID   = "dsr01"
ROBOT_MODEL= "h2017"

import DR_init
DR_init.__dsr__id    = ROBOT_ID
DR_init.__dsr__model = ROBOT_MODEL

logger = get_logger('doosan_interfacer_logger')

def main(args=None):
        rclpy.init(args=args)

        # pad naar huidige Python file
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 1 niveau omhoog → package root
        package_root = os.path.dirname(current_dir)

        # jouw gewenste map
        base_dir = os.path.join(package_root, "data_tool_base")


        os.makedirs(base_dir, exist_ok=True)
        #base_dir = "doosan_experimenten"
        filename = os.path.join(
                base_dir,
                f"Results_base_tool_config_kw1_goed_armlengte3_moment_Y.csv"
        )



        node = rclpy.create_node('doosan_interfacer', namespace=ROBOT_ID)

        DR_init.__dsr__node = node

        try:
                from DSR_ROBOT2 import posj, movej,DR_WORLD
                from DSR_ROBOT2 import DR_LINE, DR_CIRCLE, DR_BASE, DR_TOOL, DR_AXIS_X, DR_AXIS_Z, DR_MV_MOD_ABS, ROBOT_MODE_AUTONOMOUS,STOP_TYPE_QUICK
                from DSR_ROBOT2 import set_robot_mode, get_tool_force, get_current_posj, get_joint_torque, get_current_pose,get_current_posx
        except ImportError as e:
                print(f"Error importing DSR_ROBOT2 : {e}")
                return
        
        set_robot_mode(ROBOT_MODE_AUTONOMOUS)
#         while rclpy.ok():
#                  joint_angles_deg = [-134.9927655181628, 13.551857645431046, 125.04998072373057, 0.03530193927357706, 41.38649896667542, -45.030921271636345]
#                  movej(joint_angles_deg, vel=10, acc=5)

#                  if not os.path.isfile(filename):
#                                                 start_time = time.time()
#                                                 duur = 30  # seconden
#                                                 with open(filename, 'w', newline='') as f:
#                                                         writer = csv.writer(f)
#                                                         writer.writerow(header)
                
#                  print("Fx = " + str(get_tool_force(DR_TOOL)[0]))
#                  print("Fy = " + str(get_tool_force(DR_TOOL)[1]))
#                  print("Fz = " + str(get_tool_force(DR_TOOL)[2]))
#                  print("Mx = " + str(get_tool_force(DR_TOOL)[3]))
#                  print("My = " + str(get_tool_force(DR_TOOL)[4]))
#                  print("Mz = " + str(get_tool_force(DR_TOOL)[5]))
#                  print("  ")

#                  print("Fx = " + str(get_tool_force(DR_BASE)[0]))
#                  print("Fy = " + str(get_tool_force(DR_BASE)[1]))
#                  print("Fz = " + str(get_tool_force(DR_BASE)[2]))
#                  print("Mx = " + str(get_tool_force(DR_BASE)[3]))
#                  print("My = " + str(get_tool_force(DR_BASE)[4]))
#                  print("Mz = " + str(get_tool_force(DR_BASE)[5]))
#                  print(" ________________________ ")
#                  time.sleep(2)

#                  pose = get_current_posx(ref = DR_WORLD)
#                  print(str(pose))

        header = ["time", "Fx_tool", "Fy_tool", "Fz_tool", "Mx_tool", "My_tool", "Mz_tool",
                "Fx_base", "Fy_base", "Fz_base", "Mx_base", "My_base", "Mz_base",
                ]

        if not os.path.isfile(filename):
            with open(filename, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(header)

        while rclpy.ok():
            joint_angles_deg = [-45.57899759077117, 12.723614636065442, 123.13107926193872, 0.03351718691836797, 44.13364326447991, -45.6147231272193]
            movej(joint_angles_deg, vel=10, acc=5)
            

            ft_tool = get_tool_force(DR_TOOL)
            ft_base = get_tool_force(DR_BASE)

            #pose = get_current_posx(ref=DR_WORLD, ori_type=1)

            now = time.time()

            print("Tool force:", ft_tool)
            print("Base force:", ft_base)
            #print("Pose:", pose)
            print("________________________")

            with open(filename, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    now,
                    *ft_tool,
                    *ft_base,
                    #*pose
                ])

            time.sleep(2)

if __name__ == "__main__":
    main()



