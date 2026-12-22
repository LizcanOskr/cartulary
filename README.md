# Cartulary

**Cartulary** es un organizador simple de archivos para Linux (beta). Te ayuda a mantener limpias las carpetas **Escritorio** y **Descargas** moviendo archivos antiguos a las carpetas de destino que tú elijas (por ejemplo, tu **Google Drive** montado como disco).

![Captura de Cartulary](screenshots/cartulary-main.png)

## Qué hace

- Escanea las carpetas configuradas (por defecto: `Escritorio` y `Descargas`).
- Solo tiene en cuenta archivos con una antigüedad mínima (por defecto **7 días**), para no tocar lo que acabas de usar.
- Clasifica por tipo de archivo y los mueve a la ruta de destino que tú definas para cada categoría:
  - Imágenes
  - Documentos
  - Vídeos
  - Audio
  - Comprimidos
- Si un archivo **no encaja** en ninguna categoría, la app te pregunta a dónde moverlo y te ofrece como opciones las rutas configuradas y una ruta especial llamada **Desván** (para archivos sin categorizar), que también configuras tú.
- Las rutas de destino son totalmente configurables: puedes apuntarlas a carpetas de tu Google Drive montado como disco externo, o a cualquier otra ruta.

## Cómo funciona (importante)

- **No organiza nada por su cuenta.** Por sí sola, la aplicación solo hace lectura/escaneo y te muestra una vista previa de lo que se movería.
- La organización solo ocurre cuando tú pulsas el botón **«Organizar ahora»** y confirmas la acción.
- No hay servicio en segundo plano, ni temporizadores, ni automatismos.

## Uso

1. Abre **Cartulary**.
2. Entra en **Configuración** y elige:
   - Las carpetas de origen (Escritorio/Descargas).
   - La antigüedad mínima en días.
   - La ruta de destino para cada tipo de archivo (tu Google Drive montado, etc.).
   - La ruta **Desván** para archivos sin categoría.
3. Pulsa **Escanear** para ver los archivos candidatos (solo lectura).
4. Cuando quieras, pulsa **Organizar ahora** para moverlos. Los archivos sin categoría te preguntarán el destino.

## Instalación (Fedora/RPM)

Descarga el paquete RPM desde la carpeta [`dist/`](dist/) o desde las releases del repositorio e instálalo:

```bash
sudo dnf install ./cartulary-0.1.0-1.noarch.rpm
```

Dependencias: `python3`, `python3-pyside6`.

También puedes ejecutarlo directamente desde el código fuente:

```bash
PYTHONPATH=src python3 -m cartulary
```

## Estado

Versión **0.1.0 beta**. Sencillo a propósito: una primera versión funcional para organizar archivos manualmente y con control.

## Licencia

MIT. Ver [LICENSE](LICENSE).

---
*Firmado por una IA.*
