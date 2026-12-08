# Diseño y simulación de un HUD mediante un elemento óptico holográfico (HOE) – Vitro

## Descripción del proyecto

El proyecto consiste en el diseño y simulación de un sistema Head-Up Display (HUD) mediante un elemento óptico holográfico colocado sobre un parabrisas automotriz. Su objetivo es proyectar información visual en el campo de visión del conductor.

El diseño óptico se desarrolló en Zemax OpticStudio, mientras que la integración geométrica y la simulación de la propagación de la luz se realizaron en Ansys Speos.

La simulación se divide en dos etapas:

1. Propagación de la luz desde la unidad de generación de imagen (PGU) hasta el HOE.
2. Propagación de la luz desde el combinador óptico equivalente hasta la posición del ojo del conductor.

## Requisitos de software y licencias

| Software | Aplicación | Licencia |
|---|---|---|
| Ansys Zemax OpticStudio | Diseño óptico del HOE | Ansys |
| Ansys Speos | Simulación óptica tridimensional | Ansys |
| Ansys SpaceClaim | Manipulación de geometrías y ejecución de scripts | Ansys |
| Python integrado en Ansys | Automatización de simulaciones | Incluido en el entorno correspondiente |

Se requiere una licencia vigente de los programas utilizados. Los instaladores y las licencias no se incluyen en este repositorio.

## Dependencias

- Modelo óptico del HOE en formato `.zmx`.
- Geometría CAD del parabrisas proporcionado por Vitro.
- Proyectos de simulación en formato `.scdocx`.
- Archivos de fuentes de rayos en formato `.ray`.
- API de automatización de SpaceClaim y Speos.
- Archivos de entrada asociados a las simulaciones.

Los scripts deben ejecutarse desde el entorno de scripting compatible de Ansys, no directamente desde una instalación convencional de Python.

## Parámetros de entrada

| Parámetro | Valor |
|---|---|
| Longitud de onda de diseño | 550 nm |
| Apertura del HOE en Zemax | 28 mm |
| Distancia objetivo de la imagen virtual | 2 m |
| Imagen proyectada | 180 |
| Posición del conductor | Lado izquierdo |
| Geometría del parabrisas | CAD proporcionado por Vitro |

La posición del ojo y la configuración geométrica se encuentran definidas en los modelos de simulación.

## Instrucciones de ejecución

### 1. Preparación

Descargar el contenido completo del repositorio y mantener la estructura original de las carpetas para conservar las referencias entre archivos.

### 2. Diseño óptico en Zemax

1. Abrir Zemax OpticStudio.
2. Cargar el archivo `HUD_Volume_HOE.zmx`.
3. Revisar la configuración de la superficie holográfica.
4. Verificar la longitud de onda y las condiciones de diseño.
5. Visualizar el comportamiento óptico mediante las herramientas de análisis de Zemax.

### 3. Simulación en Speos

1. Abrir Ansys Speos.
2. Cargar el modelo final del HUD.
3. Verificar que los archivos de entrada se encuentren correctamente vinculados.
4. Localizar las simulaciones ópticas en el árbol de componentes.
5. Seleccionar la simulación correspondiente.
6. Ejecutar la opción Compute.
7. Abrir los resultados obtenidos.

### 4. Ejecución de scripts

Los scripts permiten automatizar la generación de fuentes de rayos, componentes geométricos y configuraciones de simulación.

- `Crear_Imagen_180.py`: genera la fuente de rayos correspondiente a la imagen proyectada.
- `Recorrido_PGU_Ojo.py`: configura una simulación para estudiar el recorrido óptico central entre el proyector, el combinador equivalente y el ojo del conductor.

## Ejemplo reproducible

Para reproducir la proyección de la imagen 180:

1. Abrir el proyecto `HUD_180_Imagen.scdocx`.
2. Comprobar la disponibilidad del archivo `HUD_180_Imagen.ray` dentro de la carpeta de archivos de entrada.
3. Verificar que la fuente, el combinador óptico y el sensor correspondiente al ojo estén habilitados.
4. Ejecutar las simulaciones de propagación de luz.
5. Abrir los resultados de los sensores.
6. Comparar la distribución de luz obtenida con los resultados de referencia incluidos en el repositorio.

## Resultados de salida

Los principales resultados del proyecto son:

- Modelo óptico del HOE.
- Modelo tridimensional del sistema HUD.
- Distribución espacial de la luz incidente sobre el HOE.
- Visualización de la imagen 180.
- Trayectorias ópticas del sistema.
- Distribuciones de irradiancia registradas por los sensores.

## Alcances y limitaciones

La simulación permite estudiar la viabilidad óptica y geométrica del sistema HUD bajo las condiciones establecidas. En las configuraciones que utilizan un combinador óptico equivalente, la propagación simulada representa una aproximación al comportamiento del HOE.

Los resultados no constituyen una validación experimental del holograma fabricado ni una caracterización completa de su eficiencia de difracción, respuesta espectral o tolerancias angulares.

## Autores

Proyecto académico desarrollado por estudiantes de Ingeniería Física del Tecnológico de Monterrey en colaboración con Vitro.
