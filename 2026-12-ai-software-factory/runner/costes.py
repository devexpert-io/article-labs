"""Tarifas de referencia por 1M de tokens (verificadas el 6 de diciembre de 2026) y cálculo transparente de coste."""

from __future__ import annotations

# Precios en USD por 1.000.000 de tokens.
# En Gemini 4 Neon, Claude Opus 5.5, GPT-6.2 Sol y DeepSeek V4.1 Flash (servido como `nan/deepseek-v4-flash`)
# coinciden con los precios públicos consultados en OpenRouter / documentación oficial de cada modelo.
TARIFAS_USD_POR_1M: dict[str, dict[str, float]] = {
    "neon": {
        "entrada": 3.00,
        "cache_leida": 0.15,
        "cache_escrita_5m": 0.0833333,
        "cache_escrita_1h": 0.0833333,
        "salida": 15.00,
    },
    "claude": {
        "entrada": 4.00,
        "cache_leida": 0.20,
        "cache_escrita_5m": 5.00,
        "cache_escrita_1h": 8.00,
        "salida": 20.00,
    },
    "codex": {
        "entrada": 2.00,
        "cache_leida": 0.10,
        "cache_escrita_5m": 2.50,
        "cache_escrita_1h": 2.50,
        "salida": 10.00,
    },
    "deepseek": {
        "entrada": 0.15,
        "cache_leida": 0.003,
        "cache_escrita_5m": 0.15,
        "cache_escrita_1h": 0.15,
        "salida": 0.60,
    },
}


def calcular_coste_usd(agente: str, uso: dict, coste_herramienta: float | None = None) -> dict:
    """Devuelve el coste estimado por tarifa pública (y conserva aparte el reportado por la herramienta si existe).

    Nota: `uso['entrada']` en todos los adaptadores incluye los tokens servidos desde caché (`cache_leida` y
    `cache_escrita_*`), por lo que la entrada fresca facturable a tarifa base es la diferencia no cacheada.
    En OpenCode (`neon` y `deepseek`), `tokens.reasoning` va aparte de `tokens.output` y se factura a tarifa de salida;
    en Codex `output_tokens` ya incluye `reasoning_output_tokens`, y en Claude `output_tokens` incluye thinking.
    """
    tarifa = TARIFAS_USD_POR_1M[agente]
    total_entrada = int(uso.get("entrada") or 0)
    cache_leida = int(uso.get("cache_leida") or 0)
    c5 = int(uso.get("cache_escrita_5m") or 0)
    c1 = int(uso.get("cache_escrita_1h") or 0)
    entrada_fresca = max(0, total_entrada - cache_leida - c5 - c1)
    razonamiento = int(uso.get("razonamiento") or 0) if agente in ("neon", "deepseek") else 0
    salida_facturable = int(uso.get("salida") or 0) + razonamiento

    usd = (
        entrada_fresca * tarifa["entrada"]
        + cache_leida * tarifa["cache_leida"]
        + c5 * tarifa["cache_escrita_5m"]
        + c1 * tarifa["cache_escrita_1h"]
        + salida_facturable * tarifa["salida"]
    ) / 1_000_000

    return {
        "coste_lista_usd": round(usd, 4),
        "coste_herramienta_usd": round(float(coste_herramienta), 4) if coste_herramienta is not None else None,
        "desglose": {
            "entrada_fresca": entrada_fresca,
            "cache_leida": cache_leida,
            "cache_escrita": c5 + c1,
            "salida": int(uso.get("salida") or 0),
            "razonamiento_facturado_aparte": razonamiento,
            "salida_facturable": salida_facturable,
        },
    }


def sumar_uso(usos: list[dict]) -> dict:
    claves = ("peticiones", "entrada", "cache_leida", "cache_escrita_5m", "cache_escrita_1h", "salida", "razonamiento")
    return {k: sum(int((u or {}).get(k) or 0) for u in usos) for k in claves}
