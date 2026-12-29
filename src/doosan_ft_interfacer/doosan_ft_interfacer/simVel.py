import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

class AdmittanceSimulator:
    def __init__(self):

        self.L = 1.0
        self.dt = 77.0 / 24852.0     # 500 Hz simulatie tijdstap (s)
        self.M = 90.0      # Massa (kg)
        self.B = 30.0     # Lineaire demping (Ns/m)
        self.I = 20.0       # Traagheidsmoment (kg m^2)
        self.B_I = 10.0     # Rotatiedemping (Nms/rad)

        self.V_MAX = 1.5    # m/s
        self.OMEGA_MAX = 0.4# rad/s

        self.vx_cmd = 0.0
        self.vy_cmd = 0.0
        self.omega_cmd = 0.0

        self.x_cmd = 0.0
        self.y_cmd = 0.0
        self.theta_cmd = 0.0

        self.df = self.read_wrenches()

    def read_wrenches(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        package_root = os.path.dirname(current_dir)
        csv_path = os.path.join(package_root, "force_array_data.csv")
        
        if not os.path.exists(csv_path):
            csv_path = "force_array_data.csv"
            
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            # --- TIJD BEREKENING TOEVOEGEN ---
            df["totale_tijd_sec"] = df["ros_time_sec"] + (df["ros_time_nanosec"] * 1e-9)
            df["t_sec"] = df["totale_tijd_sec"] - df["totale_tijd_sec"].iloc[0] # Begint bij t = 0.0s
            rijen = int(5.0 / self.dt)
            
            offset_Fx = df['Fx'].iloc[:rijen].mean()
            offset_Fy = df['Fy'].iloc[:rijen].mean()
            offset_Mz = df['Mz'].iloc[:rijen].mean()

            df['Fx'] = df['Fx'] - offset_Fx
            df['Fy'] = df['Fy'] - offset_Fy
            df['Mz'] = df['Mz'] - offset_Mz
            
            df.loc[df['Fx'].abs() < 1.5, 'Fx'] = 0.0
            df.loc[df['Fy'].abs() < 1.5, 'Fy'] = 0.0
            df.loc[df['Mz'].abs() < 0.2, 'Mz'] = 0.0
            return df
        else:
            # Dummy DataFrame als bestand niet bestaat
            return pd.DataFrame({'Fx': np.zeros(10000), 'Fy': np.zeros(10000), 'Mz': np.zeros(10000), 't_sec': np.linspace(0, 100, 10000)})

    def bereken_kinematica(self, Fx, Fy, Tz):
        vx_new = (self.M * self.vx_cmd + Fx * self.dt) / (self.M + self.B * self.dt)
        vy_new = (self.M * self.vy_cmd + Fy * self.dt) / (self.M + self.B * self.dt)
        omega_new = (self.I * self.omega_cmd + Tz * self.dt) / (self.I + self.B_I * self.dt)
        
        # Verzadiging / Safety Limits
        vx_new = max(min(vx_new, self.V_MAX), -self.V_MAX)
        vy_new = max(min(vy_new, self.V_MAX), -self.V_MAX)
        omega_new = max(min(omega_new, self.OMEGA_MAX), -self.OMEGA_MAX)

        self.vx_cmd = vx_new
        self.vy_cmd = vy_new
        self.omega_cmd = omega_new

        # Snelheden in wereldframe (standaard wiskunde)
        vx_world = self.vx_cmd * np.cos(self.theta_cmd) - self.vy_cmd * np.sin(self.theta_cmd)
        vy_world = self.vx_cmd * np.sin(self.theta_cmd) + self.vy_cmd * np.cos(self.theta_cmd)

        self.x_cmd += vx_world * self.dt
        self.y_cmd += vy_world * self.dt
        self.theta_cmd += self.omega_cmd * self.dt

        return np.array([self.vx_cmd, self.vy_cmd, self.omega_cmd])

    def bereken_wheel_vel(self, V):
        # Wielcoördinaten in robotframe (x = lengte, y = breedte)
        x1, y1 =  0.485,  0.514
        x2, y2 = -0.485,  0.514
        x3, y3 = -0.485, -0.514
        x4, y4 =  0.485, -0.514

        # Kinematische Transformatie Matrix A
        A = np.array([
            [1, 0, -y1],
            [0, 1,  x1],
            [1, 0, -y2],
            [0, 1,  x2],
            [1, 0, -y3],
            [0, 1,  x3],
            [1, 0, -y4],
            [0, 1,  x4]
        ])

        wheel_vel_flat = A @ V
        wheel_vel_R = wheel_vel_flat.reshape((4, 2))  # [v_x, v_y] per wiel in robotframe

        # Rotatiematrix voor de snelheidsvectoren
        c = np.cos(self.theta_cmd)
        s = np.sin(self.theta_cmd)
        R = np.array([[c, -s], [s, c]])
        
        # Transformeer wielsnelheden naar wereldframe
        wheel_vel_W  = wheel_vel_R @ R.T
        
        # Omdraaien naar Scherm-assenstelsel: [Horiz_Snelheid, Vert_Snelheid] = [v_y_world, v_x_world]
        wheel_vel_screen = np.column_stack((wheel_vel_W[:, 1], wheel_vel_W[:, 0]))
        return wheel_vel_screen

    def wheelPositionPlatform(self):
        # Hoekpunten van platform in robotframe (X_R, Y_R)
        wiel_posities_R = np.array([
            [ self.L,  self.L],  # Rechtsvoor
            [-self.L,  self.L],  # Linksvoor
            [-self.L, -self.L],  # Linksachter
            [ self.L, -self.L]   # Rechtsachter
        ])
        
        c = np.cos(self.theta_cmd)
        s = np.sin(self.theta_cmd)
        R = np.array([[c, -s], [s, c]])
        
        # Roteer posities in wereldframe
        wereld_pos = wiel_posities_R @ R.T + np.array([self.x_cmd, self.y_cmd])
        
        # Omdraaien naar Scherm-assenstelsel: [Horiz_Pos, Vert_Pos] = [Y_W, X_W]
        scherm_pos = np.column_stack((wereld_pos[:, 1], wereld_pos[:, 0]))
        return scherm_pos


def start_simulatie():
    sim = AdmittanceSimulator()

    fig, ax = plt.subplots(1,2, figsize=(30, 10))

    view_radius = 4.0  
    ax[0].set_xlim(-view_radius, view_radius)
    ax[0].set_ylim(-view_radius, view_radius)
    ax[0].set_aspect('equal')
    ax[0].grid(True)
    ax[0].set_title("KELO Admittance Control Simulatie ")

    # Wereld-assenstelsel op scherm
    ax[0].quiver(0.05, 0.05, 1, 0, angles='xy', scale_units='xy', scale=1, color='green', width=0.005, transform=ax[0].transAxes)
    ax[0].quiver(0.05, 0.05, 0, 1, angles='xy', scale_units='xy', scale=1, color='red', width=0.005, transform=ax[0].transAxes)
    ax[0].text(0.15, 0.01, '$Y_W$', fontsize=12, color='black', fontweight='bold', transform=ax[0].transAxes)
    ax[0].text(0.01, 0.15, '$X_W$', fontsize=12, color='black', fontweight='bold', transform=ax[0].transAxes)
    ax[0].plot(0.05, 0.05, 'ko', markersize=8, transform=ax[0].transAxes) 

    # Teken platform (vierkant)
    wereldhoeken = sim.wheelPositionPlatform()
    vierkant = plt.Polygon(wereldhoeken, closed=True, fill=True, color='lightblue', ec='black', lw=2)
    ax[0].add_patch(vierkant)

    # Robot assen op scherm (X_R = Verticaal rood, Y_R = Horizontaal groen bij theta=0)
    R_axis_y = ax[0].quiver(0, 0, 1, 0, angles='xy', scale_units='xy', scale=1, color='green', width=0.005)
    R_axis_x = ax[0].quiver(0, 0, 0, 1, angles='xy', scale_units='xy', scale=1, color='red', width=0.005)
    R_name_y = ax[0].text(1, 0.25, '$Y_R$', fontsize=12, color='black', fontweight='bold')
    R_name_x = ax[0].text(0.25, 1, '$X_R$', fontsize=12, color='black', fontweight='bold')

    # Initialiseer pijlen
    quiver_force = ax[0].quiver(0, 0, 0, 0, color="#600053C3", scale=70, label='Input Force (XY)')
    quiver_wheels = ax[0].quiver(
        wereldhoeken[:, 0], wereldhoeken[:, 1],
        [0, 0, 0, 0], [0, 0, 0, 0],
        color='blue', scale=5, label='Wielsnelheid (Vx, Vy)'
    )

    info_text = ax[0].text(0.02, 0.92, '', fontsize=9, transform=ax[0].transAxes, bbox=dict(facecolor='white', alpha=0.7))

    path_y = []
    path_x = []
    path_line, = ax[0].plot([], [], 'k--', alpha=0.6, label='Afgelegde weg')

    handles = [quiver_force, quiver_wheels, path_line]
    labels = ['Input Force (XY)', 'Wielsnelheid (Vx, Vy)', 'Afgelegde weg']
    ax[0].legend(handles=handles, labels=labels, loc='lower right')

    ############################
    #PLot data live

    ax[1].set_title("Invoer Krachten en Moment over de tijd")
    ax[1].set_xlabel("Tijd (s)")
    ax[1].set_ylabel("Kracht (N) / Moment (Nm)")
    ax[1].grid(True)

    line_Fx, = ax[1].plot([], [], 'r-', label='Fx (N)')
    line_Fy, = ax[1].plot([], [], 'g-', label='Fy (N)')
    line_Mz, = ax[1].plot([], [], 'm-', label='Mz (Nm)')
    ax[1].legend(loc='upper right')

    time_steps = []
    history_fx = []
    history_fy = []
    history_mz = []


    def update(frame): #i i.p.v frame als constante krachten wilt
        STEPS_PER_FRAME = 50 
        
        for step in range(STEPS_PER_FRAME):


            # Bereken de exacte rij in je Excel-file
            sim_step = frame * STEPS_PER_FRAME + step

            # Stop netjes als alle data is afgespeeld
            if sim_step >= len(sim.df):
                return quiver_force, quiver_wheels, info_text
                
            # Haal krachten uit CSV voor DEZE specifieke fysicastap
            row = sim.df.iloc[sim_step]
            Fx_input = row['Fx']
            Fy_input = row['Fy']
            Tz_input = row['Mz']
            time_stip = row['t_sec']

            # sim_step = i * STEPS_PER_FRAME + step
            # if sim_step < 3000:
            #     Fx_input = 0
            #     Fy_input = 45
            #     Tz_input = 0
            # elif sim_step <= 6000:
            #     Fx_input = 20
            #     Fy_input = 50
            #     Tz_input = 0
            # else:
            #     Fx_input = 0
            #     Fy_input = 0
            #     Tz_input = -10
                
            V_cmd = sim.bereken_kinematica(Fx_input, Fy_input, Tz_input)

        wheel_vel = sim.bereken_wheel_vel(V_cmd)
        wheel_pos = sim.wheelPositionPlatform()

        # Input Kracht in Schermcoördinaten
        c = np.cos(sim.theta_cmd)
        s = np.sin(sim.theta_cmd)
        Fx_W = Fx_input * c - Fy_input * s
        Fy_W = Fx_input * s + Fy_input * c
        
        # Schermcoördinaten: Horizontaal = Fy_W, Verticaal = Fx_W
        quiver_force.set_UVC(Fy_W, Fx_W)
        quiver_force.set_offsets((sim.y_cmd, sim.x_cmd))
      
        quiver_wheels.set_UVC(wheel_vel[:, 0], wheel_vel[:, 1])
        quiver_wheels.set_offsets(wheel_pos)
        vierkant.set_xy(wheel_pos)

        # Robot assen richting berekenen op scherm
        u_xr = c    # Verticaal X_R component
        v_xr = s    # Horizontaal X_R component
        u_yr = -s   # Verticaal Y_R component
        v_yr = c    # Horizontaal Y_R component

        # Plot Robot Assen (X_R op Verticaal, Y_R op Horizontaal)
        R_axis_x.set_offsets((sim.y_cmd, sim.x_cmd))
        R_axis_x.set_UVC(v_xr, u_xr)
        
        R_axis_y.set_offsets((sim.y_cmd, sim.x_cmd))
        R_axis_y.set_UVC(v_yr, u_yr)

        R_name_x.set_position((sim.y_cmd + 1.1 * v_xr, sim.x_cmd + 1.1 * u_xr))
        R_name_y.set_position((sim.y_cmd + 1.1 * v_yr, sim.x_cmd + 1.1 * u_yr))

        info_text.set_text(
            f"Fx: {Fx_input:.2f} N | Fy: {Fy_input:.2f} N | Mz: {Tz_input:.2f} Nm\n"
            f"Vx: {V_cmd[0]:.2f} m/s | Vy: {V_cmd[1]:.2f} m/s | W: {V_cmd[2]:.2f} rad/s\n"
            f"X: {sim.x_cmd:.2f} m | Y: {sim.y_cmd:.2f} m | Theta: {sim.theta_cmd:.2f} rad"
        )

        ax[0].set_xlim(sim.y_cmd - view_radius, sim.y_cmd + view_radius)
        ax[0].set_ylim(sim.x_cmd - view_radius, sim.x_cmd + view_radius)
        
        path_y.append(sim.y_cmd)
        path_x.append(sim.x_cmd)
        path_line.set_data(path_y, path_x)

        time_steps.append(time_stip)
        history_fx.append(Fx_input)
        history_fy.append(Fy_input)
        history_mz.append(Tz_input)
        
        line_Fx.set_data(time_steps,history_fx)
        line_Fy.set_data(time_steps,history_fy)
        line_Mz.set_data(time_steps,history_mz)

        ax[1].set_xlim(0, max(0, time_stip))
        
        # Bepaal de min/max waarden van alle krachten om de Y-as netjes te schalen
        min_y = min(min(history_fx), min(history_fy), min(history_mz), -10) - 5
        max_y = max(max(history_fx), max(history_fy), max(history_mz), 10) + 5
        ax[1].set_ylim(min_y, max_y)

        return quiver_force, quiver_wheels, info_text, line_Fx, line_Fy, line_Mz

    totaal_frames = len(sim.df) // 50
    delay_ms = int(50 * sim.dt * 1000) 

    anim = FuncAnimation(fig, update, frames=totaal_frames, interval=delay_ms, blit=False)
    plt.show()

if __name__ == "__main__":
    start_simulatie()
