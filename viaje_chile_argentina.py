import requests
import math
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
    except Exception:
        pass
    return None

def calcular_haversine(lat1, lon1, lat2, lon2):
    """Calcula la distancia en línea recta entre dos coordenadas (Fórmula de Haversine)"""
    R = 6371.0 # Radio de la Tierra en kilómetros
    
    rad_lat1 = math.radians(lat1)
    rad_lon1 = math.radians(lon1)
    rad_lat2 = math.radians(lat2)
    rad_lon2 = math.radians(lon2)
    
    dlon = rad_lon2 - rad_lon1
    dlat = rad_lat2 - rad_lat1
    
    a = math.sin(dlat / 2)**2 + math.cos(rad_lat1) * math.cos(rad_lat2) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    return R * c

def obtener_ruta(lon1, lat1, lon2, lat2, transporte):
    """Intenta obtener ruta por OSRM; si falla, calcula distancia Haversine"""
    perfiles = {"1": "driving", "2": "bike", "3": "foot"}
    perfil = perfiles.get(transporte, "driving")
    
    url = f"http://router.project-osrm.org/route/v1/{perfil}/{lon1},{lat1};{lon2},{lat2}?overview=false"
    try:
        response = requests.get(url, timeout=4)
        if response.status_code == 200:
            data = response.json()
            if "routes" in data and len(data["routes"]) > 0:
                distancia_km = data["routes"][0]["distance"] / 1000
                duracion_segundos = data["routes"][0]["duration"]
                return distancia_km, duracion_segundos
    except Exception:
        pass
    
    # Respaldo matemático infalible si falla la API de rutas
    distancia_linea_recta = calcular_haversine(lat1, lon1, lat2, lon2)
    distancia_estimada_km = distancia_linea_recta * 1.25 # Factor de ajuste de curvas
    
    velocidades = {"1": 90, "2": 15, "3": 5} 
    v_promedio = velocidades.get(transporte, 90)
    
    duracion_segundos = (distancia_estimada_km / v_promedio) * 3600
    return distancia_estimada_km, duracion_segundos

def formato_duracion(segundos):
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
            transporte = "1"

        medios_texto = {"1": "en auto", "2": "en bicicleta", "3": "a pie"}
        
        print("\n[+] Buscando ubicaciones y calculando ruta óptima...")
        
        coord_origen = obtener_coordenadas(origen)
        coord_destino = obtener_coordenadas(destino)
        
        if not coord_origen or not coord_destino:
            print("[-] No se pudieron encontrar una o ambas ciudades. Intente nuevamente.\n")
            continue
            
        lat1, lon1, nombre_origen = coord_origen
        lat2, lon2, nombre_destino = coord_destino
        
        distancia_km, duracion_segundos = obtener_ruta(lon1, lat1, lon2, lat2, transporte)
        distancia_millas = distancia_km * 0.621371
        tiempo_legible = formato_duracion(duracion_segundos)
        
        datos_tabla = [
            ["Distancia (Km)", f"{distancia_km:.2f} km"],
            ["Distancia (Millas)", f"{distancia_millas:.2f} mi"],
            ["Duración Estimada", tiempo_legible]
        ]
        
        print("\n" + tabulate(datos_tabla, headers=["Métrica", "Valor"], tablefmt="fancy_grid") + "\n")
        
        print("=== NARRATIVA DEL VIAJE ===")
        print(f"Tu aventura comenzará en {nombre_origen}.")
        print(f"Te desplazarás {medios_texto[transporte]} cruzando fronteras rumbo a tu destino final en {nombre_destino}.")
        print(f"El trayecto total comprende un recorrido estimado de {distancia_km:.2f} kilómetros ({distancia_millas:.2f} millas),")
        print(f"completando una duración aproximada de viaje de {tiempo_legible}.\n")
        print("============================\n")

    print("\n¡Gracias por utilizar el calculador de viajes! Examen finalizado.")

if __name__ == "__main__":
    main()
