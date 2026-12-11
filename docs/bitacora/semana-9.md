# Bitácora de actividades — Semana 9

**Proyecto:** Desarrollo del módulo Restaurante para Leaf ERP

**Empresa receptora:** Grintsys

**Institución:** CEUTEC

**Asignatura:** Proyecto de Graduación Fase 1

**Etapa:** Semana 9 (7 al 13 de diciembre de 2026) — Listo para el mercado: correcciones de las pantallas, depuración y orden del código, pruebas de navegador en el CI y segunda revisión de seguridad

**Tecnologías:** Frappe Framework v14, ERPNext v14 (Grintsys), POS Awesome, Python 3.11, JavaScript, SCSS, esbuild (`bench build`), MariaDB, Redis, Playwright y GitHub Actions

## 1. Introducción

La semana 9 del curso pide que la app se comporte como un producto: que se entienda sin manual, que sea fácil de mantener y que el equipo se entere de los problemas antes que el cliente. Dediqué la semana a tres frentes: corregir las pantallas que más se usan (Áreas, Comandas, KDS, cuentas y opciones del platillo), depurar y ordenar el código en seis fases, y dejar el pipeline vigilando también las pruebas de navegador.

## 2. Objetivo de la semana

Dejar el módulo listo para entregarse a Grintsys: pantallas con la estructura nativa de ERPNext, código sin duplicados y ordenado por área, la pantalla del POS dividida en archivos pequeños, las 25 pruebas de navegador en el CI como chequeo obligatorio, la revisión de seguridad cerrada y la documentación al día.

## 3. Actividades realizadas

### 3.1. Por fecha

| Fecha | Actividad | Evidencia |
| :--- | :--- | :--- |
| 7/12 | Impuesto incluido en el precio (paridad fiscal en carrito y cobro) y descuento nativo de inventario por receta | PR #88, #89; aclaración en la bitácora 8, PR #101 |
| 9/12 | Áreas: ocupación por área en el POS, fondos de piso con «Imagen propia» y listas con la estructura de ERPNext | Issue #102, PR #103 |
| 9/12 | Comandas: impresión por estación y sucursal, ticket con correlativo diario, logo y receta | Issue #104, PR #105 |
| 9/12 | KDS: sucursal de la pantalla, etapas en la lista nativa y limpieza de código repetido | Issue #106, PR #107 |
| 9/12 | Nombres de los 28 DocTypes del Restaurante en español | Issue #108, PR #109 |
| 9/12 | Número de la cuenta con los 5 dígitos de su ID y «Asignar cuenta» con los datos completos | Issues #110 y #112, PR #111 y #113 |
| 10/12 | Extras que descuentan inventario, opciones elegidas del catálogo y casilla «Mostrar en el POS de restaurante» | Issue #114, PR #115 |
| 10/12 | Depuración de código: nombres de estilos, código comentado y sin uso, duplicados reutilizados, dinero y caja sin adivinar nombres, una sola fuente de configuración y bitácora obligatoria para autorizaciones | Issue #116, PR #117 a #121 |
| 10 y 11/12 | Pruebas de navegador de configuración (A) y mesero (B), con las correcciones que encontraron | PR #122 |
| 11/12 | Orden del código, fases 1 a 5 | PR #123 a #127 |
| 11/12 | Fase 6: documentación (seguridad, arquitectura, decisión 006, guía de instalación y esta bitácora) | PR de documentación de la fase 6 |

### 3.2. Orden del código en seis fases

| Fase | Qué hice | PR |
| :--- | :--- | :--- |
| 1 | Moví los 15 módulos sueltos a la carpeta de su área (`kitchen/`, `tables/`, `orders/`, `cash/`, `checkout/`, `catalog/`, `reports/`, `pos_settings/`) con `git mv`, para conservar la historia de cada archivo | #123 |
| 2 | Dividí `validate_order` (`orders/validation.py`) y `pay_and_invoice_order` (`checkout/invoice.py`) en pasos con nombre. Antes escribí las pruebas de caracterización `test_order_validation_rules.py` (14) y `test_checkout_guards.py` (10), que fijan el comportamiento actual | #124 |
| 3 | Dividí la pantalla del POS (6 903 líneas de JavaScript y 4 088 de CSS) en 10 partes y 9 parciales SCSS, unidas por `restaurant_pos.bundle.js` y `restaurant_pos.bundle.scss` | #125 |
| 4 | Las 25 pruebas de Playwright corren en el CI con `restaurant/tests/e2e_seed.py` y una contraseña aleatoria por corrida; la rama exige ahora 4 chequeos. Cerré el issue #54 | #126 |
| 5 | Segunda revisión de seguridad: 17 avisos del POS escapados con su prueba `pos_messages.cjs`, y el error de la impresora de red a `frappe.log_error` con un mensaje genérico | #127 |
| 6 | Documentación de todo lo anterior | Este PR |

En la fase 3 decidí usar el mismo mecanismo que el POS de ERPNext (`frappe.require` con un bundle que compila `bench build`) en lugar de un bundler propio. Lo registré en la [decisión 006](../decisiones/006-pos-en-partes-con-bundle-de-esbuild.md). El costo es que ahora hay que ejecutar `bench build --app restaurant` después de cada cambio del POS y en cada despliegue; lo anoté en la guía de instalación del README.

### 3.3. Segunda revisión de seguridad

El detalle está en [`docs/seguridad.md`](../seguridad.md). Resumen:

| Revisión | Resultado |
| :--- | :--- |
| Métodos expuestos con `@frappe.whitelist()` | 63, ninguno con `allow_guest` |
| Consultas SQL directas | 13, todas con parámetros |
| Avisos del POS (`show_alert`, `msgprint`, `prompt`) | 17 sin escapar, corregidos; la prueba `pos_messages.cjs` en el CI impide que vuelva a pasar |
| HTML guardado | Frappe ya lo limpia al guardar (`sanitize_html`); escapar los avisos es defensa en profundidad |
| Montos de dinero | Cada monto se acota o se rechaza en el servidor (cantidades, precios, descuentos, propina, certificados y caja) |
| Errores técnicos al usuario | El de la impresora de red mostraba IP y puerto; ahora va al Error Log |
| `Content-Security-Policy` | Pendiente de Grintsys: se configura en nginx, no en la app |

También cerré el issue #40 (aviso falso de «orden modificada por otro usuario» al comandar), porque ya estaba corregido por el commit `83cda80`, que pone en fila los guardados del POS.

### 3.4. Hallazgo de instalación

Al preparar el sitio temporal del CI encontré que, en un sitio nuevo, el ERPNext de Grintsys oculta la pestaña **Restaurante** del Producto hasta que se activa Stock Settings › «Enable Restaurant Profile (Restaurante)» (`enable_restaurant_profile`). Los datos semilla del CI ya lo activan y la guía de instalación del README lo pide como ajuste obligatorio.

## 4. Issues y pull requests de la semana

| Tema | Issue | Pull request | Estado |
| :--- | :--- | :--- | :--- |
| Impuesto incluido y descuento por receta | — | #88, #89, #101 | Mezclados |
| Áreas | #102 | #103 | Mezclado |
| Comandas | #104 | #105 | Mezclado |
| KDS | #106 | #107 | Mezclado |
| DocTypes en español | #108 | #109 | Mezclado |
| Número de cuenta y «Asignar cuenta» | #110, #112 | #111, #113 | Mezclados |
| Extras e inventario | #114 | #115 | Mezclado |
| Depuración de código | #116 | #117 a #121 | Mezclados |
| Pruebas de navegador A y B | — | #122 | Mezclado |
| Orden del código, fases 1 a 5 | #116 | #123 a #127 | Mezclados |
| Pipeline y rama protegida | #54 | #126 | Cerrado |
| Aviso falso al comandar | #40 | — (corregido por `83cda80`, en #122) | Cerrado |

## 5. Pruebas ejecutadas y verificación

| Comprobación | Resultado |
| :--- | :--- |
| Suite completa de Python en `test_restaurant` (al cerrar las fases 2 a 5) | 468 pruebas: 11 fallas, todas las conocidas de numeración CAI (`TestRestaurantFiscalNumbering`, listadas en `.github/known_test_failures.txt`), **0 nuevas** |
| Pruebas de caracterización de la fase 2 | `test_order_validation_rules.py` 14 de 14 y `test_checkout_guards.py` 10 de 10, antes y después de dividir las funciones |
| Pruebas de navegador (Playwright) | 25 de 25 en local y en el CI |
| Pruebas de interfaz del POS (Node) | `precuenta_state.cjs`, `order_presets.cjs` y `pos_messages.cjs` en el paso «Estilo y sintaxis» |
| División del POS | Las partes juntas son idénticas al archivo original; el CSS compilado es idéntico byte por byte |
| Pipeline de la rama principal | 4 chequeos obligatorios en verde: «Estilo y sintaxis», «Revisar secretos de la base de pruebas», «Pruebas del módulo (Frappe + ERPNext)» y «Pruebas de navegador» |

**No desactivé ninguna prueba.**

## 6. Uso de inteligencia artificial

Usé Claude Code como asistente durante toda la semana. Auditó el módulo con varios agentes en paralelo y agrupó los hallazgos de la depuración por riesgo; programó las correcciones de las pantallas, la depuración, las fases 1, 2, 3 y 5 del orden del código y sus pruebas; contó de nuevo los endpoints, las consultas SQL y los avisos del POS; y redactó los borradores de los PR y de esta documentación. Un asistente de IA (Antigravity) preparó la fase 4: el guion `e2e_seed.py`, la acción compartida `instalar-bench` y el trabajo «Pruebas de navegador» del CI.

Yo decidí qué se corregía y en qué orden, aprobé cada plan antes de empezar (por ejemplo, que las pruebas se quedaran todas en `restaurant/tests/` y que el catálogo lo cree un usuario aparte con roles nativos de ERPNext), revisé los cambios y pedí la mezcla de cada PR. Las cifras de esta bitácora y de `docs/seguridad.md` se volvieron a contar con comandos antes de escribirlas.

## 7. Dificultades identificadas

- Dividir la pantalla del POS sin cambiar su comportamiento exigió comprobar que las partes juntas fueran idénticas al original; un corte a mano habría sido imposible de revisar.
- Desde la fase 3 el POS necesita `bench build`. Un despliegue que lo omita deja el POS en la versión anterior; lo resolví documentándolo y ejecutándolo en el CI.
- Las pruebas de Python leen la página del POS (`test_pos_startup`), así que un cambio solo de JavaScript también puede romperlas: hay que correr la suite completa siempre.
- El sitio temporal del CI no mostraba la pestaña Restaurante del Producto hasta activar el perfil de Restaurante en Stock Settings.
- Las 11 fallas de numeración CAI siguen abiertas: vienen del núcleo de ERPNext y se reportan aparte en cada corrida.

## 8. Aprendizajes de la semana

1. Antes de dividir una función grande se escriben pruebas que fijen lo que hace hoy (caracterización); después se divide con confianza.
2. Mover archivos con `git mv` conserva su historia y hace que la revisión del PR muestre solo el cambio de ruta.
3. Para dividir el JavaScript conviene copiar el mecanismo que ya usa ERPNext en vez de inventar uno.
4. Una regla de seguridad se mantiene con una prueba en el CI, no con una revisión que se hace una vez.
5. Todo paso nuevo del despliegue (`bench build`, el perfil de Restaurante) se documenta en la guía de instalación el mismo día en que aparece.

## 9. Próximas actividades

- Pedir a Grintsys la `Content-Security-Policy` en nginx y la comprobación de `developer_mode` y CORS.
- Pruebas de navegador de cierre de caja (D), cocina (C) y reportes (F), en ese orden.
- Endpoint de salud, página 404 y PWA, pendientes de la semana 9 del curso.
- Revisar a mano el orden (`order_by`) de cada reporte.
- Abrir un issue propio para las 11 fallas de numeración CAI.
