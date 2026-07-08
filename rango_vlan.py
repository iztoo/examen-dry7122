def verificar_vlan():
    try:
        vlan = int(input("Por favor, ingrese el número de VLAN a consultar: "))
        
        if 1 <= vlan <= 1005:
            print(f"La VLAN {vlan} corresponde al Rango Normal.")
        elif 1006 <= vlan <= 4094:
            print(f"La VLAN {vlan} corresponde al Rango Extendido.")
        elif vlan == 0 or vlan == 4095:
            print(f"La VLAN {vlan} es una VLAN reservada y no se puede utilizar.")
        else:
            print("Número de VLAN inválido. Debe estar entre 1 y 4094.")
            
    except ValueError:
        print("Error: Por favor, ingrese solo números enteros.")

if __name__ == "__main__":
    verificar_vlan()
