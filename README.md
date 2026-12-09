# Observatorio del salario mínimo · México 2027

**Los datos, antes que las conclusiones.**

[Consultar el observatorio](https://umwelt.github.io/MX-observatory/) · [Proponer una mejora](https://github.com/umwelt/MX-observatory/issues/new?template=propuesta.yml) · [Historial de propuestas](https://github.com/umwelt/MX-observatory/issues) · [Actualizaciones automáticas](https://github.com/umwelt/MX-observatory/actions)

## Objetivo

Proyecto ciudadano independiente y abierto para seguir la evolución económica de México antes y después del incremento del salario mínimo de enero de 2027. Su propósito es facilitar una discusión verificable, comprensible para personas no especialistas, sin presuponer el éxito o fracaso de la medida.

El periodo principal de observación comprende diciembre de 2026 a diciembre de 2027, con antecedentes desde enero de 2024. Las publicaciones posteriores correspondientes al cierre de 2027 también forman parte de la evaluación.

## Indicadores y fuentes

| Indicador | Fuente | Frecuencia prevista |
|---|---|---|
| Inflación general, subyacente y de servicios | [INEGI · INPC](https://www.inegi.org.mx/temas/inpc/) | Mensual |
| Empleo formal y registros patronales | [IMSS](https://www.imss.gob.mx/prensa) | Mensual |
| Empleo por tamaño del establecimiento | [IMSS · datos abiertos](https://datos.imss.gob.mx/) | Mensual |
| Informalidad laboral | [INEGI · ENOE](https://www.inegi.org.mx/programas/enoe/) | Mensual |
| Pobreza laboral e ingreso laboral real | [INEGI](https://www.inegi.org.mx/) | Trimestral |
| Salario mínimo nominal | [CONASAMI](https://www.gob.mx/conasami) | Según vigencia |
| Salario mínimo real | Cálculo a partir de salarios e inflación | Mensual, cuando existen datos comparables |
| Expectativas de inflación | [Banco de México](https://www.banxico.org.mx/) | Según publicación |

**Estado:** algunos conectores están todavía en validación. Empleo por tamaño, pobreza laboral e ingreso real requieren completar la integración. Los datos ausentes no se sustituyen por estimaciones. El panel muestra fechas de observación e incidencias de las fuentes.

## Interpretación

Las señales de vigilancia son criterios analíticos del proyecto, no límites oficiales ni pruebas de causalidad.

- Verde: no se supera el criterio de alerta.
- Amarillo: conviene examinar la evolución.
- Rojo: se supera el criterio de deterioro significativo o persistente.
- Gris: no existen datos suficientes para evaluar el indicador.

Las condiciones anteriores a enero de 2027 constituyen una referencia, no un efecto de la nueva medida. Comparar meses equivalentes y considerar factores como el ciclo económico, la jornada laboral, los precios energéticos y el tipo de cambio.

La ganancia real del salario para un intervalo comparable se calcula como:

`r = (1 + g) / (1 + π) − 1`

donde g es el crecimiento nominal y π la inflación, ambos en formato decimal. Una previsión de inflación produce una proyección, no un resultado observado.

En abril se realizará una primera lectura de los datos disponibles del primer trimestre; los indicadores trimestrales se incorporarán conforme se publiquen. Los umbrales y su implementación pueden consultarse en [el código del panel](public/index.html). Cualquier modificación metodológica debe justificarse y documentar sus consecuencias sobre la comparabilidad histórica.

## Arquitectura

- `public/index.html`: interfaz estática, gráficos, indicadores y simulador.
- `public/datos.json`: observaciones públicas y estado de las fuentes.
- `update.py`: extracción, normalización y validación de datos.
- `.github/workflows/update.yml`: ejecución automática diaria y publicación en GitHub Pages.
- `.github/ISSUE_TEMPLATE/propuesta.yml`: formulario de propuestas.

El navegador solo consulta datos públicos. La autenticación de INEGI se realiza en el proceso de actualización, no en el cliente.

## Instalación y operación

Requiere Python 3.12 y las dependencias de `requirements.txt`.

```sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Configurar INEGI_TOKEN de forma privada en el entorno.
python update.py
python -m http.server 8000 --directory public
```

Para desplegar en GitHub:

1. Configurar el secreto de Actions `INEGI_TOKEN` sin incluir su valor en archivos.
2. Configurar Pages con GitHub Actions como fuente.
3. Ejecutar el workflow manualmente desde la rama principal y comprobar las incidencias.
4. Las siguientes consultas se programan diariamente a las 14:35 UTC.

La automatización actual guarda el histórico en la rama principal mediante un commit del bot. Antes de activar reglas de protección que exijan pull requests, configurar un mecanismo de persistencia separado o una excepción estrictamente controlada para la automatización; de otro modo se interrumpirán las actualizaciones.

## Seguridad y contribuciones

El repositorio es público; las credenciales no lo son. No publicar tokens, URLs autenticadas, información personal ni respuestas crudas de APIs que puedan contener secretos. Las consultas autenticadas se limitan a los orígenes oficiales permitidos y las publicaciones se reconstruyen con un esquema explícito y enlaces públicos.

Los trabajos con secretos se limitan a la rama principal de este repositorio. No ejecutar código de pull requests externos con acceso a secretos. Revisar cambios de workflows, conectores y criterios de alerta antes de incorporarlos.

Las propuestas se reciben mediante [GitHub Issues](https://github.com/umwelt/MX-observatory/issues/new?template=propuesta.yml). Identificar el indicador, ubicación exacta, problema y modificación propuesta; aportar fuentes o ejemplos reproducibles cuando sea posible. Las propuestas son públicas y no cambian automáticamente el observatorio.

Para comunicar una vulnerabilidad, no incluir credenciales ni detalles explotables en una incidencia pública. Utilizar el canal privado de seguridad del repositorio si está habilitado.

## Independencia y limitaciones

El proyecto no está afiliado a INEGI, IMSS, CONASAMI ni Banco de México. La disponibilidad, revisión y rezago de las estadísticas dependen de sus organismos productores. El observatorio no atribuye causalidad a correlaciones y no sustituye una evaluación econométrica.

La apertura del repositorio permite examinar los procedimientos y el historial de cambios; no implica que todos los conectores estén verificados ni una licencia de reutilización más allá de la que corresponda a cada fuente.
