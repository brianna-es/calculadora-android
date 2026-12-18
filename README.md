# Calculadora Android

## Crear el APK desde GitHub

1. Crea un repositorio nuevo en GitHub.
2. Sube el contenido de esta carpeta, respetando la ruta `.github/workflows/build.yml`.
3. En GitHub abre la pestaña **Actions**.
4. Selecciona **Build Android APK** y pulsa **Run workflow**. También se ejecuta al subir cambios a la rama `main`.
5. Espera a que el proceso termine con una marca verde.
6. Entra en la ejecución y, en **Artifacts**, descarga `apk-digital`.
7. Descomprime el archivo descargado e instala el `.apk` en tu teléfono Android. Si Android lo solicita, permite instalar aplicaciones desde esa fuente.

## Archivos importantes

- `main.py`: código de la calculadora.
- `buildozer.spec`: configuración para generar el APK.
- `calcu.png`: icono y pantalla de inicio.
- `.github/workflows/build.yml`: automatización de GitHub Actions.

El historial se guarda en el almacenamiento privado de la aplicación en Android.
