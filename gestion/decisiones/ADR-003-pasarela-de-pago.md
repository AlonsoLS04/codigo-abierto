# ADR-003: Pasarela de pago para cobrar desde Perú

- **Fecha:** 2026-12-14
- **Estado:** Propuesta (la elige el PO)
- **Sprint / HU:** Sprint 2 · SP-1 ([#66](https://github.com/AlonsoLS04/codigo-abierto/issues/66))

> ADR-002 queda reservado para la estructura de URLs del newsletter (épica 9).

## Contexto
La web de servicios «Alonso Llaja.» (`sitio/`) hoy reserva solo por WhatsApp. Para cobrar con tarjeta hace falta una
pasarela que acepte comerciantes en Perú. Stripe y su billetera Link no la aceptan (en LATAM solo Brasil y México).
El sitio es estático: el cobro tiene que funcionar con **links de pago**, sin servidor ni claves en el repo.

## Comparación (tarifas estándar publicadas, revisadas el 2026-12-14)

| | Culqi (CulqiLink) | Izipay (Link de pago) | Mercado Pago | PayPal | Niubiz (Pago Link) |
|---|---|---|---|---|---|
| Tarjeta peruana | 3.44 % + US$ 0.20, sin IGV | 3.44 % + S/ 0.69 + IGV | 3.49 % + S/ 1.00 + IGV (al instante) o 3.29 % + S/ 1.00 + IGV (14 días) | 5.40 % + US$ 0.30 | 3.45 % + S/ 0.60 + IGV |
| Tarjeta extranjera | 3.99 % + US$ 0.20 | 4.50 % + S/ 0.69 + IGV | No publica | 5.40 % + US$ 0.30, más 3.5 % al convertir | ~3.99 % + S/ 0.60 + IGV (referencial) |
| Yape | Sí, 3.44 % + US$ 0.20 | Sí, en el link de pago | Sí (desde 2024) | No | No |
| Abono | 2 días hábiles | Día hábil siguiente | Al instante o a 14 días | Queda en PayPal; retiro a banco: S/ 4 o 1 % (mín. US$ 10) | 48 horas |
| Link de pago sin web propia | Sí | Sí | Sí | Sí (botón o link) | Sí |
| Persona con DNI, sin RUC | Sí (según guías; confirmar al afiliarse) | Sí (según guías) | Cuenta Mercado Pago | Cuenta Empresa | No, exige RUC |
| Mínimo | S/ 3.50 por venta menor a S/ 87.72 | — | — | — | — |
| Comprobante SUNAT | No lo emite por ti en el link | No | No | No | No |

**Costo de cobrar S/ 300 (una asesoría):**

| | Tarjeta peruana o Yape | Tarjeta extranjera |
|---|---|---|
| Culqi | ≈ S/ 11.0 | ≈ S/ 12.7 |
| Mercado Pago (14 días) | ≈ S/ 12.8 | — |
| Izipay | ≈ S/ 13.0 | ≈ S/ 16.7 |
| Mercado Pago (al instante) | ≈ S/ 13.5 | — |
| PayPal | ≈ S/ 17 + retiro y cambio | ≈ S/ 17 + retiro y cambio |

(US$ 1 ≈ S/ 3.50. Con IGV del 18 % donde aplica.)

## Decisión (recomendada)
**Culqi con CulqiLink** como pasarela principal: es la más barata en tarjeta peruana, Yape y tarjeta extranjera,
acepta Yape y tarjetas de otros países en el mismo link, abona en 2 días y no necesita backend: `sitio/app.js` solo
guarda la URL pública de cada link en `LINKS_PAGO`. **Plan B: Mercado Pago**, si Culqi no aprueba la afiliación o si
se necesita el dinero al instante.

## Alternativas consideradas
- **Izipay** — descartada por precio: con IGV sale más cara, sobre todo con tarjeta extranjera (4.50 %).
- **Mercado Pago** — plan B: abono al instante, pero no publica tarifa para tarjeta extranjera y cobra IGV encima.
- **PayPal** — solo si un cliente del exterior lo pide: 5.4 %, más cambio a soles y retiro.
- **Niubiz** — descartada: exige RUC.
- **Stripe / Link** — no aceptan comerciantes en Perú.

## Consecuencias
- ✅ Cobro con tarjeta y Yape sin servidor ni claves en el repo (solo URLs públicas de links de pago).
- ⚠️ Ninguna pasarela emite el comprobante: el PO lo emite en SUNAT (recibo por honorarios o boleta, según su régimen).
- ⚠️ Las tarifas son las publicadas y pueden cambiar o negociarse; se confirman al afiliarse.
- ⚠️ Mínimo de S/ 3.50 por venta en Culqi: irrelevante con paquetes de más de S/ 87.72.
- Lo hace el PO: abrir y verificar la cuenta elegida (las claves nunca van al repo) y crear un link por paquete (HU-9.3).

## Fuentes
- Culqi, CulqiLink: https://culqi.com/productos/express-link-de-pago/
- PayPal Perú, comisiones para vendedores: https://www.paypal.com/pe/business/paypal-business-fees
- Cusco Creativos, comparación revisada el 2026-12-10: https://cuscocreativos.com/pasarelas-de-pago-peru/
- Riqra, guía de pasarelas 2026: https://blog.riqra.com/posts/pasarelas-pago-online-peru
