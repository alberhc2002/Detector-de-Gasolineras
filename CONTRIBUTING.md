# Guía de Contribución

## Requisitos Previos

- Python 3.7+
- Git
- Familiaridad con los procesos de ETL (Extract, Transform, Load)

## Proceso de Contribución

1. **Fork el repositorio**
   ```bash
   git clone https://github.com/tu-usuario/gasolineras-espana.git
   cd gasolineras-espana
   ```

2. **Crea una rama para tu feature**
   ```bash
   git checkout -b feature/nombre-descriptivo
   ```

3. **Haz tus cambios**
   - Sigue las convenciones de código del proyecto
   - Asegúrate de que el código está bien comentado
   - Mantén la estructura de carpetas existente

4. **Prueba tus cambios**
   ```bash
   python src/fetcher_gasolinera.py
   python src/wrangler_gasolineras.py
   ```

5. **Commit tus cambios**
   ```bash
   git commit -m "Descripción clara del cambio"
   ```

6. **Push a tu rama**
   ```bash
   git push origin feature/nombre-descriptivo
   ```

7. **Abre un Pull Request**
   - Describe los cambios realizados
   - Explica el motivo de los cambios
   - Incluye cualquier información relevante

## Estándares de Código

- Utiliza **snake_case** para variables y funciones
- Utiliza **PascalCase** para clases
- Incluye docstrings en funciones
- Máximo 100 caracteres por línea
- Usa type hints cuando sea posible

## Reporte de Problemas

Si encuentras un bug:
1. Verifica que no haya sido reportado previamente
2. Incluye todos los detalles necesarios:
   - Sistema operativo
   - Versión de Python
   - Mensaje de error completo
   - Pasos para reproducir el problema

## Preguntas o Dudas

Abre un issue con tu pregunta y alguien responderá lo antes posible.

¡Gracias por contribuir!
