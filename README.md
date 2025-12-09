# El Levantador de Proyectos

Aplicación de escritorio para gestionar y ejecutar múltiples proyectos simultáneamente.

## Características

- ✨ Interfaz gráfica intuitiva con tema oscuro
- 🚀 Soporte para proyectos **Maven** (Spring Boot) y **Angular**
- 🎯 Detección automática del tipo de proyecto
- 🔧 Configuraciones especiales para servicios Config y Eureka
- 📊 Indicadores de estado visual (online/starting/offline)
- 📝 Consola integrada con logs en tiempo real
- ⚡ Ejecución individual o masiva de proyectos
- 💾 Persistencia de configuración

## Requisitos

- Python 3.12+
- Maven (para proyectos Spring Boot)
- Angular CLI (para proyectos Angular)
- ttkbootstrap

## Instalación

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # En Linux/Mac
# o
venv\Scripts\activate  # En Windows

# Instalar dependencias
pip install ttkbootstrap
```

## Uso

### Ejecutar desde código fuente
```bash
python levantador.py
```

### Generar ejecutable
```bash
pip install pyinstaller
pyinstaller levantador.spec
# El ejecutable estará en dist/levantador
```

## Configuraciones Especiales

- **Config Server**: Se ejecuta automáticamente en el puerto 8888
- **Eureka Server**: Se ejecuta automáticamente en el puerto 8761

## Tipos de Proyecto Soportados

### Maven (Spring Boot)
Detecta proyectos con `pom.xml` y ejecuta:
```bash
mvn spring-boot:run
```

### Angular
Detecta proyectos con `package.json` que contengan `@angular/core` y ejecuta:
```bash
ng serve
```

## Estructura del Proyecto

```
Levantador/
├── levantador.py          # Código principal
├── levantador.spec        # Configuración de PyInstaller
├── .levantador_config.json # Configuración (oculto, generado automáticamente)
└── .gitignore
```

## Licencia

MIT
