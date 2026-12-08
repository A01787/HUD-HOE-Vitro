# HUD holográfico para Vitro

El proyecto simula un HUD a 550 nm con un elemento óptico holográfico (HOE). El montaje calcula la huella del proyector (PGU) sobre el HOE y la formación del patrón «180» en la retina del modelo de ojo.

## Abrir y recalcular el modelo en Speos

1. Descargar el repositorio completo y extraerlo en una carpeta local.
2. Dentro de `Speos/`, abrir `HUD_HOE_PGU_calibrado.scdocx.zip.001` con 7-Zip y elegir **Extraer aquí**. Ambas partes del archivo deben estar en esa carpeta. El modelo extraído queda junto a `SPEOS input files/` y `SPEOS output files/`.
3. Abrir el modelo en Ansys Speos 2026 R1 y seleccionar **Compute** en las simulaciones indicadas más abajo. El STEP separado solo se necesita para la recalibración por código.

Para la recalibración, extraer el ZIP del parabrisas dentro de `Reproduccion/Versiones_anteriores/`. Para reconstruir el montaje a partir del modelo base, extraer también el archivo dividido de `Reproduccion/Modelo/Speos/` desde su primera parte con 7-Zip. Los programas y datos que caben en el límite de subida se incluyen directamente en sus respectivas carpetas.

## Archivos de la entrega

| Ruta | Contenido |
| --- | --- |
| `Speos/HUD_HOE_PGU_calibrado.scdocx` | Modelo final con las dos simulaciones directas y geometría de Vitro incrustada. |
| `Speos/SPEOS input files/` | Fuentes de rayos. Las corridas finales usan `PGU_plano_550.ray` y `HOE_plano_550.ray`. Se conservan las demás fuentes del paquete final para mantener sus referencias. |
| `Speos/SPEOS output files/HUD_HOE_PGU_calibrado/` | Dos mapas de sensor XMP, sus trayectorias LPF y sus informes HTML. |
| `Zemax/` | Diseño óptico final `HUD_PGU_550nm.zmx` y su archivo de respaldo `HUD_PGU_550nm.ZDA`. |
| `Resultados/Vista_retina_Speos.png` | Vista del patrón retiniano de la corrida guardada. |
| `Reproduccion/Modelo/` | Scripts, datos y resultados de referencia de la calibración. Su ZMX de entrada tiene el mismo nombre que el diseño final y distinto contenido. Se conserva cada uno en su ruta. |

## Software y licencias

- Windows con Ansys Speos 2026 R1 sobre SpaceClaim y licencia habilitada para recalcular. Los informes guardados indican el kernel `2026.1.0.37510`. Los XMP se abren en el visor de resultados de Speos y los LPF en las herramientas de trayectorias de Speos.
- Zemax OpticStudio con licencia y catálogo SCHOTT disponible para revisar la prescripción ZMX. Abre el ZMX desde `Zemax/` o restaura el ZDA con la función de restauración de archivos de OpticStudio.
- Python 3.12 con NumPy, SciPy y Matplotlib para la calibración por código. `requirements.txt` registra las versiones verificadas. Un navegador y un visor de imágenes permiten consultar el HTML y PNG guardados.

## Ejemplo en Speos

1. Trabaja en una copia de `Speos/`. Conserva el modelo, `SPEOS input files/` y `SPEOS output files/` en su disposición actual.
2. Abre `HUD_HOE_PGU_calibrado.scdocx` en Speos. En el árbol de simulación, ejecuta **Compute** en `PGU_calibrado_a_HOE` y abre `Huella_incidente_calibrada`.
3. Ejecuta **Compute** en `HOE_calibrado_a_retina` y abre `Imagen_retiniana_180`. Compara el patrón con `Resultados/Vista_retina_Speos.png`.
4. Para consultar la corrida guardada, abre los HTML de `Speos/SPEOS output files/HUD_HOE_PGU_calibrado/`. Cada informe enlaza a su XMP y a su fuente de rayos. La segunda simulación lee la fuente de rayos ya difractados `HOE_plano_550.ray`.

## Ejemplo de calibración por código

El ejemplo utiliza el STEP extraído en `Reproduccion/Versiones_anteriores/`. El script lee ese archivo, el ZMX de `Reproduccion/Modelo/Diseno_PGU_550nm/` y `PGU_180_precalculado.ray` de `Reproduccion/Modelo/Speos/SPEOS input files/`. Desde la raíz del proyecto ejecuta:

```powershell
py -m pip install -r requirements.txt
py Reproduccion/Modelo/PGU_calibrado/Calibrar_PGU.py
```

La ejecución escribe `PGU_plano_550.ray`, `HOE_plano_550.ray`, `calibracion.json` y `Retina_180.png` junto al script. El JSON y el PNG incluidos son referencias y se sobrescriben en la copia de ejecución. El ejemplo geométrico de referencia registra 16 800 rayos en la pupila central de 4 mm y en la retina, con 3 600 para el 1, 6 800 para el 8 y 6 400 para el 0. El radio máximo de impacto en pupila es de aproximadamente 1,10 mm y el plano virtual objetivo está a 2 m.

En la comprobación con Python se reprodujeron los conteos. La fuente PGU regenerada coincidió byte a byte con la guardada. La fuente HOE regenerada tuvo un SHA-256 distinto. Usa las fuentes originales de `Speos/SPEOS input files/` para repetir la corrida con exactamente las mismas entradas.

`Calcular_PGU_calibrado.py` conserva el flujo de construcción en el editor de scripts de SpaceClaim/Speos con la API V261. Parte del modelo anterior `HUD_HOE_sobre_vidrio.scdocx`, incluido comprimido en `Reproduccion/Modelo/Speos/`. Espera la carpeta `PGU_calibrado/` al mismo nivel que la carpeta `Speos/` del modelo base. Coloca ahí el JSON de referencia y copia las dos fuentes originales de `Speos/SPEOS input files/` de esta entrega, cuyos SHA-256 coinciden con el JSON  de referencia. El script crea el modelo final junto al base si el archivo de destino está libre. El modelo final proporcionado permite ejecutar las corridas sin reconstruir el montaje.

La prueba geométrica cubre la pupila central. La caracterización del eyebox, la eficiencia de difracción y la validación experimental del brillo quedan fuera de estos resultados.
