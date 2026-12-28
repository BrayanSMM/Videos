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
