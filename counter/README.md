# Contador agregado opcional

El contador permanece desactivado hasta que se despliegue un servicio de almacenamiento persistente. No requiere cookies, identificadores, huellas digitales ni datos de navegación. La única tabla de aplicación contiene fecha UTC y número de cargas.

## Despliegue en Cloudflare Workers

1. Crear una base D1 y ejecutar schema.sql.
2. Crear un Worker con worker.js como módulo JavaScript y vincular la base con el nombre COUNTS.
3. Revisar y desactivar los registros de solicitudes y la observabilidad del Worker en la medida en que la plataforma lo permita. El proveedor puede procesar metadatos de conexión por razones operativas; no se garantiza anonimato absoluto.
4. Configurar COUNTER_ENDPOINT en public/index.html con la URL HTTPS del Worker seguida de /visit.
5. Comprobar una carga real y consultar la tabla desde la consola privada D1.

Consulta de totales: SELECT day, views FROM daily_counts ORDER BY day DESC;

El endpoint solo acepta POST con el origen del sitio. Esto limita peticiones casuales desde otros sitios, pero no constituye autenticación ni impide bots o solicitudes falsificadas. No se intenta distinguir usuarios únicos ni eliminar duplicados mediante identificadores. El total mide cargas recibidas, no personas; errores de red, bloqueadores y automatizaciones pueden alterar el resultado.

No activar hasta verificar las condiciones de tratamiento y registro del proveedor. No usar credenciales en el código público.
