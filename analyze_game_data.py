#!/usr/bin/env python3
"""
Script para analisar dados salvos de uma execução do jogo.
Extrai screenshots, payloads e estatísticas de game_states.jsonl
"""

import json
import base64
import os
from PIL import Image
from io import BytesIO
from pathlib import Path

def analyze_game_states(game_name: str, output_dir: str = "analysis"):
    """
    Analisa game_states.jsonl e extrai screenshots + estatísticas.
    
    Args:
        game_name: Nome do jogo (ex: "super_mario", "pokemon_red", "twenty_fourty_eight")
        output_dir: Diretório para salvar análise
    """
    # Criar diretórios
    output_path = Path(output_dir) / game_name
    screenshots_path = output_path / "screenshots"
    payloads_path = output_path / "payloads"
    screenshots_path.mkdir(parents=True, exist_ok=True)
    payloads_path.mkdir(parents=True, exist_ok=True)
    
    # Ler arquivo JSONL
    states_file = Path("game_logs") / game_name / "game_states.jsonl"
    
    if not states_file.exists():
        print(f"❌ Arquivo não encontrado: {states_file}")
        print(f"   Execute primeiro: uv run python run.py --local --games {game_name}")
        return
    
    print(f"📂 Analisando: {states_file}")
    print(f"📁 Salvando em: {output_path}")
    print()
    
    # Estatísticas
    stats = {
        "total_steps": 0,
        "actions": {},
        "scores": [],
        "score_changes": []
    }
    
    prev_score = 0
    
    # Processar cada linha
    with open(states_file, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            try:
                state = json.loads(line)
                
                iteration = state["iteration"]
                action = state["action"]
                score = state["current_score"]
                
                # Atualizar estatísticas
                stats["total_steps"] += 1
                stats["actions"][action] = stats["actions"].get(action, 0) + 1
                stats["scores"].append(score)
                
                # Rastrear mudanças de score
                if score != prev_score:
                    stats["score_changes"].append({
                        "step": iteration,
                        "action": action,
                        "old_score": prev_score,
                        "new_score": score,
                        "delta": score - prev_score
                    })
                prev_score = score
                
                # Extrair screenshot
                if state["obs"].get("obs_image"):
                    try:
                        img_data = base64.b64decode(state["obs"]["obs_image"])
                        img = Image.open(BytesIO(img_data))
                        
                        screenshot_file = screenshots_path / f"step_{iteration:04d}.png"
                        img.save(screenshot_file)
                        
                        if iteration % 10 == 0:  # Log a cada 10 steps
                            print(f"  ✅ Step {iteration:4d}: Score={score:5d}, Action={action}")
                    except Exception as e:
                        print(f"  ⚠️  Erro ao decodificar screenshot step {iteration}: {e}")
                
                # Salvar payload completo (a cada 10 steps)
                if iteration % 10 == 0:
                    payload_file = payloads_path / f"step_{iteration:04d}.json"
                    with open(payload_file, "w", encoding="utf-8") as pf:
                        # Remover imagem base64 para não poluir o JSON
                        state_copy = state.copy()
                        if "obs" in state_copy and "obs_image" in state_copy["obs"]:
                            state_copy["obs"]["obs_image"] = f"<saved to screenshots/step_{iteration:04d}.png>"
                        
                        json.dump(state_copy, pf, indent=2, ensure_ascii=False)
                
            except Exception as e:
                print(f"  ❌ Erro na linha {line_num}: {e}")
    
    # Calcular estatísticas finais
    final_stats = {
        "game_name": game_name,
        "total_steps": stats["total_steps"],
        "unique_actions": len(stats["actions"]),
        "action_distribution": dict(sorted(stats["actions"].items(), key=lambda x: x[1], reverse=True)),
        "final_score": stats["scores"][-1] if stats["scores"] else 0,
        "max_score": max(stats["scores"]) if stats["scores"] else 0,
        "min_score": min(stats["scores"]) if stats["scores"] else 0,
        "avg_score": sum(stats["scores"]) / len(stats["scores"]) if stats["scores"] else 0,
        "score_changes": stats["score_changes"][:10],  # Top 10 mudanças
        "total_score_changes": len(stats["score_changes"])
    }
    
    # Salvar estatísticas
    stats_file = output_path / "statistics.json"
    with open(stats_file, "w", encoding="utf-8") as f:
        json.dump(final_stats, f, indent=2, ensure_ascii=False)
    
    # Salvar relatório em texto
    report_file = output_path / "report.txt"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(f"{'='*60}\n")
        f.write(f"RELATÓRIO DE ANÁLISE - {game_name.upper()}\n")
        f.write(f"{'='*60}\n\n")
        
        f.write(f"📊 ESTATÍSTICAS GERAIS\n")
        f.write(f"  Total de Steps: {final_stats['total_steps']}\n")
        f.write(f"  Score Final: {final_stats['final_score']}\n")
        f.write(f"  Score Máximo: {final_stats['max_score']}\n")
        f.write(f"  Score Médio: {final_stats['avg_score']:.2f}\n\n")
        
        f.write(f"🎮 DISTRIBUIÇÃO DE AÇÕES\n")
        for action, count in final_stats['action_distribution'].items():
            percentage = (count / final_stats['total_steps']) * 100
            f.write(f"  {action:30s}: {count:5d}x ({percentage:5.1f}%)\n")
        
        f.write(f"\n📈 TOP 10 MUDANÇAS DE SCORE\n")
        for change in final_stats['score_changes']:
            f.write(f"  Step {change['step']:4d}: {change['action']:20s} → {change['delta']:+5d} (score: {change['new_score']})\n")
    
    print(f"\n{'='*60}")
    print(f"✅ ANÁLISE COMPLETA!")
    print(f"{'='*60}")
    print(f"   📊 {stats['total_steps']} steps processados")
    print(f"   🖼️  {len(list(screenshots_path.glob('*.png')))} screenshots salvos em: {screenshots_path}")
    print(f"   📦 {len(list(payloads_path.glob('*.json')))} payloads salvos em: {payloads_path}")
    print(f"   📈 Estatísticas: {stats_file}")
    print(f"   📝 Relatório: {report_file}")
    print(f"\n💡 Próximos passos:")
    print(f"   - Ver screenshots: explorer {screenshots_path}")
    print(f"   - Ler relatório: type {report_file}")
    print(f"   - Ver estatísticas: type {stats_file}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("="*60)
        print("ANALISADOR DE DADOS DO JOGO")
        print("="*60)
        print("\nUso: python analyze_game_data.py <game_name>")
        print("\nJogos disponíveis:")
        print("  - super_mario")
        print("  - pokemon_red")
        print("  - twenty_fourty_eight")
        print("  - star_craft")
        print("\nExemplos:")
        print("  python analyze_game_data.py super_mario")
        print("  python analyze_game_data.py pokemon_red")
        print("  python analyze_game_data.py twenty_fourty_eight")
        sys.exit(1)
    
    game_name = sys.argv[1]
    analyze_game_data(game_name)
