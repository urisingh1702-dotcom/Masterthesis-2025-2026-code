### Zet de joint_configs waardes in radialen van de robot om in graden 
import rclpy
import time
import csv
import datetime
import os
import math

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

def main():
    joint_configs = lees_joint_configs("joint_configs.csv")

    for i in range(len(joint_configs)):
            joint_angles_rad = joint_configs[i]
            joint_angles_deg  = [math.degrees(x) for x in joint_angles_rad]
            print(joint_angles_deg)
            
if __name__ == "__main__":
        main()