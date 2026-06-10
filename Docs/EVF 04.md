## UNIVERSIDAD TÉCNICA ESTATAL DE QUEVEDO 

FACULTAD DE CIENCIAS DE LA COMPUTACIÓN 

Carrera de Ingeniería en Software 

DOCUMENTACIÓN ESTRATÉGICA Y OPERATIVA DEL SISTEMA 

DATASET: 

Yellow Taxi Trip Data 2021 

PROYECTO: 

Repositorio de Github 

MATERIA: 

Construcción de Software 

DOCENTE: 

Ing. Vicuña Pino Ariosto Eugenio 

ESTUDIANTE: 

Darwin Joel Sánchez Vera 

FECHA: 

7 de junio, 2026 

## 1. DESCRIPCIÓN DE LA EMPRESA 

UrbanFleet Analytics S.A. es una firma de inteligencia operativa e ingeniería de datos especializada en el sector del transporte urbano. La compañía se dedica a transformar volúmenes masivos de datos transaccionales de movilidad (como los generados por las flotas de taxis en la ciudad de Nueva York) en plataformas analíticas y transaccionales de alto rendimiento. Nuestro producto principal, TaxiFlow, dota a los operadores logísticos e instituciones de tránsito de herramientas precisas para auditar la recaudación financiera, predecir la demanda geoespacial y optimizar la distribución de sus unidades, asegurando operaciones transparentes y basadas en evidencia. 

## VISIÓN 

Ser el estándar líder en Norteamérica para la auditoría, gestión y predicción de movilidad en ciudades inteligentes para el año 2030, promoviendo ecosistemas de transporte urbano equitativos, eficientes y financieramente transparentes. 

## MISIÓN 

Proveer inteligencia geoespacial y financiera accionable a los actores del transporte urbano mediante plataformas analíticas robustas, escalables y seguras. Facilitamos la optimización logística, el control transaccional preciso y la auditoría inmutable de las operaciones para maximizar la rentabilidad y calidad del servicio. 

## 2. JERARQUÍA DE OBJETIVOS 

|OBJETIVOS ESTRATÉGICOS|OBJETIVOS TÁCTICOS|OBJETIVOS OPERATIVOS|METAS|
|---|---|---|---|
|OE1:Consolidar la analítica de<br>movilidad para optimizar la<br>efciencia logística de las flotas<br>urbanas.|OT1.1:Facilitar la toma de<br>decisiones basada en patrones<br>de demanda geoespacial y<br>temporal.|OO1.1.1:Proveer paneles e indicadores visuales<br>de concentración de viajes por zonas y franjas<br>horarias.|Lograr que la visualización y análisis de una<br>zona o franja horaria tome 5 segundos o menos.|
|||OO1.1.2:Registrar y fltrar el historial de viajes<br>de forma estructurada|Carga y fltrado de registros históricos de viajes<br>con 0 tiempos de inactividad (downtime).|
||OT1.2:Mantener un historial<br>operacional centralizado y de<br>rápido acceso.|OO1.2.1:Proveer interfaces de usuario<br>enfocadas en la efciencia y mínima carga<br>cognitiva.|Lograr un tiempo de interpretación de<br>indicadores visuales inferior a 5 segundos por<br>usuario.|
|OE2:Certifcar la integridad y<br>auditoría de la recaudación<br>fnanciera transaccional.|OT2.1:Asegurar la exactitud y<br>consistencia de los datos<br>monetarios almacenados en el<br>sistema.|OO2.1.1:Implementar validaciones en el<br>registro de pagos (tarifas, impuestos, propinas y<br>totales)|Garantizar 0 registros con inconsistencias<br>matemáticas (ej. totales menores a la tarifa base)<br>al fnalizar la carga de datos.|



||OT2.2:<br>Consolidar<br>el<br>monitoreo<br>económico<br>del<br>servicio.|OO2.2.1:Generar reportes agregados de<br>ingresos por períodos y modalidades de pago.|Disponibilidad del 100% de los reportes<br>fnancieros al cierre de cada turno o día<br>operativo.|
|---|---|---|---|
|OE3:Garantizar la gobernanza<br>corporativa mediante políticas<br>de seguridad y control de<br>acceso estricto.|OT3.1:Aplicar el principio de<br>mínimo privilegio en todos los<br>niveles del sistema.|OO3.1.1:Administrar roles, usuarios y permisos<br>según las funciones operativas, analíticas y<br>administrativas.|Asegurar que el 100% de los usuarios<br>operativos no tengan acceso a los módulos de<br>confguración del sistema|



## 3. MATRIZ DE ALINEACIÓN ESTRATÉGICA DEL SISTEMA 

|OBJETIVO<br>ESTRATÉGICO|OBJETIVO<br>TÁCTICO|OBJETIVO<br>OPERATIVO|PROCESO QUE<br>APOYA EL<br>SISTEMA|FUNCIONALIDAD DEL<br>SISTEMA|INDICADOR KPI|CASO DE USO|
|---|---|---|---|---|---|---|
|OE1:Efciencia y<br>Analítica<br>de<br>Movilidad|OT1.1:Decisiones<br>basadas<br>en<br>patrones<br>de<br>demanda.|OO1.1.1:Proveer<br>paneles de zonas y<br>horarios.|Reportes<br>y<br>estadísticas|El sistema procesa los<br>datos históricos para<br>presentar rankings de<br>demanda geográfca y<br>curvas<br>de<br>tráfco<br>temporal.|Tiempo de carga de la<br>vista analítica (Meta: 3<br>segundos o menos)|Actor:Analista/ Directivo<br>CU11:Analizar zonas<br>con mayor demanda.<br>CU12:Analizar horarios<br>con mayor tráfco|
||OT1.2:<br>Historial<br>centralizado|OO1.2.1:Registrar<br>y fltrar viajes|Gestión<br>de<br>viajes|El módulo permite la<br>inserción<br>estructurada<br>de transacciones y la<br>segmentación rápida de<br>registros mediante fltros<br>combinados|Tasa de éxito en la<br>recuperación<br>de<br>consultas fltradas (Meta:<br>100%)|Actor:<br>Operador/<br>Supervisor<br>CU01:Registrar viajes<br>CU05:Filtrar viajes|



|OE2:<br>Integridad<br>Financiera|OT2.1:Exactitud de<br>datos monetarios|OO2.1.1:<br>Validaciones<br>de<br>consistencia<br>de<br>pagos.|Gestión<br>de<br>pagos|El sistema exige la<br>verifcación y validación<br>cruzada de los montos<br>antes de asentar un pago<br>en la base de datos.|Tasa<br>de<br>errores<br>fnancieros en base de<br>datos (Meta: 0%).|Actor:<br>Operador/<br>Supervisor<br>CU07:Registrar pagos.<br>CU07:Validar pagos|
|---|---|---|---|---|---|---|
||OT2.2:Monitoreo<br>económico|OO2.2.1:Generar<br>reportes agregados|Reportes<br>y<br>estadísticas|El sistema consolida las<br>transacciones validadas<br>en reportes de ingresos<br>exportable,<br>segmentados<br>por<br>modalidad|Tiempo de consolidación<br>del<br>reporte<br>mensual<br>(Meta: 10 segundos o<br>menos)|Actor:Analista/ Directivo<br>CU10:Generar reportes<br>de ingresos.<br>CU09:<br>Consultar<br>ingresos por períodos.|
|OE3:Gobernanza y<br>Seguridad|OT3.1:<br>Mínimo<br>privilegio|OO3.1.1:<br>Administrar roles y<br>accesos|Administración|El módulo de seguridad<br>permite al administrador<br>crear cuentas y limitar<br>explícitamente a qué|Incidencias de accesos<br>no<br>autorizados<br>a<br>módulos<br>restringidos<br>(Meta: 0%).|Actor:Administrador del<br>Sistema<br>CU17:<br>Gestionar<br>usuarios.|



pantallas y funciones tiene acceso cada perfil 

CU18: Gestionar roles y permisos 

