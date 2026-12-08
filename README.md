# HUD holográfico para Vitro

El proyecto simula una pantalla de visualización frontal (HUD) a 550 nm. La primera simulación calcula la huella de la unidad de proyección (PGU) sobre el elemento óptico holográfico (HOE). La segunda propaga los rayos difractados por el modelo de ojo para obtener la imagen del patrón «180» en la retina.

## Alcance del repositorio

Los archivos disponibles permiten revisar el diseño en Zemax, consultar los resultados de ambas simulaciones y verificar las fuentes de rayos utilizadas. **La reproducción completa requiere acceso autorizado a la geometría de Vitro.** El equipo carece de autorización para distribuir el archivo STEP del parabrisas y el modelo de Speos que incorpora esa geometría. Por este motivo, ambos archivos quedan fuera del repositorio.

## Archivos disponibles

| Ruta | Contenido |
| --- | --- |
| `Zemax/` | Diseño final `HUD_PGU_550nm.zmx` y archivo asociado `HUD_PGU_550nm.ZDA`. La revisión del diseño requiere Zemax OpticStudio con licencia y el catálogo SCHOTT. |
| `Speos/SPEOS input files/` | Fuentes de rayos. La simulación de la huella utiliza `PGU_plano_550.ray` y la simulación retiniana utiliza `HOE_plano_550.ray`. |
| `Speos/SPEOS output files/HUD_HOE_PGU_calibrado/` | Informes HTML, mapas de sensor XMP y archivos de trayectorias LPF de ambas simulaciones. |
| `Resultados/Vista_retina_Speos.png` | Imagen retiniana obtenida en Speos. |
| `Reproduccion/Modelo/` | Scripts de calibración, fuente de referencia, prescripción Zemax de entrada y resultados de referencia. La prescripción utilizada por el script se encuentra en `Diseno_PGU_550nm/` y difiere del diseño final de `Zemax/`. |

## Consulta y verificación con los archivos disponibles

La [imagen retiniana](Resultados/Vista_retina_Speos.png) muestra el patrón obtenido. Tras descargar el repositorio, los dos informes HTML pueden abrirse en un navegador. Cada informe enlaza a la fuente de rayos y al mapa de su sensor mediante rutas relativas. Los mapas XMP y las trayectorias LPF se consultan en Speos.

El siguiente ejemplo de PowerShell comprueba que las dos fuentes de rayos coinciden con las registradas en la calibración. Se ejecuta desde la raíz del repositorio y solo utiliza archivos incluidos en la entrega.

```powershell
$referencia = Get-Content -Raw 'Reproduccion/Modelo/PGU_calibrado/calibracion.json' | ConvertFrom-Json
(Get-FileHash 'Speos/SPEOS input files/PGU_plano_550.ray' -Algorithm SHA256).Hash -eq $referencia.fuente_pgu
(Get-FileHash 'Speos/SPEOS input files/HOE_plano_550.ray' -Algorithm SHA256).Hash -eq $referencia.salida_hoe
```

El resultado esperado es `True` en ambas líneas. Esta comprobación verifica la identidad de los archivos usados como entrada. Los conteos guardados corresponden a 16 800 rayos en la pupila central de 4 mm y en la retina. De ellos, 3 600 forman el dígito «1», 6 800 el «8» y 6 400 el «0». El radio máximo de impacto en la pupila es de 1,10 mm para un plano virtual objetivo a 2 m.

## Reproducción completa con acceso autorizado

**Calibración en Python.** El cálculo requiere Python 3.12, las dependencias de `requirements.txt` y el STEP original en `Reproduccion/Versiones_anteriores/CADsocio formador optica IFI.stp`. El script lee también la prescripción Zemax de entrada y la fuente `PGU_180_precalculado.ray`. Con estos archivos en sus rutas, la calibración se ejecuta desde la raíz de una copia de trabajo.

```powershell
py -m pip install -r requirements.txt
py Reproduccion/Modelo/PGU_calibrado/Calibrar_PGU.py
```

El script genera las dos fuentes calibradas y actualiza `calibracion.json` y `Retina_180.png` junto al script. En la verificación con el STEP original se reprodujeron los conteos por dígito. La fuente PGU regenerada coincidió byte a byte con la guardada. La fuente HOE regenerada presentó un SHA-256 distinto. Las fuentes de la corrida de referencia se conservan en `Speos/SPEOS input files/`.

**Simulaciones en Speos.** El montaje requiere Windows, Ansys Speos 2026 R1 sobre SpaceClaim con licencia y el archivo restringido `Speos/HUD_HOE_PGU_calibrado.scdocx`, junto a las carpetas de entradas y salidas. En el árbol del modelo, la opción **Compute** de `PGU_calibrado_a_HOE` calcula `Huella_incidente_calibrada`. La misma opción en `HOE_calibrado_a_retina` calcula `Imagen_retiniana_180`. El script `Calcular_PGU_calibrado.py` documenta la construcción del montaje a partir del modelo base restringido `HUD_HOE_sobre_vidrio.scdocx`.

La simulación evalúa la formación geométrica del patrón para una pupila central. El estudio del rango de posiciones del ojo (eyebox), la eficiencia de difracción y la validación experimental del brillo quedan fuera del alcance de estos resultados.
