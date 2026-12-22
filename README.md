# Mr.DoctorIA - AI-Powered Healthcare Automation System

## 🏥 Descripción del Proyecto

**Mr.DoctorIA** es un sistema inteligente diseñado para automatizar procesos clínicos en hospitales y clínicas. Utiliza inteligencia artificial para asistir a médicos y profesionales de la salud, mejorando la eficiencia operativa mientras mantiene estándares de seguridad y privacidad.

### Competencia
- **HSIL Hackathon 2026** - Building High-Value Health Systems Leveraging AI
- Harvard School of Public Health

### Objetivos Principales
✅ Automatizar procesos administrativos y clínicos  
✅ Mejorar toma de decisiones médicas con IA  
✅ Garantizar HIPAA compliance y privacidad de datos  
✅ Proporcionar interfaz intuitiva para médicos  
✅ Validar resultados con métricas clínicas robustas

---

## 📁 Estructura del Proyecto

```
Mr.DoctorIA/
├── backend/                 # API FastAPI y lógica de negocio
│   ├── app/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   ├── requirements.txt
│   └── main.py
├── frontend/                # Aplicación React
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── .env
├── ml_models/               # Pipelines de ML y modelos
│   ├── training/
│   ├── inference/
│   ├── datasets/
│   └── experiments/
├── tests/                   # Test suite completo
│   ├── unit/
│   ├── integration/
│   └── conftest.py
├── docs/                    # Documentación
│   ├── API.md
│   ├── ARCHITECTURE.md
│   ├── CLINICAL_VALIDATION.md
│   └── DEPLOYMENT.md
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🔧 Requisitos del Sistema

- **Python**: 3.9+
- **Node.js**: 16+
- **PostgreSQL**: 13+
- **Docker**: 20.10+

---

## 🚀 Inicio Rápido

### 1. Clonar repositorio
```bash
git clone <repo-url>
cd Mr.DoctorIA
```

### 2. Configurar variables de entorno
```bash
cp .env.example .env
# Editar .env con credenciales locales
```

### 3. Backend (FastAPI)
```bash
cd backend
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### 4. Frontend (React)
```bash
cd frontend
npm install
npm start
```

---

## 🎤 Dictado por voz

El micrófono del chat usa [faster-whisper](https://github.com/SYSTRAN/faster-whisper) en tu propio servidor. El audio no se guarda ni se envía a terceros, y el paciente revisa el texto antes de enviarlo.

El modelo `small` ocupa unos 460 MB y se descarga de Hugging Face la primera vez que se usa. Para descargarlo antes de poner en marcha el servidor:

```bash
python -c "from faster_whisper import download_model; download_model('small')"
```

Se configura con `WHISPER_MODEL`, `WHISPER_DEVICE` y `WHISPER_COMPUTE_TYPE` (ver `.env.example`). Fuera de `localhost`, los navegadores solo permiten usar el micrófono con HTTPS.

## 📊 Características Principales

### Automation de Procesos
- [ ] Procesamiento de admisiones
- [ ] Gestión de citas
- [ ] Generación de reportes clínicos
- [ ] Análisis de datos de pacientes

### ML Capabilities
- [ ] Predicción de diagnósticos
- [ ] Detección de anomalías
- [ ] Optimización de recursos hospitalarios
- [ ] Análisis de patrones epidemiológicos

### Cumplimiento Normativo
- [ ] Encriptación HIPAA-compliant
- [ ] Audit logs
- [ ] Control de acceso basado en roles
- [ ] Anonimización de datos

---

## 🔐 Consideraciones de Seguridad

⚠️ **CRÍTICO**: Este proyecto maneja datos sensibles de salud  
- Toda información de pacientes debe estar encriptada
- Ningún dato real debe usarse en desarrollo/testing
- Implementar RBAC (Role-Based Access Control)
- Documentar todas las operaciones sensibles

---

## 📚 Documentación

Consultar los archivos en la carpeta `docs/`:
- [Arquitectura del Sistema](docs/ARCHITECTURE.md)
- [API Reference](docs/API.md)
- [Validación Clínica](docs/CLINICAL_VALIDATION.md)
- [Deployment](docs/DEPLOYMENT.md)

---

## 🧪 Testing

```bash
# Tests unitarios
pytest tests/unit

# Tests de integración
pytest tests/integration

# Coverage
pytest --cov=backend tests/
```

---

## 📝 Métricas Clínicas Clave

Para validar modelos ML en contexto clínico:
- **Sensibilidad**: TP / (TP + FN)
- **Especificidad**: TN / (TN + FP)
- **NPV (Negative Predictive Value)**
- **PPV (Positive Predictive Value)**
- **AUC-ROC**: Para modelos de clasificación

---

## 👥 Equipo & Contribuciones

Proyecto colaborativo para el HSIL Hackathon 2026.

### Roles
- 🔬 Ingeniería Biomédica / AI Specialist
- 💻 Backend Developer
- 🎨 Frontend Developer
- 📊 Data Science / ML Engineer

---

## 📞 Soporte & Contacto

Para preguntas técnicas durante el hackathon, contactar al Ingeniero Biomédico especializado en IA.

---

## 📄 Licencia

Este proyecto es parte del Hackathon HSIL 2026. Revisar términos de participación en Harvard HSPH.

---

**Última actualización**: Marzo 2026  
**Estado**: En desarrollo para hackathon 🚀
