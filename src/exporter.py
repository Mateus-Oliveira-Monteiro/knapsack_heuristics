"""
Exporter module for Knapsack results: CSV, JSON, and standalone HTML with embedded SVG charts.
"""
import csv
import json
import os
from typing import Dict, Any, List


def export_csv(summary_data: List[Dict[str, Any]], filepath: str):
    """Exports summary benchmark data to CSV."""
    if not summary_data:
        return

    headers = [
        "Instancia",
        "N_Itens",
        "Capacidade",
        "Otimo_Conhecido",
        "Algoritmo",
        "Num_Execucoes",
        "Melhor_Lucro",
        "Lucro_Medio",
        "Desvio_Padrao",
        "Pior_Lucro",
        "Melhor_GAP_Percent",
        "GAP_Medio_Percent",
        "Tempo_Medio_ms",
        "Desvio_Tempo_ms",
        "Melhor_Tempo_ms",
        "Total_Iteracoes_Geracoes",
        "Iteracao_Media_Melhor",
        "Parametros"
    ]

    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(headers)

        for row in summary_data:
            params_str = ", ".join(f"{k}={v}" for k, v in row["parameters"].items())
            writer.writerow([
                row["instance"],
                row["n_items"],
                row["capacity"],
                row["optimal_profit"],
                row["algorithm"],
                row["num_runs"],
                row["best_profit"],
                f"{row['mean_profit']:.2f}",
                f"{row['std_profit']:.2f}",
                row["worst_profit"],
                f"{row['best_gap_percent']:.4f}%",
                f"{row['mean_gap_percent']:.4f}%",
                f"{row['mean_time_ms']:.3f}",
                f"{row['std_time_ms']:.3f}",
                f"{row['best_time_ms']:.3f}",
                row["total_iterations"],
                f"{row['mean_iter_best']:.1f}",
                params_str
            ])


def export_raw_runs_csv(raw_runs: List[Dict[str, Any]], filepath: str):
    """Exports all individual run data to CSV."""
    if not raw_runs:
        return
    
    headers = ["Instancia", "Algoritmo", "Seed", "Lucro", "Peso", "Tempo_ms", "Iteracao_Melhor", "GAP_Percent"]
    with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(headers)
        for r in raw_runs:
            writer.writerow([
                r["instance"],
                r["algorithm"],
                r["seed"],
                r["profit"],
                r["weight"],
                r["time_ms"],
                r["iter_best"],
                r["gap_percent"]
            ])


def generate_svg_chart(curves_by_algo: Dict[str, List[float]], title: str, width: int = 550, height: int = 260) -> str:
    """Generates a standalone responsive SVG line chart comparing algorithms."""
    padding_left = 60
    padding_bottom = 35
    padding_top = 30
    padding_right = 20

    chart_w = width - padding_left - padding_right
    chart_h = height - padding_top - padding_bottom

    # Find min and max across all curves
    all_vals = [v for curve in curves_by_algo.values() for v in curve]
    if not all_vals:
        return ""
    min_val = min(all_vals)
    max_val = max(all_vals)
    if min_val == max_val:
        min_val = max_val * 0.9 if max_val > 0 else 0
        max_val = max_val * 1.1 if max_val > 0 else 1

    max_steps = max(len(curve) for curve in curves_by_algo.values())
    if max_steps <= 1:
        max_steps = 2

    colors = {
        "ILS": "#2563eb",         # Blue
        "GA": "#16a34a",          # Green
        "TabuSearch": "#dc2626",  # Red
    }

    svg = [
        f'<svg viewBox="0 0 {width} {height}" class="chart-svg" xmlns="http://www.w3.org/2000/svg">',
        f'<rect width="{width}" height="{height}" fill="#f8fafc" rx="8" />',
        f'<text x="{width/2}" y="20" text-anchor="middle" font-family="system-ui, sans-serif" font-size="13" font-weight="600" fill="#1e293b">{title}</text>',
    ]

    # Grid lines and Y labels
    num_y_ticks = 4
    for i in range(num_y_ticks + 1):
        y_val = min_val + (max_val - min_val) * (i / num_y_ticks)
        y_pos = padding_top + chart_h - (i / num_y_ticks) * chart_h
        svg.append(f'<line x1="{padding_left}" y1="{y_pos}" x2="{width - padding_right}" y2="{y_pos}" stroke="#e2e8f0" stroke-width="1" stroke-dasharray="3,3" />')
        svg.append(f'<text x="{padding_left - 8}" y="{y_pos + 4}" text-anchor="end" font-family="system-ui, sans-serif" font-size="10" fill="#64748b">{y_val:.0f}</text>')

    # X axis label
    svg.append(f'<text x="{padding_left + chart_w/2}" y="{height - 8}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="10" fill="#64748b">Iterações / Gerações (0 a {max_steps - 1})</text>')

    # Plot curves
    legend_items = []
    for algo, curve in curves_by_algo.items():
        color = colors.get(algo, "#6b7280")
        points = []
        for step, val in enumerate(curve):
            x = padding_left + (step / (max_steps - 1)) * chart_w
            y = padding_top + chart_h - ((val - min_val) / (max_val - min_val)) * chart_h
            points.append(f"{x:.1f},{y:.1f}")
        
        polyline_pts = " ".join(points)
        svg.append(f'<polyline fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" points="{polyline_pts}" />')
        legend_items.append(f'<span style="color: {color}; font-weight: bold; margin-right: 15px;">— {algo}</span>')

    svg.append('</svg>')
    legend_html = f'<div style="text-align: center; font-size: 11px; margin-top: 4px;">{"".join(legend_items)}</div>'
    return "".join(svg) + legend_html


def export_html_report(benchmark_results: Dict[str, Any], filepath: str):
    """Generates an HTML report with interactive cards, tables, and convergence curves."""
    summary = benchmark_results["summary"]
    convergence = benchmark_results["convergence"]

    # Generate charts for all instances
    charts_html = []
    for inst_name, algos in convergence.items():
        curves = {algo: data["average_curve"] for algo, data in algos.items()}
        svg_chart = generate_svg_chart(curves, f"Convergência Média: {inst_name}")
        charts_html.append(f"""
        <div class="chart-card">
            <h3>Instância: {inst_name}</h3>
            {svg_chart}
        </div>
        """)

    table_rows = []
    for r in summary:
        gap_badge = f'<span class="badge badge-success">0.00%</span>' if r['mean_gap_percent'] == 0 else f'<span class="badge badge-warning">{r["mean_gap_percent"]:.2f}%</span>'
        algo_class = f"algo-{r['algorithm'].lower()}"
        params_str = "<br>".join(f"<b>{k}</b>: {v}" for k, v in r["parameters"].items())
        table_rows.append(f"""
        <tr>
            <td><b>{r['instance']}</b></td>
            <td>{r['n_items']}</td>
            <td>{r['capacity']:,}</td>
            <td><b>{r['optimal_profit']:,}</b></td>
            <td><span class="algo-tag {algo_class}">{r['algorithm']}</span></td>
            <td><b>{r['best_profit']:,}</b></td>
            <td>{r['mean_profit']:.2f} ± {r['std_profit']:.2f}</td>
            <td>{r['best_gap_percent']:.2f}%</td>
            <td>{gap_badge}</td>
            <td>{r['mean_time_ms']:.2f} ms</td>
            <td>{r['total_iterations']} (melhor na {r['mean_iter_best']:.1f})</td>
            <td class="params-cell">{params_str}</td>
        </tr>
        """)

    html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Otimização da Mochila 0-1 - Comparação de Heurísticas</title>
    <style>
        :root {{
            --primary: #1e40af;
            --bg: #0f172a;
            --card-bg: #ffffff;
            --text-dark: #1e293b;
            --text-muted: #64748b;
            --border: #e2e8f0;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background: #f1f5f9;
            color: var(--text-dark);
            padding: 24px;
        }}
        .container {{
            max-width: 1300px;
            margin: 0 auto;
        }}
        header {{
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            color: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 24px;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        }}
        header h1 {{ font-size: 26px; margin-bottom: 8px; }}
        header p {{ font-size: 14px; opacity: 0.9; }}
        
        .grid-summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }}
        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
            border: 1px solid var(--border);
        }}
        .stat-card .label {{ font-size: 12px; color: var(--text-muted); font-weight: 600; text-transform: uppercase; }}
        .stat-card .value {{ font-size: 24px; font-weight: 700; color: var(--primary); margin-top: 4px; }}

        .section-card {{
            background: white;
            padding: 24px;
            border-radius: 12px;
            margin-bottom: 24px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            border: 1px solid var(--border);
        }}
        .section-card h2 {{
            font-size: 18px;
            margin-bottom: 16px;
            color: #0f172a;
            border-bottom: 2px solid #f1f5f9;
            padding-bottom: 8px;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
            text-align: left;
        }}
        th, td {{
            padding: 10px 12px;
            border-bottom: 1px solid var(--border);
        }}
        th {{
            background: #f8fafc;
            color: #475569;
            font-weight: 600;
            position: sticky;
            top: 0;
        }}
        tr:hover {{ background: #f8fafc; }}

        .badge {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 9999px;
            font-size: 11px;
            font-weight: 600;
        }}
        .badge-success {{ background: #dcfce7; color: #166534; }}
        .badge-warning {{ background: #fef3c7; color: #92400e; }}
        
        .algo-tag {{
            padding: 3px 8px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 11px;
        }}
        .algo-ils {{ background: #dbeafe; color: #1e40af; }}
        .algo-ga, .algo-geneticalgorithm {{ background: #dcfce7; color: #15803d; }}
        .algo-tabusearch {{ background: #fee2e2; color: #b91c1c; }}
        .params-cell {{ font-size: 11px; color: #64748b; line-height: 1.3; }}

        .charts-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
            gap: 20px;
        }}
        .chart-card {{
            background: white;
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 16px;
        }}
        .chart-card h3 {{
            font-size: 14px;
            margin-bottom: 10px;
            color: #334155;
        }}
        .chart-svg {{
            width: 100%;
            height: auto;
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Relatório Experimental: Problema da Mochila 0-1</h1>
            <p>Comparação de Heurísticas Locais (Iterated Local Search, Tabu Search) e Populacionais (Algoritmo Genético) em 9 instâncias (P01 a P08 e Pisinger 100 itens).</p>
        </header>

        <div class="grid-summary">
            <div class="stat-card">
                <div class="label">Instâncias Avaliadas</div>
                <div class="value">9 Bases</div>
            </div>
            <div class="stat-card">
                <div class="label">Repetições por Instância</div>
                <div class="value">30 Execuções</div>
            </div>
            <div class="stat-card">
                <div class="label">Meta-Heurística Local</div>
                <div class="value">ILS / Tabu</div>
            </div>
            <div class="stat-card">
                <div class="label">Meta-Heurística Populacional</div>
                <div class="value">Genético (AG)</div>
            </div>
        </div>

        <div class="section-card">
            <h2>Tabela Comparativa de Resultados (Médias sobre 30 execuções independentes)</h2>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr>
                            <th>Instância</th>
                            <th>Itens (N)</th>
                            <th>Capacidade</th>
                            <th>Ótimo</th>
                            <th>Algoritmo</th>
                            <th>Melhor Lucro</th>
                            <th>Média ± DP</th>
                            <th>GAP Melhor</th>
                            <th>GAP Médio</th>
                            <th>Tempo Médio</th>
                            <th>Iterações / Geração Melhor</th>
                            <th>Parâmetros</th>
                        </tr>
                    </thead>
                    <tbody>
                        {"".join(table_rows)}
                    </tbody>
                </table>
            </div>
        </div>

        <div class="section-card">
            <h2>Curvas de Convergência Média por Instância</h2>
            <div class="charts-grid">
                {"".join(charts_html)}
            </div>
        </div>
    </div>
</body>
</html>
"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html_content)


def export_all_results(benchmark_data: Dict[str, Any], results_dir: str):
    """Saves CSV, HTML and JSON files to results directory."""
    os.makedirs(results_dir, exist_ok=True)
    
    csv_summary_path = os.path.join(results_dir, "resultados_mochila.csv")
    csv_raw_path = os.path.join(results_dir, "resultados_detalhados.csv")
    html_path = os.path.join(results_dir, "resultados_mochila.html")
    json_path = os.path.join(results_dir, "resultados_completos.json")
    conv_path = os.path.join(results_dir, "curvas_convergencia.json")

    export_csv(benchmark_data["summary"], csv_summary_path)
    export_raw_runs_csv(benchmark_data["raw_runs"], csv_raw_path)
    export_html_report(benchmark_data, html_path)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(benchmark_data["summary"], f, indent=2)

    with open(conv_path, "w", encoding="utf-8") as f:
        json.dump(benchmark_data["convergence"], f, indent=2)

    print(f"\n[OK] Resultados exportados com sucesso em:")
    print(f" - CSV Resumo: {csv_summary_path}")
    print(f" - CSV Detalhado: {csv_raw_path}")
    print(f" - HTML Visualizador Interativo: {html_path}")
    print(f" - JSON Completo: {json_path}")
    print(f" - JSON Convergência: {conv_path}")
