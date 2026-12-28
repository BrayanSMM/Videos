# Biblioteca visual de MENTE FLASH STUDIO

El render busca automáticamente imágenes en estas carpetas:

```
public/images/
  episode-01/
    scene-01/
      shot-01.jpg
      shot-02.jpg
      shot-03.jpg
      shot-04.jpg
    scene-02/
      shot-01.jpg
      ...
  episode-02/
    ...
```

- Formato recomendado: JPG o WebP, vertical 9:16, 1080x1920.
- Se aceptan JPG, JPEG, PNG y WebP.
- Cada escena puede tener tantos planos como imágenes haya en su carpeta.
- Los planos se reparten automáticamente a lo largo de la duración de la escena.
- El orden es alfabético; usa nombres shot-01, shot-02, etc.
- Si no hay imágenes, el render usa el fondo de reserva y avisa en consola.

## Guía de planos

El archivo `series/visual-shot-plan.json` contiene 192 prompts (4 por escena) para los 12 episodios. Cada prompt incluye la narración correspondiente y un encuadre distinto. Mantén la descripción de continuidad de Daniel al generar o seleccionar imágenes.

## Coste cero

No se invoca ningún servicio de generación de imágenes de pago desde el render. Las imágenes deben estar disponibles localmente en esta biblioteca. El motor de vídeo no descarga imágenes de sitios externos ni consume créditos.


## Descargar imágenes gratuitas automáticamente (sin API ni créditos)

Desde la carpeta del proyecto, ejecuta en PowerShell:

```powershell
python scripts/download_free_images.py --episode 1
```

El script busca fotografías en Wikimedia Commons, filtra resultados por licencias abiertas habituales (CC0, dominio público, CC BY y CC BY-SA), descarga hasta cuatro imágenes por escena y crea un archivo `credits.json` con autor, licencia y enlace de origen. No usa servicios de generación de pago ni necesita una clave API.

Para otro episodio, cambia el número:

```powershell
python scripts/download_free_images.py --episode 2
```

**Importante:** los resultados son fotografías reales encontradas por palabras clave, no imágenes generadas ni una recreación consistente de Daniel. Revisa visualmente las imágenes y los créditos/licencias de cada archivo antes de publicar. Wikimedia Commons advierte que las condiciones pueden variar por archivo y que hay que comprobarlas individualmente: https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia
