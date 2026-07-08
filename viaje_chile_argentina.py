import requests
from tabulate import tabulate

def obtener_coordenadas(ciudad):
    """Obtiene latitud y longitud de una ciudad usando OpenStreetMap"""
    url = f"https://nominatim.openstreetmap.org/search?q={ciudad}&format=json&limit=1"
    headers = {'User-Agent': 'ExamenTransversalDRY7122/1.0'}
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200 and len(response.json()) > 0:
            data = response.json()[0]
            return float(data['lat']), float(data['lon']), data['display_name']
    except Exception as e:
        print(f"Error al buscar la ciudad {ciudad}: {e}")
    return None

def obtener_ruta(lon1, lat1, lon2, lat2, transporte):
    """Calcula distancia y duración usando Project OSRM"""
    # Mapeo de transporte a los perfiles de OSRM
    perfiles = {
        "1": "driving",   # Auto
        "2": "bike",      # Bicicleta
        "3": "foot"       # Caminando
    }
    perfil = perfiles.get(transporte, "driving")
    
    url = f"http://router.project-osrm.org/route/v1/{perfil}/{lon1},{lat1};{lon2},{lat2}?overview=false"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            if "routes" in data and len(data["routes"]) > 0:
                # OSRM entrega la distancia en metros y el tiempo en segundos
                distancia_km = data["routes"][0]["distance"] / 1000
                duracion_segundos = data["routes"][0]["duration"]
                return distancia_km, duracion_segundos
    except Exception as e:
        print(f"Error al calcular la ruta: {e}")
    return None

def formato_duracion(segundos):
    """Convierte segundos a un formato legible de Horas y Minutos"""
    horas = int(segundos // 3600)
    minutos = int((segundos % 3600) // 60)
    if horas > 0:
        return f"{horas} horas y {minutos} minutos"
    return f"{minutos} minutos"

def main():
    print("====================================================")
    print("  Calculador de Viajes Chile - Argentina (DRY7122)  ")
    print("====================================================\n")

    while True:
        print("--- Nueva Consulta (Presione 's' en cualquier momento para salir) ---")
        origen = input("Ciudad de Origen: ").strip()
        if origen.lower() == 's': break
        
        destino = input("Ciudad de Destino: ").strip()
        if destino.lower() == 's': break
        
        print("\nSeleccione el medio de transporte:")
        print("1. Auto / Vehículo")
        print("2. Bicicleta")
        print("3. Caminando")
        transporte = input("Opción (1/2/3): ").strip()
        if transporte.lower() == 's': break
        if transporte not in ["1", "2", "3"]:
            print("Opción inválida. Se seleccionará 'Auto' por defecto.\n")
            transporte = "1"

        medios_texto = {"1": "en auto", "2": "en bicicleta", "3": "a pie"}
        
        print("\n[+] Buscando ubicaciones y calculando ruta óptima...")
        
        # 1. Obtener Coordenadas
        coord_origen = obtener_coordenadas(origen)
        coord_destino = obtener_coordenadas(destino)
        
        if not coord_origen or not coord_destino:
            print("[-] No se pudieron encontrar una o ambas ciudades. Intente especificando más (ej: 'Santiago, Chile').\n")
            continue
            
        lat1, lon1, nombre_origen = coord_origen
        lat2, lon2, nombre_destino = coord_destino
        
        # 2. Obtener Distancia y Duración de la API de enrutamiento
        resultado = obtener_ruta(lon1, lat1, lon2, lat2, transporte)
        
        if not resultado:
            print("[-] No se pudo calcular una ruta terrestre entre estos dos puntos.\n")
            continue
            
        distancia_km, duracion_segundos = resultado
        distancia_millas = distancia_km * 0.621371
        tiempo_legible = formato_duracion(duracion_segundos)
        
        # 3. Mostrar Resultados con Tabulate
        datos_tabla = [
            ["Distancia (Km)", f"{distancia_km:.2f} km"],
            ["Distancia (Millas)", f"{distancia_millas:.2f} mi"],
            ["Duración Estimada", tiempo_legible]
        ]
        
        print("\n" + tabulate(datos_tabla, headers=["Métrica", "Valor"], tablefmt="fancy_grid") + "\n")
        
        # 4. Narrativa del Viaje
        print("=== NARRATIVA DEL VIAJE ===")
        print(f"Tu aventura comenzará en {nombre_origen}.")
        print(f"Te desplazarás {medios_texto[transporte]} cruzando fronteras rumbo a tu destino final en {nombre_destino}.")
        print(f"El trayecto total comprende un recorrido de {distancia_km:.2f} kilómetros ({distancia_millas:.2f} millas),")
        print(f"completando una duración aproximada de viaje de {tiempo_legible}.\n")
        print("============================\n")

    print("\n¡Gracias por utilizar el calculador de viajes! Examen finalizado.")

if __name__ == "__main__":
    main()
