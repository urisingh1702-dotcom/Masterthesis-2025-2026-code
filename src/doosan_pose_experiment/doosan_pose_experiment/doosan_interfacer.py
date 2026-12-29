### Wordt gebruikt om de data van de Doosan robot opteslaan in csv bestanden in map -doosan_experimenten- om later door -data_analyse.py-
### te worden verwerkt. 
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

def lees_joint_configs(csv_file):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(current_dir)

    full_path = os.path.join(package_root, csv_file)

    print("CSV pad:", full_path)  # debug
    configs = []
    with open(full_path, 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            configs.append([float(x) for x in row])
    return configs

def main(args=None):
        rclpy.init(args=args)

        node = rclpy.create_node('doosan_interfacer', namespace=ROBOT_ID)

        DR_init.__dsr__node = node

        try:
                from DSR_ROBOT2 import posj, movej
                from DSR_ROBOT2 import DR_LINE, DR_CIRCLE, DR_BASE, DR_TOOL, DR_AXIS_X, DR_AXIS_Z, DR_MV_MOD_ABS, ROBOT_MODE_AUTONOMOUS,STOP_TYPE_QUICK
                from DSR_ROBOT2 import set_robot_mode, get_tool_force, get_current_posj, get_joint_torque, get_current_pose
        except ImportError as e:
                print(f"Error importing DSR_ROBOT2 : {e}")
                return
        
        set_robot_mode(ROBOT_MODE_AUTONOMOUS)

        #q0 = posj(0,0,0,0,0,0)
        # q1 = posj(10, -10, 20, -30, 10, 20)
        # q2 = posj(25, 0, 10, -50, 20, 40) 
        # q3 = posj(50, 50, 50, 50, 50, 50) 
        # q4 = posj(30, 10, 30, -20, 10, 60)
        # q5 = posj(20, 20, 40, 20, 0, 90)
        # qlist = [q0, q1, q2, q3, q4, q5]

        #movej(q0, vel=20, acc=20)
        #time.sleep(30)
        
        while rclpy.ok():
                start_j = 0
                start_i = 0
                start_k = 0
                # pad naar huidige Python file
                current_dir = os.path.dirname(os.path.abspath(__file__))
                
                # 1 niveau omhoog → package root
                package_root = os.path.dirname(current_dir)

                # jouw gewenste map
                base_dir = os.path.join(package_root, "doosan_experimenten_mani")

                os.makedirs(base_dir, exist_ok=True)
                #base_dir = "doosan_experimenten"

                mapstructuur = [
                        "Metingen_experiment_fase_onbelast",
                        "Metingen_experiment_fase_Z_kracht",
                        "Metingen_experiment_fase_X_moment",
                        "Metingen_experiment_fase_Y_moment"
                ]

                fase = ["onbelast", "Z_kracht", "X_moment", "Y_moment"]

                pose_namen = [
                        "kwadrant1_goed","kwadrant2_goed",
                        "kwadrant3_goed", "kwadrant4_goed",
                        "kwadrant1_slecht","kwadrant2_slecht",
                        "kwadrant3_slecht", "kwadrant4_slecht"
                ]

                armlengte_namen = ["armlengte1", "armlengte2", "armlengte3"]

                joint_configs = lees_joint_configs("joint_configs_mani.csv")
                #joint_goed_configs = lees_joint_configs("joint_configs.csv")
                #joint_slecht_configs = lees_joint_configs("joint_configs.csv")

                header = [
                        'Timestamp', 
                        'Fx', 'Fy', 'Fz', 'Mx', 'My', 'Mz',
                        'T1', 'T2', 'T3', 'T4', 'T5', 'T6',
                        'J1', 'J2', 'J3', 'J4', 'J5', 'J6'
                ]

                # Maak hoofdmap
                os.makedirs(base_dir, exist_ok=True)

                for j in range(start_j, len(mapstructuur)):
                        print(j)

                        if j<2:
                                #if j == 1:
                                        #omstelpose = posj(0, -5.29, -142.27, -7.04, 125.34, 27.88)
                                        # movej(omstelpose, vel=20, acc=20)
                                        # input("Druk op Enter om verder te gaan...")

                                        # omstelpose1 = posj(-3.11, -2.86, -106.62, 1.11, -77.47, 165.56)
                                        # movej(omstelpose1, vel=20, acc=20)
                                        # input("Druk op Enter om verder te gaan...")

                                mapnaam = mapstructuur[j]
                                fasenaam = fase[j]

                                # map binnen doosan_experimenten
                                volledige_map = os.path.join(base_dir, mapnaam)
                                os.makedirs(volledige_map, exist_ok=True)
                                
                                # Loop over poses
                                for i in range(len(joint_configs)):
                                        if i <4:
                                                joint_angles_rad = joint_configs[i]
                                                joint_angles_deg  = [math.degrees(x) for x in joint_angles_rad]
                                                print(joint_angles_deg)
                                                
                                                movej(joint_angles_deg, vel=10, acc=5)
                                                time.sleep(30)
                                                input("Gemonteerd: Druk op Enter om verder te gaan...")
                                        else: 
                                                joint_angles_rad = joint_configs[i]
                                                joint_angles_deg  = [math.degrees(x) for x in joint_angles_rad]
                                                montage_joint_angles_deg = joint_angles_deg.copy()
                                                montage_joint_angles_deg[2] -= 20 * (1 if montage_joint_angles_deg[2] > 0 else -1)

                                                print(joint_angles_deg)
                                                print(montage_joint_angles_deg)

                                                movej(montage_joint_angles_deg, vel=10, acc=5)
                                                input("Gemonteerd: Druk op Enter om verder te gaan...")
                                                movej(joint_angles_deg, vel=10, acc=5)
                                                time.sleep(30)
                                        
                                               
                                        pose_naam = pose_namen[i]
                                        if j<2:
                                                filename = os.path.join(
                                                        volledige_map,
                                                        f"Resultaten_fase_{fasenaam}_{pose_naam}.csv"
                                                )
                                        # else:
                                        #         filename = os.path.join(
                                        #                 volledige_map,
                                        #                 f"Resultaten_fase_{fasenaam}_{armlengte}_{pose_naam}.csv"
                                        #         )

                                        # Maak file met header indien nodig
                                        if not os.path.isfile(filename):
                                                start_time = time.time()
                                                duur = 30  # seconden
                                                with open(filename, 'w', newline='') as f:
                                                        writer = csv.writer(f)
                                                        writer.writerow(header)

                                                        # 🔹 Simulatie data
                                                        print('start measuring',pose_naam)
                                                        while (time.time() - start_time) < duur:

                                                                # FT_endeffector = [1, 2, 3, 4, 5, 6]
                                                                # joint_torques = [1,1,1,1,1,1]
                                                                # joint_angles = joint_configs[i]

                                                                FT_endeffector = get_tool_force(DR_TOOL) # Fx, Fy, Fz, Mx, My, Mz
                                                                joint_torques = get_joint_torque()   # J1-J6 Torques (Nm)
                                                                joint_angles = get_current_posj() # J1-J6 Angles (Deg)

                                                                now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")

                                                                row = [now] + FT_endeffector + joint_torques + joint_angles
                                                                writer.writerow(row)

                                                                time.sleep(0.1)  # sample rate (10 Hz)
                                                                print('stop measuring', pose_naam)
                                        if i >=4:
                                                input("test: Druk op Enter om verder te gaan...")
                                                movej(montage_joint_angles_deg, vel=10, acc=5)
                                                input("Gedemonteerd: Druk op Enter om verder te gaan...")
                                        else:
                                                input("Gedemonteerd: Druk op Enter om verder te gaan...")

                                        #print(f"Geschreven: {filename}")
                        else: 
                                for k in range(start_k,3):
                        
                                        #omstelpose1 = posj(-3.11, -2.86, -106.62, 1.11, -77.47, 165.56)
                                        
                                        #omstelpose2 = posj(0, -0.77, -106.08, 0.21, -75.53, 27.88) #klopt nog niet exact. 

                                        #movej(omstelpose, vel=20, acc=20)
                                        
                                        input("Druk op Enter om verder te gaan...")

                                        mapnaam = mapstructuur[j]
                                        fasenaam = fase[j]

                                        # map binnen doosan_experimenten
                                        volledige_map = os.path.join(base_dir, mapnaam)
                                        os.makedirs(volledige_map, exist_ok=True)
                                        
                                        # Loop over poses
                                        for i in range(start_i,len(joint_configs)):
                                                if i <4:
                                                        joint_angles_rad = joint_configs[i]
                                                        joint_angles_deg  = [math.degrees(x) for x in joint_angles_rad]
                                                        print(joint_angles_deg)
                                                        
                                                        movej(joint_angles_deg, vel=10, acc=5)
                                                        time.sleep(30)
                                                        print(pose_namen[i])
                                                        input("Gemonteerd: Druk op Enter om verder te gaan...")
                                                else: 
                                                        joint_angles_rad = joint_configs[i]
                                                        joint_angles_deg  = [math.degrees(x) for x in joint_angles_rad]
                                                        montage_joint_angles_deg = joint_angles_deg.copy()
                                                        montage_joint_angles_deg[2] -= 20 * (1 if montage_joint_angles_deg[2] > 0 else -1)

                                                        print(joint_angles_deg)
                                                        print(montage_joint_angles_deg)

                                                        movej(montage_joint_angles_deg, vel=10, acc=5)
                                                        input("Gemonteerd: Druk op Enter om verder te gaan...")
                                                        movej(joint_angles_deg, vel=10, acc=5)
                                                        time.sleep(30)

                                                pose_naam = pose_namen[i]
                                                armlengte = armlengte_namen[k]

                                                filename = os.path.join(
                                                        volledige_map,
                                                        f"Resultaten_fase_{fasenaam}_{armlengte}_{pose_naam}.csv"
                                                )

                                                # Maak file met header indien nodig
                                                if not os.path.isfile(filename):
                                                        start_time = time.time()
                                                        duur = 30  # seconden
                                                        with open(filename, 'w', newline='') as f:
                                                                writer = csv.writer(f)
                                                                writer.writerow(header)

                                                                # 🔹 Simulatie data
                                                        
                                                                while (time.time() - start_time) < duur:

                                                                        # FT_endeffector = [1, 2, 3, 4, 5, 6]
                                                                        # joint_torques = [1,1,1,1,1,1]
                                                                        # joint_angles = joint_configs[i]

                                                                        FT_endeffector = get_tool_force(DR_TOOL) # Fx, Fy, Fz, Mx, My, Mz
                                                                        joint_torques = get_joint_torque()   # J1-J6 Torques (Nm)
                                                                        joint_angles = get_current_posj() # J1-J6 Angles (Deg)

                                                                        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")

                                                                        row = [now] + FT_endeffector + joint_torques + joint_angles
                                                                        writer.writerow(row)

                                                                        time.sleep(0.1)  # sample rate (10 Hz)

                                                if i >=4:
                                                        input("test: Druk op Enter om verder te gaan...")
                                                        movej(montage_joint_angles_deg, vel=10, acc=5)
                                                        input("Gedemonteerd: Druk op Enter om verder te gaan...")
                                                else:
                                                        input("Gedemonteerd: Druk op Enter om verder te gaan...")

                                                #print(f"Geschreven: {filename}")
                                
                print("Experiment is finished")
                rclpy.shutdown()


if __name__ == "__main__":
        main()
