# Traceroute Visualizer

Un script simple que hace exactamente lo que dice, ejecuta traceroute y dibuja el resultado.

## Por qué existe esto

Cuando aprendí como funciona traceroute me pareció interesante ver los saltos que hace un paquete para llegar a su destino. Sí, es bastante obvio mirarlo en la terminal, pero quería ver si podía visualizarlo como un grafo donde se vean las rutas paralelas que puede tomar.

No es nada sofisticado. Es un script de python que:
1. Corre `traceroute -n` contra un dominio
2. Parsea la salida y arma una matriz de 3 rutas (traceroute envía 3 probes por hop)
3. Colapsa los hops sin respuesta consecutivos para que no se vea feo
4. Dibuja todo con networkx y matplotlib

## Dependencias

```
matplotlib
networkx
```

Y obviamente necesitas tener `traceroute` instalado en tu sistema:

```bash
# debian/ubuntu
sudo apt install traceroute

# fedora
sudo dnf install traceroute

# arch
sudo pacman -S traceroute
```

## Instalación

```bash
pip install -r requirements.txt
```

## Uso

```bash
python3 tracerouter.py [dominio]
```

El script imprime las rutas en la terminal y genera un archivo `traceroute_graph.png` con el grafo.

## Ejemplo de output

```
ejecutando traceroute a [dominio]

hops detectados: 15

rutas parseadas:
  ruta 1: 192.168.1.1 -> 10.0.0.1 -> *** x3 -> 72.14.237.168 -> ...
  ruta 2: 192.168.1.1 -> 10.0.0.1 -> *** x3 -> 142.251.247.222 -> ...
  ruta 3: 192.168.1.1 -> 10.0.0.1 -> *** x3 -> 72.14.239.240 -> ...

guardado en traceroute_graph.png
```

El grafo muestra cada hop como un nodo, los nodos teal claro son IPs que respondieron, los teal oscuro son hops sin respuesta.

## Notas

- Los asteriscos consecutivos se colapsan (por ejemplo, `*** x5` significa 5 hops sin respuesta seguidos)
- Cuando un hop tiene multiples IPs (porque los probes fueron a distintos routers), cada ruta muestra una IP diferente
- El script usa `-n` para no resolver DNS y que sea mas rápido
