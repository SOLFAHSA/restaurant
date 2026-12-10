# Pruebas de extremo a extremo (Playwright)

Pruebas con un navegador real, como las define `docs/pruebas.md`:

| Prueba | Criterio |
| :--- | :--- |
| `tests/flujo-central.spec.js` | Dado un cajero, cuando abre su turno si hace falta y cobra una cuenta en efectivo, entonces ve la factura SAR emitida |
| `tests/permiso-mesero.spec.js` | Dado un mesero, cuando agrega un producto a una cuenta, entonces no ve la opción de cobrar |
| `tests/configuracion.spec.js` | Parte A-1: el administrador crea un área, dos mesas, coloca una en el mapa, un tipo de orden, una comanda, una pantalla de cocina con tres etapas y una denominación; el mesero no puede configurar. Cada paso revisa el dato real en el servidor y al final borra lo que creó (prefijo «E2E») |
| `tests/catalogo.spec.js` | Parte A-2: el administrador del catálogo crea tres productos con ISV 15 %, ISV 18 % y exento, cambia un precio, arma un platillo con receta (paquete de productos nativo) y un grupo de opciones; el supervisor de salón no puede crear ni cambiar productos. Borra lo que creó; el platillo con receta queda desactivado, porque su receta no se puede borrar |

Corren contra el sitio de **desarrollo o de prueba** con datos semilla, **nunca contra producción**. La prueba del cajero emite una factura real en ese sitio.

## Requisitos (una sola vez, dentro del contenedor)

```bash
cd /workspace/development/frappe-bench/apps/restaurant/e2e
npm ci
npx playwright install chromium
```

En Debian 13 el navegador necesita además `libatk-bridge2.0-0t64` y `libcups2t64` (`sudo apt-get install`).

## Ejecutar

Las contraseñas se pasan al ejecutar; nunca se guardan en el código.

```bash
E2E_CASHIER_USER=cajero.prueba@leaf.local E2E_CASHIER_PASSWORD='...' \
E2E_WAITER_USER=mesero.prueba@leaf.local E2E_WAITER_PASSWORD='...' \
E2E_ADMIN_USER=supervisor.prueba@leaf.local E2E_ADMIN_PASSWORD='...' \
E2E_CATALOG_USER=admin.catalogo@leaf.local E2E_CATALOG_PASSWORD='...' \
npx playwright test
```

Para correr un solo archivo: `npx playwright test configuracion` o `npx playwright test catalogo`.

Variables opcionales: `E2E_BRANCH` (sucursal de la configuración; por defecto `DEMO-REST Sucursal Centro`), `E2E_ITEM_GROUP` (categoría de la comanda y de los productos; por defecto `BISTRO`), `E2E_PRICE_LIST` (por defecto `Venta estándar`), `E2E_COMPANY_SUFFIX` (sufijo de las plantillas de ISV; por defecto `ED`), `E2E_INGREDIENTS` (componentes de la receta; por defecto `TAJA-001,CJ-001`), `E2E_BASE_URL` (por defecto `http://localhost:8000`) y `E2E_ITEM` (producto sin opciones; por defecto `BALEADA`). Si el cajero no tiene turno abierto, la prueba lo abre como lo haría él, con el efectivo inicial de `E2E_OPENING_CASH` (0 por defecto). El informe queda en `playwright-report/`.
