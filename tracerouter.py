#!/usr/bin/env python3
import subprocess
import sys
import re
import matplotlib.pyplot as plt
import networkx as nx

# paleta (https://coolors.co/palette/020708-0f333a-0e2c32-236370-558189-071013)
FONDO = "#0A0A0F"
NODO_IP = "#2E7A8A"
NODO_TIMEOUT = "#1A3A4A"
COLOR_EDGE = "#5A9AAA"
COLOR_TEXTO = "#FFFFFF"
COLOR_BORDE = "#5A9AAA"


def ejecutar_traceroute(target):
    try:
        print("ejecutando traceroute a " + target)
        resultado = subprocess.run(
            ['traceroute', '-n', target],
            capture_output=True,
            text=True,
            timeout=180
        )
        return resultado.stdout
    except subprocess.TimeoutExpired:
        print("timeout: el traceroute tardo demasiado")
        return ""
    except Exception as e:
        print("error: " + str(e))
        return ""


def parsear_traceroute(output):
    lineas = output.strip().split('\n')
    parseado = []
    
    # saltar la primera linea (header)
    i = 1
    while i < len(lineas):
        linea = lineas[i]
        partes = linea.split()
        
        # verificar que la linea tenga contenido y empiece con numero
        if len(partes) == 0:
            i = i + 1
            continue
        if not partes[0].isdigit():
            i = i + 1
            continue
        
        # verificar si es un hop sin respuesta
        resto_linea = ' '.join(partes[1:])
        if resto_linea.strip() == '* * *':
            parseado.append(['***'])
            i = i + 1
            continue
        
        # extraer solo las IPs, ignora asteriscos individuales
        ips = []
        j = 1
        while j < len(partes):
            parte = partes[j]
            
            # IP sin parentesis
            es_ip = re.match(r'^\d+\.\d+\.\d+\.\d+$', parte)
            if es_ip:
                if parte not in ips:
                    ips.append(parte)
                j = j + 1
                continue
            
            # IP con parentesis
            es_ip_con_parentesis = re.match(r'^\(\d+\.\d+\.\d+\.\d+\)$', parte)
            if es_ip_con_parentesis:
                ip = parte[1:-1]
                if ip not in ips:
                    ips.append(ip)
                j = j + 1
                continue
            
            j = j + 1
        
        if len(ips) > 0:
            parseado.append(ips)
        else:
            parseado.append(['***'])
        
        i = i + 1
    
    return parseado


def build_rutas(parseado):
    # matriz de 3 rutas paralelas
    rutas = [[], [], []]
    
    i = 0
    while i < len(parseado):
        items = parseado[i]
        
        if items == ['***']:
            # hop sin respuesta
            rutas[0].append('***')
            rutas[1].append('***')
            rutas[2].append('***')
        elif len(items) >= 3:
            rutas[0].append(items[0])
            rutas[1].append(items[1])
            rutas[2].append(items[2])
        elif len(items) == 2:
            rutas[0].append(items[0])
            rutas[1].append(items[1])
            rutas[2].append(items[1])
        elif len(items) == 1:
            rutas[0].append(items[0])
            rutas[1].append(items[0])
            rutas[2].append(items[0])
        
        i = i + 1
    
    return rutas


def colapsar_no_response(rutas):
    # colapsa hops *** consecutivos
    colapsado = []
    
    col = 0
    while col < 3:
        valores_col = rutas[col]
        procesado = []
        i = 0
        
        while i < len(valores_col):
            if valores_col[i] == '***':
                contador = 1
                j = i + 1
                while j < len(valores_col):
                    if valores_col[j] == '***':
                        contador = contador + 1
                        j = j + 1
                    else:
                        break
                
                if contador > 1:
                    procesado.append('*** x' + str(contador))
                else:
                    procesado.append('***')
                i = j
            else:
                procesado.append(valores_col[i])
                i = i + 1
        
        colapsado.append(procesado)
        col = col + 1
    
    return colapsado


def graficar_rutas(colapsado, target):
    # igualar longitudes
    largo_max = 0
    i = 0
    while i < len(colapsado):
        if len(colapsado[i]) > largo_max:
            largo_max = len(colapsado[i])
        i = i + 1
    
    i = 0
    while i < len(colapsado):
        while len(colapsado[i]) < largo_max:
            colapsado[i].append('***')
        i = i + 1
    
    # capas por posicion
    capas = []
    i = 0
    while i < largo_max:
        unicos = []
        col = 0
        while col < 3:
            val = colapsado[col][i]
            if val not in unicos:
                unicos.append(val)
            col = col + 1
        capas.append(unicos)
        i = i + 1
    
    # grafo
    G = nx.DiGraph()
    pos = {}
    tipos_nodo = {}
    espacio_x = 6.0
    espacio_y = 1.2
    
    i = 0
    while i < len(capas):
        capa = capas[i]
        j = 0
        while j < len(capa):
            val = capa[j]
            nodo = (i, j)
            G.add_node(nodo, label=val)
            
            # determinar tipo de nodo
            if '***' in str(val):
                tipos_nodo[nodo] = 'timeout'
            else:
                tipos_nodo[nodo] = 'normal'
            
            y = -(len(capa) - 1) * espacio_y / 2 + j * espacio_y
            pos[nodo] = (i * espacio_x, y)
            j = j + 1
        i = i + 1
    
    # aristas
    i = 0
    while i < len(capas) - 1:
        col = 0
        while col < 3:
            val_origen = colapsado[col][i]
            val_destino = colapsado[col][i + 1]
            idx_origen = capas[i].index(val_origen)
            idx_destino = capas[i + 1].index(val_destino)
            G.add_edge((i, idx_origen), (i + 1, idx_destino))
            col = col + 1
        i = i + 1
    
    # parametros de tamano
    tamano_nodo = 3000
    tamano_fuente = 6
    
    ancho_fig = len(capas) * 3.5
    if ancho_fig < 18:
        ancho_fig = 18
    alto_fig = 6
    fig, ax = plt.subplots(figsize=(ancho_fig, alto_fig))
    
    fig.patch.set_facecolor(FONDO)
    ax.set_facecolor(FONDO)
    
    # separar nodos por tipo
    nodos_normales = []
    nodos_timeout = []
    for nodo in G.nodes():
        if tipos_nodo[nodo] == 'normal':
            nodos_normales.append(nodo)
        else:
            nodos_timeout.append(nodo)
    
    # dibujar aristas
    nx.draw_networkx_edges(
        G, pos,
        edge_color=COLOR_EDGE,
        width=2,
        alpha=0.85,
        arrows=True,
        arrowsize=15,
        arrowstyle='-|>',
        connectionstyle='arc3,rad=0.08',
        node_size=tamano_nodo,
        ax=ax
    )
    
    # nodos normales
    if len(nodos_normales) > 0:
        nx.draw_networkx_nodes(
            G, pos,
            nodelist=nodos_normales,
            node_size=tamano_nodo,
            node_color=NODO_IP,
            edgecolors=COLOR_BORDE,
            linewidths=2,
            alpha=0.95,
            node_shape='o',
            ax=ax
        )
    
    # nodos timeout
    if len(nodos_timeout) > 0:
        nx.draw_networkx_nodes(
            G, pos,
            nodelist=nodos_timeout,
            node_size=tamano_nodo,
            node_color=NODO_TIMEOUT,
            edgecolors=COLOR_BORDE,
            linewidths=2,
            alpha=0.95,
            node_shape='o',
            ax=ax
        )
    
    # labels
    labels = nx.get_node_attributes(G, "label")
    nx.draw_networkx_labels(
        G, pos,
        labels=labels,
        font_size=tamano_fuente,
        font_color=COLOR_TEXTO,
        font_weight='bold',
        font_family='monospace',
        ax=ax
    )
    
    margen = 3
    ax.set_xlim(-margen, len(capas) * espacio_x)
    ax.set_ylim(-2.5, 2.5)
    ax.axis('off')
    
    plt.tight_layout()
    plt.savefig(
        "traceroute_graph.png",
        facecolor=FONDO,
        bbox_inches="tight",
        dpi=200,
        pad_inches=0.2
    )
    print("guardado en traceroute_graph.png")
    plt.show()


def imprimir_rutas(rutas):
    print("")
    print("rutas parseadas:")
    i = 0
    while i < len(rutas):
        ruta = rutas[i]
        
        # construir camino manualmente
        camino = ""
        j = 0
        while j < len(ruta):
            if j > 0:
                camino = camino + " -> "
            camino = camino + ruta[j]
            j = j + 1
        
        print("  ruta " + str(i + 1) + ": " + camino)
        i = i + 1
    print("")


# ejecucion
if len(sys.argv) != 2:
    print("uso: python3 tracerouter.py <dominio>")
    print("ejemplo: python3 tracerouter.py google.cl")
    sys.exit(1)

target = sys.argv[1]

# paso 1: ejecutar traceroute
output = ejecutar_traceroute(target)
if output == "":
    print("no se pudo obtener el traceroute")
    sys.exit(1)

# paso 2: parsear output
parseado = parsear_traceroute(output)
print("")
print("hops detectados: " + str(len(parseado)))

# paso 3: build las 3 rutas (la matriz)
rutas = build_rutas(parseado)
imprimir_rutas(rutas)

# paso 4: colapsar hops sin respuesta y graficar
colapsado = colapsar_no_response(rutas)
graficar_rutas(colapsado, target)