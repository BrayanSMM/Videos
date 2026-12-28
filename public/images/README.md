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


## Descargar imágenes gratuitas automáticamente (sin API key ni créditos)

El descargador utiliza la API pública de **Openverse**, un buscador de imágenes con licencias abiertas. Admite consultas anónimas gratuitas con límites de uso; no requiere clave API para un uso moderado. Consulta la documentación oficial: https://api.openverse.org/v1/

Desde PowerShell, en la carpeta del proyecto:

```powershell
python scripts/download_free_images.py --episode 1
```

Para otro episodio, cambia el número. El programa intenta descargar hasta cuatro imágenes por escena y guarda autor, licencia y enlace de origen en `credits.json`.

El filtro prioriza licencias CC0, dominio público, CC BY y CC BY-SA aptas para uso comercial. Aun así, revisa cada ficha original, la atribución y las condiciones antes de publicar. No se garantiza que todas las imágenes representen exactamente lo narrado ni que mantengan el mismo rostro del protagonista.
