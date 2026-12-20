# Hoja para llenar la Fase 0 · Semana 10

**Uso personal: no subir este archivo a GitHub y no escribir contraseñas aquí.**

Los datos salen de la versión publicada `semana-10` (commit `43088ad`). Copia solo lo que está dentro del recuadro gris, sin las comillas.

- ✅ Comprobado hoy, 19/12/2026.
- ⏳ Todavía no funciona en la demo o depende de ti.

---

## 1. Repositorio

| Dato | Valor | Estado |
| :--- | :--- | :-: |
| URL del repositorio | `https://github.com/SOLFAHSA/restaurant` | ✅ |
| Rama principal | `feature/modulo-restaurante` | ✅ |
| Etiqueta | `semana-10` | ✅ |
| Token de propiedad | `LEARN-CAP-57D6DFA7` | ✅ |
| Commits | `421` en `30` días distintos | ✅ |
| Pipeline (pruebas automáticas) | `.github/workflows/ci.yml` | ✅ |
| Bitácora | `docs/bitacora/semana-10.md` | ✅ |
| Manual | `docs/manual.md` | ✅ |

## 2. App en línea

| Dato | Valor | Estado |
| :--- | :--- | :-: |
| Inicio | `https://leaf-dev.hsjddhn.com/restaurant-welcome` | ✅ |
| Inicio de sesión | `https://leaf-dev.hsjddhn.com/login` | ✅ |
| Ruta privada | `https://leaf-dev.hsjddhn.com/app/restaurant-order` | ✅ |
| Salud | `https://leaf-dev.hsjddhn.com/api/method/restaurant.api.health` | ✅ |
| Token en el sitio | `https://leaf-dev.hsjddhn.com/verificacion.txt` | ✅ |
| Presentación | `https://leaf-dev.hsjddhn.com/presentacion` | ⏳ |
| Manual en la app | `https://leaf-dev.hsjddhn.com/manual` | ⏳ |

**Importante:** en «inicio» no pongas la dirección sola, porque abre el inicio de sesión y no la bienvenida.

La ruta privada, sin sesión, envía a `/login`. La salud responde `{"ok": true}`.

### Cabeceras de seguridad

| Cabecera | Valor |
| :--- | :--- |
| `X-Frame-Options` | `SAMEORIGIN` |
| `X-Content-Type-Options` | `nosniff` |
| `Strict-Transport-Security` | `max-age=63072000; includeSubDomains; preload` |

## 3. Modelo de datos

| Dato | Valor |
| :--- | :--- |
| Archivo | `docs/db-export.json` |
| Tablas | `22` |
| Relaciones | `51` |
| Generado | `2026-12-17T18:55:34Z` |
| Motor | `MariaDB` |
| Control de acceso | `servidor` |
| Archivo que verifica el acceso | `restaurant/pos_context.py` |

La tabla principal es `tabRestaurant Order`, con 12 relaciones.

## 4. Roles y permisos

| Perfil | Rol en el sistema | Puede | No puede |
| :--- | :--- | :--- | :--- |
| Mesero | `Restaurant User` | Abrir cuentas y enviar a cocina | Cobrar |
| Cajero | `Restaurant Cashier` | Cobrar, facturar y cerrar caja | Configurar el restaurante |
| Supervisor | `Restaurant Manager` | Administrar productos, precios, meseros y cajas | Borrar cajas |

| Dato | Valor |
| :--- | :--- |
| Matriz de permisos | `docs/permisos.md` |
| Archivo donde el servidor revisa quién cobra | `restaurant/checkout/invoice.py` |
| Línea exacta | `if not user_can_invoice():` |
| Función que decide | `user_can_invoice`, en `restaurant/pos_auth.py` |
| Archivo de la prueba | `restaurant/tests/test_pos_auth.py` |
| Nombre de la prueba | `test_waiter_cannot_invoice` |

## 5. Los 6 flujos

Cada flujo usa un archivo distinto, como pide el curso.

### Flujo 1 · Servicio de mesa
- **Qué hace:** el mesero abre una mesa, agrega platillos y los envía a cocina.
- **URL:** `https://leaf-dev.hsjddhn.com/app/restaurant-pos`
- **Archivo:** `restaurant/restaurant/page/restaurant_pos/pos_views.js`
- **Texto visible:** `Comandar`
- **Prueba:** `e2e/tests/mesero.spec.js`

### Flujo 2 · Cocina
- **Qué hace:** la cocina recibe el pedido, marca los platillos y lo avanza de etapa.
- **URL:** `https://leaf-dev.hsjddhn.com/app/restaurant-kds`
- **Archivo:** `restaurant/restaurant/page/restaurant_kds/restaurant_kds.js`
- **Texto visible:** `Pantallas de preparación`
- **Prueba:** `e2e/tests/cocina.spec.js`

### Flujo 3 · Cobro y factura
- **Qué hace:** el cajero recibe el pago, el sistema emite la factura y calcula el cambio.
- **URL:** `https://leaf-dev.hsjddhn.com/app/restaurant-pos`
- **Archivo:** `restaurant/restaurant/page/restaurant_pos/pos_payment.js`
- **Texto visible:** `Importe pagado`
- **Prueba:** `e2e/tests/flujo-central.spec.js`

### Flujo 4 · Arqueo y cierre de caja
- **Qué hace:** el cajero cuenta el dinero, ve si falta o sobra y cierra su turno.
- **URL:** `https://leaf-dev.hsjddhn.com/app/restaurant-pos`
- **Archivo:** `restaurant/restaurant/page/restaurant_pos/pos_cash.js`
- **Texto visible:** `Cierre de caja registradora`
- **Prueba:** `e2e/tests/cierre-caja.spec.js`

### Flujo 5 · Áreas y mesas
- **Qué hace:** el supervisor crea un área, agrega sus mesas y las ubica en el plano.
- **URL:** `https://leaf-dev.hsjddhn.com/app/restaurant-location`
- **Archivo:** `restaurant/restaurant/page/restaurant_location/restaurant_location.js`
- **Texto visible:** `Información del área`
- **Prueba:** `e2e/tests/configuracion.spec.js`

### Flujo 6 · Reportes
- **Qué hace:** el supervisor elige fechas, consulta las ventas y las descarga.
- **URL:** `https://leaf-dev.hsjddhn.com/app/restaurant-reports`
- **Archivo:** `restaurant/restaurant/page/restaurant_reports/restaurant_reports.js`
- **Texto visible:** `Reportes`
- **Prueba:** `e2e/tests/reportes.spec.js`

**Nota:** la bitácora asocia el servicio de mesa con `pos_menu.js`. Aquí uso `pos_views.js`, porque ahí está el botón Comandar.

## 6. Resto del piso

| Requisito | Archivo | Dato literal del archivo |
| :--- | :--- | :--- |
| Búsqueda y filtros | `restaurant/tables/location.py` | `La búsqueda debe ser un texto de hasta 140 caracteres.` |
| Carga de archivos validada | `restaurant/utils.py` | `El archivo seleccionado no es una imagen válida.` |
| Bitácora de auditoría | `restaurant/pos_auth.py` | `def log_restaurant_audit(` |
| Métrica clave del panel | `restaurant/reports/funnel.py` | `Cuentas completadas y facturadas sin error en el período` |
| Reporte exportable | `restaurant/reports/funnel.py` | `def export_order_funnel_csv(` |
| Notificación | `restaurant/integrations/notifications.py` | `def send_telegram_alert(` |
| Integración externa | `restaurant/integrations/notifications.py` | `https://api.telegram.org` |
| Service worker | `restaurant/www/sw.js` | `leaf-restaurant-shell-v4` |
| Pantalla sin conexión | `restaurant/www/offline.html` | `Volvamos a conectar` |
| Manifest | `restaurant/public/manifest.json` | `standalone` |

- **Panel:** `https://leaf-dev.hsjddhn.com/app/restaurant-dashboard`
- **Bitácora de auditoría:** ningún rol puede crear, editar ni borrar registros desde la pantalla; supervisor y administrador solo los leen.

## 7. Pruebas, seguridad y operación

| Dato | Valor |
| :--- | :--- |
| Estrategia de pruebas | `docs/pruebas.md` |
| Pruebas del módulo | `575` |
| Pruebas de navegador | `37` |
| Pruebas de pantalla (Node) | `23` |
| Revisión de seguridad | `docs/seguridad.md` |
| Operación y respaldos | `docs/operacion.md` |
| Restauración de prueba | `2026-12-13` |
| Código de la salud | `restaurant/api.py` |
| Prueba de la salud | `restaurant/tests/test_health.py` |

## 8. Decisiones de arquitectura

| Decisión | Archivo | En una frase |
| :--- | :--- | :--- |
| 001 | `docs/decisiones/001-impuestos-nativos-por-producto-y-grupo.md` | Los impuestos los calcula ERPNext |
| 002 | `docs/decisiones/002-factura-como-fuente-de-verdad.md` | Después de cobrar, manda el total de la factura |
| 005 | `docs/decisiones/005-autorizacion-de-supervisor-exige-su-registro.md` | Sin registro de auditoría no hay autorización |
| 007 | `docs/decisiones/007-configuracion-en-el-perfil-de-pos.md` | Cada caja se configura en un solo lugar |

## 9. Uso de IA: dos commits

Lee los dos y corrige lo que no sea exacto, porque vas a explicarlos en la defensa.

**Commit 1:** `c018efb` · Permisos del supervisor
- **Qué hizo la IA:** escribió los permisos y sus pruebas.
- **Qué rechacé:** propuso quitarle al supervisor el control de las cajas y la contabilidad. No lo acepté, porque esa persona administra el negocio.
- **Regla final:** crea y modifica cajas, pero no las borra.

**Commit 2:** `0a01c43` · Manual por rol
- **Qué hizo la IA:** escribió la página y buena parte del texto.
- **Qué cambié:** pedí que cada persona viera solo el capítulo de su rol, y tomé capturas del proceso.

## 10. Recorrido guiado para el docente

⏳ **Falta crear las tres cuentas.** Las contraseñas se escriben solo en la plataforma.

| Cuenta | Usuario | Rol |
| :--- | :--- | :--- |
| Cuenta 1 | *(por crear)* | Mesero |
| Cuenta 2 | *(por crear)* | Cajero |
| Cuenta 3 | *(por crear)* | Supervisor |

| Paso | Cuenta | URL | Qué hace | Qué debe ver |
| :-: | :--- | :--- | :--- | :--- |
| 1 | Mesero | `https://leaf-dev.hsjddhn.com/app/restaurant-pos` | Abre una mesa libre, agrega un platillo y toca **Enviar** | El platillo enviado. No aparece la opción de cobrar |
| 2 | Mesero | `https://leaf-dev.hsjddhn.com/app/restaurant-kds` | Abre la pantalla de preparación y marca el platillo | El pedido avanza de etapa |
| 3 | Cajero | `https://leaf-dev.hsjddhn.com/app/restaurant-pos` | Entra en **Órdenes**, abre la cuenta y la cobra en efectivo | La factura emitida y el cambio |
| 4 | Supervisor | `https://leaf-dev.hsjddhn.com/app/restaurant-dashboard` | Revisa la métrica clave con la fecha de hoy | La cuenta recién cobrada dentro del total |

**Antes de entregar las cuentas, comprueba en la demo:**
- [ ] Las tres cuentas tienen la **misma sucursal**.
- [ ] El cajero tiene una caja asignada y su turno abierto.
- [ ] Hay una pantalla de cocina para esa sucursal.
- [ ] Hay una mesa libre y un platillo con existencia.
- [ ] La caja puede emitir facturas de demostración.

## 11. Respuestas escritas

Son de al menos 300 caracteres cada una y **deben ser tuyas**. Estos son puntos para apoyarte, no textos para copiar.

| Si preguntan | Menciona |
| :--- | :--- |
| ¿Cómo está hecha tu base? | 22 tablas. `Restaurant Order` une la mesa, la sucursal y la factura. ERPNext guarda productos y facturas; no los dupliqué |
| ¿Dónde se verifica un permiso? | El mesero no cobra porque el servidor llama a `user_can_invoice`. Ocultar el botón no basta. La prueba es `test_waiter_cannot_invoice` |
| ¿Cómo sabes que funciona? | Tres niveles de pruebas, y GitHub las repite en cada pull request. Ejemplo real: hoy una prueba falló porque tenía la regla vieja del supervisor |
| ¿Cómo funciona sin conexión? | El service worker muestra una página de aviso. **No** permite vender sin internet, porque la factura necesita el servidor |
| ¿Qué pasa si se cae la base? | La dirección de salud deja de responder bien (código 503), así se nota la caída. Además restauré un respaldo el 13/12/2026 en mi entorno |
| ¿Qué hizo la IA? | Escribió buena parte del código y de los textos. Tú definiste las reglas, probaste y decidiste. Usa el ejemplo del supervisor |

### Límites que conviene decir con honestidad

- Participaron **2 personas** en las pruebas con usuarios, y el curso pedía de 3 a 5.
- No hice entrevistas propias a restaurantes en las semanas 1 y 2; observé reuniones de Grintsys con clientes. No cites datos de entrevistas que no tienes.
- Las fotos de áreas y el logo son públicos y su enlace no vence, porque no contienen datos sensibles.
- Falta automatizar la copia de respaldos fuera del servidor de producción.

## 12. Orden para llenarla

1. Confirma que `/presentacion` y `/manual` abran en la demo.
2. Crea las cuentas y haz el recorrido de la sección 10.
3. Pega el repositorio y las direcciones de las secciones 1 y 2.
4. Llena cada parte con las secciones 3 a 10.
5. Si algo queda en rojo, corrígelo y vuelve a verificar. Solo se puede una vez por minuto.
6. Escribe tus respuestas y sigue con el reto.
