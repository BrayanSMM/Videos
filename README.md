# MENTE FLASH STUDIO

Base inicial de un generador local de YouTube Shorts verticales con React y Remotion.

## Objetivo
- Vídeo vertical 1080x1920 a 30 FPS.
- Animaciones y escenas programadas con React.
- Renderizado MP4 en el ordenador local.
- Arquitectura preparada para añadir guiones con IA local, voz, subtítulos y música con licencias adecuadas.
- Presupuesto objetivo: 0 €.

## Requisitos
- Node.js LTS y npm.
- Windows 10/11 recomendado.
- 16 GB de RAM son suficientes para empezar con composiciones sencillas.

## Primer arranque
Desde la carpeta del proyecto:

```bash
npm install
npm run studio
```

Para generar el vídeo de demostración:

```bash
npm run render:demo
```

El MP4 se guardará en `output/mente-flash-demo.mp4`.

## Estado
Fase 1: estructura base de Remotion y composición vertical de demostración.
Siguientes fases: entrada de guion estructurado, voz local, subtítulos sincronizados, selección de recursos con licencia, automatización Python y validación de renders.

## Costes y licencias
Este repositorio no integra servicios de pago ni claves API. Antes de publicar o monetizar, se revisarán las licencias de cada dependencia, modelo de voz, música, tipografía y recurso audiovisual.
