### structuur is niet optimaal. Sata verwerking 
import math
import os
import pandas as pd
import csv
import matplotlib.pyplot as plt
import re
import numpy as np


mapstructuur = [
                "Metingen_experiment_fase_onbelast",
                "Metingen_experiment_fase_Z_kracht",
                "Metingen_experiment_fase_X_moment",
                "Metingen_experiment_fase_Y_moment"
            ]

fase = ["onbelast", "Z-kracht", "X-moment", "Y-moment"]

pose_namen = [
            "kwadrant1_goed","kwadrant2_goed",
            "kwadrant3_goed", "kwadrant4_goed",
            "kwadrant1_slecht","kwadrant2_slecht",
            "kwadrant3_slecht", "kwadrant4_slecht"
            ]
armlengte_namen = ["armlengte 1", "armlengte 2", "armlengte 3"]

start_k = 0
start_i = 0
#structuur
#bewerkt_doosan_experimenten
#metingen_gemiddelde    mapstructuur, fase+pose_namen, gemiddelde
#metingen compensatie    mapstructuur, fase+pose_namen, gemiddelde
#metingen_nauwkeirigheid     gewichten vergelijken met meting/aftrekken voor fout. 
            #foute bepalen van slechte tov goede voor Z,xmoment, ymoment.  -->conclusie goede pose zijn beter. 
            #fout per armlengte hoe evuleerd de fout. 
            #foute bepalen enkel voor per goede pose --> conslusie pose X is de beste vergelijken met de totale fout.
            #

#evetueel J opstllen + vergelijken



def average_calculater(current_path,write_path,structuur,nummer):
    header = [
                        'Naam', 
                        'Fx', 'Fy', 'Fz', 'Mx', 'My', 'Mz',
                        'T1', 'T2', 'T3', 'T4', 'T5', 'T6',
                        'J1', 'J2', 'J3', 'J4', 'J5', 'J6'
                ]
    
    df = pd.read_csv(current_path)
    gemiddelden = df.mean(numeric_only=True)

    # print("Gemiddelden:")
    # print(gemiddelden)

    file_exists = os.path.isfile(write_path)
    with open(write_path, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(header)
            writer.writerow([structuur[0]])
        if nummer[0]>1:
            row_name = f"fase {structuur[1]} {structuur[3]} {structuur[2]}"
        else:
            row_name = f"fase {structuur[1]} {structuur[2]}"
        mean = [row_name] + list(gemiddelden.values)
        writer.writerow(mean)
    return mean
    

def plot_data(current_path,file_name,map,rot,row):

    current_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(current_dir)
    plot_folder = os.path.join(
         package_root,
        "doosan_experimenten",
        map,
        "plots metingen"
    )
    os.makedirs(plot_folder, exist_ok=True)

    df = pd.read_csv(current_path)

    M_base = df[["Mx","My","Mz"]]
    naam = current_path
    pose = extract_pose(naam)
    rot = rot[pose]
    M_base_new = (rot.T @ M_base.T).T  
    df[["Mx", "My", "Mz"]] = M_base_new

    df["Timestamp"] = pd.to_datetime(df["Timestamp"])
    df["t (s)"] = (df["Timestamp"] - df["Timestamp"].iloc[0]).dt.total_seconds()
    df = df.set_index("t (s)")

    fig, axs = plt.subplots(2, 2, figsize=(14, 10))

    df[["Fx","Fy","Fz"]].plot(ax=axs[0, 0])
    axs[0, 0].set_title("Krachten (N) in functie van de tijd (s)")
    axs[0, 0].set_ylabel("F (N)")

    df[["Mx","My","Mz"]].plot(ax=axs[0, 1])
    axs[0, 1].set_title("Momenten (Nm) in functie van de tijd( s)") 
    axs[0, 1].set_ylabel("M (Nm)")

    df[['T1', 'T2', 'T3', 'T4', 'T5', 'T6']].plot(ax=axs[1, 0])
    axs[1, 0].set_title("Gewrichtskoppels (Nm) in functie van de tijd (s)")
    axs[1, 0].set_ylabel("τ  (Nm)")

    T_values = df[['T1', 'T2', 'T3', 'T4', 'T5', 'T6']]
    AVG_T_values = row[7:13]
    T_diff = T_values - AVG_T_values
    df[['T1', 'T2', 'T3', 'T4', 'T5', 'T6']] = T_diff

    df[['T1', 'T2', 'T3', 'T4', 'T5', 'T6']].plot(ax=axs[1, 1])
    axs[1, 1].set_title("Afwijking gewrichtskoppels (Nm) t.o.v. tijd (s)")
    axs[1, 1].set_ylabel("τ  (Nm)")
    for ax in axs.flat:
        ax.minorticks_on()
        ax.grid(True, which='major', linewidth=1.0)
        ax.grid(True, which='minor', linestyle=':', alpha=0.5)
        
    title = file_name.removesuffix(".csv")
    fig.canvas.manager.set_window_title(title)
    save_path = os.path.join(plot_folder, title + ".png")
    plt.tight_layout()
    plt.savefig(save_path)
    #print(save_path)

def get_all_references(base_dir):
    refs = {}

    #for pose in pose_namen:
        #file_name = f"Resultaten_fase_onbelast_{pose}.csv"

    path = os.path.join(
        base_dir,
        "metingen_rotatiecompensatie.csv"
    )

    df = pd.read_csv(path)
    for index in range(1,9):
        gem = df.loc[index, ["Fx","Fy","Fz","Mx","My","Mz"]]
        pose_naam = pose_namen[index-1]
        refs[pose_naam] = gem
    #print(refs)
    
    #gem = df.mean(numeric_only=True)

    # alleen wrenches opslaan
    # refs[pose] = gem[["Fx","Fy","Fz","Mx","My","Mz"]]
    # print(refs)

    return refs

def extract_pose(naam):
    match = re.search(r"kwadrant\d+_(goed|slecht)", naam)
    if match:
        return match.group(0)
    else:
        #raise ValueError(f"Geen pose gevonden in: {naam}")
        return 0

def compensation (data_path,write_path,structuur,nummer,refs):
    
    header = [
                        'Naam', 
                        'Fx', 'Fy', 'Fz', 'Mx', 'My', 'Mz'
                ]
    
    df = pd.read_csv(data_path)
    if not hasattr(compensation, "counter"):
        compensation.counter = 0

    pose = None

    while True:
        compensation.counter += 1
        naam = df["Naam"].iloc[compensation.counter] if "Naam" in df.columns else "onbekend"
        print(naam)

        pose = extract_pose(naam)
        print(compensation.counter)

        if pose:
            break

    ref = refs[pose]

    result = df.loc[compensation.counter, ["Fx","Fy","Fz","Mx","My","Mz"]]

    file_exists = os.path.isfile(write_path)
    with open(write_path, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(header)
            writer.writerow([structuur[0]])
        if nummer[0]>1:
            row_name = f"fase {structuur[1]} {structuur[3]} {structuur[2]}"
        else:
            row_name = f"fase {structuur[1]} {structuur[2]}"
        
        for col in ["Fx","Fy","Fz","Mx","My","Mz"]:
            result[col] = result[col] - ref[col]

        writer.writerow([row_name] + [f"{v:.4f}" for v in result.values])
        
    return

def get_rotation_references(csv_file):
    rot = {}
    current_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(current_dir)

    full_path = os.path.join(package_root, csv_file)

    with open(full_path, 'r') as f:
        reader = csv.reader(f)

        for i, row in enumerate(reader):

            # zet strings → floats
            R = np.array([float(x) for x in row]).reshape(3,3)

            # koppel aan juiste pose
            pose_naam = pose_namen[i]

            rot[pose_naam] = R
        #print(rot)

    return rot
           
def moment_rotation(data_path,rot_write_path,structuur,nummer,rot):
    header = [
                'Naam', 
                'Fx', 'Fy', 'Fz', 'Mx', 'My', 'Mz',
                'T1', 'T2', 'T3', 'T4', 'T5', 'T6',
                'J1', 'J2', 'J3', 'J4', 'J5', 'J6'
                ]
    df = pd.read_csv(data_path)

    if not hasattr(compensation, "counter"):
        compensation.counter = 0

    pose = None

    while True:
        compensation.counter += 1
        naam = df["Naam"].iloc[compensation.counter] if "Naam" in df.columns else "onbekend"
       # print(naam)

        pose = extract_pose(naam)
        #print(compensation.counter)

        if pose:
            break

    rot = rot[pose]

    M_base = df.loc[compensation.counter, ["Mx","My","Mz"]]
    print(M_base)
    
    file_exists = os.path.isfile(rot_write_path)
    with open(rot_write_path, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(header)
            writer.writerow([structuur[0]])
        if nummer[0]>1:
            row_name = f"fase {structuur[1]} {structuur[3]} {structuur[2]}"
        else:
            row_name = f"fase {structuur[1]} {structuur[2]}"

        # for col in ["Mx","My","Mz"]:
        #     M_base[col] =  rot* M_base[col]
        M_base =  rot.T @ M_base
        row = df.loc[compensation.counter].copy()

        
        row["Mx"], row["My"], row["Mz"] = M_base
        row["Naam"] = row_name

        writer.writerow(row[header])
        #writer.writerow([row_name] + list(M_base))
        
        print(M_base)
        #input(" ")
    return

def extract_meting(naam):

    if "Z_kracht" in naam:
        print("in Z")
        return "Z_kracht"

    match = re.search(r"armlengte\d", naam)
    if match:
        print("in armelengte")
        return match.group(0)

    return None

def fault_calculater(compensation_data_path,fault_write_path,structuur,nummer):
    theoretical_value = {
        "Z_kracht": 28.0134,
        "armlengte1": 4.31778,
        "armlengte2": 6.71206,
        "armlengte3": 9.10634
    }

    header = [
                'Naam', 'fout in %'
                ]
    df = pd.read_csv(compensation_data_path)

    if not hasattr(compensation, "counter"):
        compensation.counter = 0

    forces = None

    while True:
        compensation.counter += 1
        naam = df["Naam"].iloc[compensation.counter] if "Naam" in df.columns else "onbekend"

        force = extract_meting(naam)
        #print(compensation.counter)

        if force:
            break

    value_force = theoretical_value[force]

    #data = df.loc[compensation.counter, ["Fz","Mx","My"]]
    if "X_moment" in naam:
        data = df.loc[compensation.counter, "Mx"]
    elif "Y_moment" in naam:
        data = df.loc[compensation.counter, "My"]
    elif "Z_kracht" in naam:
        data = df.loc[compensation.counter, "Fz"]

    error = abs(abs(data) - value_force) / abs(value_force) * 100
    
    file_exists = os.path.isfile(fault_write_path)
    with open(fault_write_path, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(header)
            #writer.writerow([structuur[0]])
        writer.writerow([naam, f"{error:.2f}"])

def get_foutdata_structure(fault_write_path):
    df = pd.read_csv(fault_write_path)
        
    data = {}
    for i in range(len(df)):

        naam = df["Naam"].iloc[i]
        fout = float(df["fout in %"].iloc[i])

        fase_match = re.search(r"(Z_kracht|X_moment armlengte(\d+)|Y_moment armlengte(\d+))", naam)
        kw_match = re.search(r"kwadrant(\d+)_(goed|slecht)", naam)

        if not fase_match or not kw_match:
            continue

        fase = fase_match.group(1)
        kwadrant = int(kw_match.group(1))
        status = kw_match.group(2)

        if fase not in data:
            data[fase] = {"goed": {}, "slecht": {}}

        data[fase][status][kwadrant] = fout
    return data

def plot_fout_per_meting(data):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(current_dir)
    base_dir = os.path.join(package_root, "bewerkt_doosan_experimenten")
    plot_folder = os.path.join(
         base_dir,
        "plots fout per metingproef"
    )
    os.makedirs(plot_folder, exist_ok=True)
 

    for fase in data:
        fig, axs = plt.subplots(1, 2, figsize=(6, 3))
        fig.suptitle("Fout per kwadrant van het " + fase, fontsize=12)

        x = np.array([1,2,3,4])

        goed_vals = [data[fase]["goed"].get(i, 0) for i in x]
        slecht_vals = [data[fase]["slecht"].get(i, 0) for i in x]
        
        axs[0].bar(x, goed_vals, color="green")
        axs[0].set_title("Goede poses per kwadrant")
        axs[0].set_xlabel("Kwadrant")
        axs[0].set_ylabel("Fout (%)")
        axs[0].set_xticks(x)
        axs[0].grid(axis='y', linestyle='--', alpha=0.7)

        axs[1].bar(x, slecht_vals, color="red")
        axs[1].set_title("Slechte poses per kwadrant")
        axs[1].set_xlabel("Kwadrant")
        axs[1].set_ylabel("Fout (%)")
        axs[1].set_xticks(x)
        axs[1].grid(axis='y', linestyle='--', alpha=0.7)
        print(fase)

        for ax in axs.flat:
            ax.minorticks_on()
            ax.grid(True, which='major', linewidth=1.0)
            ax.grid(True, which='minor', linestyle=':', alpha=0.5)

        fig.canvas.manager.set_window_title({fase})
        save_path = os.path.join(plot_folder, fase +".png")
        plt.tight_layout()
        plt.savefig(save_path)

        if 'Y_moment armlengte3' in fase:
            break

def plot_fout_per_kwadrant(data):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(current_dir)
    base_dir = os.path.join(package_root, "bewerkt_doosan_experimenten")
    plot_folder = os.path.join(
         base_dir,
        "plots fout per metingproef"
    )
    os.makedirs(plot_folder, exist_ok=True)
    x = np.array([1,2,3,4])
    width = 0.35
    totaal_fout_goed = []
    totaal_fout_slecht = []

    for i in x:
        totaal_goed = 0
        totaal_slecht = 0
        count = 0
        for fase in data:
            kwad_x_value= data[fase]["goed"].get(i, 0)
            if kwad_x_value is not None:
                totaal_goed += kwad_x_value
                count += 1
            kwad_x_value= data[fase]["slecht"].get(i, 0)
            if kwad_x_value is not None:
                totaal_slecht += kwad_x_value
            
        if count > 0:
            totaal_fout_goed.append(totaal_goed / count)
            totaal_fout_slecht.append(totaal_slecht / count)
        else:
            totaal_fout_goed.append(0)
            totaal_fout_slecht.append(0)
    
    plt.figure()
    plt.bar(x, totaal_fout_goed, width, label="goed", color="green")
    plt.title(f"Totale fout per kwadrant voor goede poses")
    plt.xlabel("Kwadrant")
    plt.ylabel("Fout (%)")
    plt.xticks(x)
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.minorticks_on()
    plt.grid(True, which='major', linewidth=1.0)
    plt.grid(True, which='minor', linestyle=':', alpha=0.5)
    save_path = os.path.join(plot_folder,"Totaal fout per kwadrant goed.png")
    plt.tight_layout()
    plt.savefig(save_path)

    plt.figure()
    plt.bar(x, totaal_fout_slecht, width, label="slecht", color="red")
    plt.title(f"Totale fout per kwadrant voor slechte poses")
    plt.xlabel("Kwadrant")
    plt.ylabel("Fout (%)")
    plt.xticks(x)
    plt.legend()
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.minorticks_on()
    plt.grid(True, which='major', linewidth=1.0)
    plt.grid(True, which='minor', linestyle=':', alpha=0.5)
    save_path = os.path.join(plot_folder,"Totaal fout per kwadrant slecht.png")
    plt.tight_layout()
    plt.savefig(save_path)

def main(args = None):
    for i in range(start_i,len(mapstructuur)):
        map = mapstructuur[i]
        # if i>=20:
        #     with open(write_path, 'a', newline='') as f: # als metingen_rotatiecompensatie wil uitvoeren rot_write_path van maken
        #         writer = csv.writer(f)
        #         writer.writerow([map])

        #     with open(rot_write_path, 'a', newline='') as f: # als metingen_rotatiecompensatie wil uitvoeren rot_write_path van maken
        #         writer = csv.writer(f)
        #         writer.writerow([map])

        if i < 2:
            for j in range(len(pose_namen)):
               
                file_name = f"Resultaten_fase_{fase[i]}_{pose_namen[j]}.csv"
                current_dir = os.path.dirname(os.path.abspath(__file__))
                package_root = os.path.dirname(current_dir)
                subfolder = os.path.join(
                    "doosan_experimenten",
                    map
                )
                current_path = os.path.join(package_root,subfolder,file_name)


                base_dir = os.path.join(package_root, "bewerkt_doosan_experimenten")
                #os.makedirs(base_dir, exist_ok=True)
                gemiddelde_path = os.path.join(base_dir, "metingen_gemiddelde.csv")
                os.makedirs(base_dir, exist_ok=True)
                #edited_file_name = f"Bewerkt_resultaten_fase_{fase[i]}_{pose_namen[j]}.csv"
                #edited_file_name = f"metingen_gemiddelde.csv"

                # edited_file_name = f"metingen_rotatiecompensatie.csv"
                
                compensation_file_name = f"metingen_compensatie.csv"
                # rot_compensation_file_name = f"metingen_rotatiecompensatie.csv"
                fault_file_name = f"metingen_fout_per_meting.csv"
                # #write_path = os.path.join(base_dir, edited_file_name)
                # data_path = os.path.join(base_dir, edited_file_name)
                # write_path = os.path.join(base_dir, compensation_file_name)
                # rot_write_path = os.path.join(base_dir, rot_compensation_file_name)
                fault_write_path = os.path.join(base_dir, fault_file_name)
                #compensation_data_path = os.path.join(base_dir,compensation_file_name )

                structuur = [map, fase[i],pose_namen[j]]
                nummer = [i,j]
                #print(nummer)
                # row = average_calculater(current_path,gemiddelde_path,structuur,nummer)
                # rot = get_rotation_references("R00_configs.csv")
                # plot_data(current_path,file_name,map,rot,row)
                

                ### Compensatie code ###
                # refs = get_all_references(base_dir)
                # compensation (data_path,write_path,structuur,nummer,refs)

                ### rotatie van momenten code ###
                # rot = get_rotation_references("R00_configs.csv")
                # moment_rotation(data_path,rot_write_path,structuur,nummer,rot)

                #fault_calculater(compensation_data_path,fault_write_path,structuur,nummer)
                #input(" ")
        if i==0:
            data = get_foutdata_structure(fault_write_path)
            plot_fout_per_meting(data)
            plot_fout_per_kwadrant(data)
                
        else:
             for k in range(start_k,3):
                  for j in range(len(pose_namen)):
                    file_name = f"Resultaten_fase_{fase[i]}_{armlengte_namen[k]}_{pose_namen[j]}.csv"
                    current_dir = os.path.dirname(os.path.abspath(__file__))
                    package_root = os.path.dirname(current_dir)
                    subfolder = os.path.join(
                        "doosan_experimenten",
                        map
                    )
                    current_path = os.path.join(package_root,subfolder,file_name)
                    structuur = [map, fase[i],pose_namen[j],armlengte_namen[k]]
                    nummer = [i,j,k]

                    # row = average_calculater(current_path,gemiddelde_path,structuur,nummer)
                    # rot = get_rotation_references("R00_configs.csv")
                    # plot_data(current_path,file_name,map,rot,row)

                    ### Compensatie code ###
                    # refs = get_all_references(base_dir)
                    # compensation (data_path,write_path,structuur,nummer,refs)
                    ### rotatie van momenten code ###
                    # rot = get_rotation_references("R00_configs.csv")
                    # moment_rotation(data_path,rot_write_path,structuur,nummer,rot)

                    fault_calculater(compensation_data_path,fault_write_path,structuur,nummer)
                   
                    #print(nummer)
                    #average_calculater(current_path,write_path,structuur,nummer)
                    #plot_data(current_path,file_name,map)
                    #input('enter')

if __name__ == "__main__":
    main()