#!/usr/bin/env python3
"""
Script de teste para inspecionar payloads salvos.
Mostra exemplos de como processar os dados.
"""

import json
import base64
from io import BytesIO
from PIL import Image
from pathlib import Path

def test_read_jsonl():
    """Exemplo: Ler arquivo JSONL linha por linha"""
    print("="*80)
    print("TESTE 1: Lendo game_states.jsonl")
    print("="*80)
    
    # Procurar qualquer arquivo game_states.jsonl
    game_logs = Path("game_logs")
    jsonl_files = list(game_logs.glob("*/game_states.jsonl"))
    
    if not jsonl_files:
        print("❌ Nenhum arquivo game_states.jsonl encontrado")
        print("   Execute primeiro: uv run python run.py --local --games <game>")
        return
    
    jsonl_file = jsonl_files[0]
    game_name = jsonl_file.parent.name
    
    print(f"📂 Arquivo: {jsonl_file}")
    print(f"🎮 Jogo: {game_name}")
    print()
    
    # Ler primeiras 3 linhas
    with open(jsonl_file, "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            if i > 3:  # Apenas 3 primeiras
                break
            
            state = json.loads(line)
            
            print(f"\n--- Step {state['iteration']} ---")
            print(f"Ação: {state['action']}")
            print(f"Score: {state['current_score']}")
            print(f"Estado (primeiros 100 chars): {state['obs']['obs_str'][:100]}...")
            
            # Verificar se tem screenshot
            if state['obs'].get('obs_image'):
                print(f"Screenshot: ✅ Disponível (base64)")
            else:
                print(f"Screenshot: ❌ Não disponível")
    
    print("\n✅ Teste 1 completo!")

def test_extract_screenshot():
    """Exemplo: Extrair screenshot de JSONL"""
    print("\n" + "="*80)
    print("TESTE 2: Extraindo screenshot do JSONL")
    print("="*80)
    
    # Procurar arquivo
    game_logs = Path("game_logs")
    jsonl_files = list(game_logs.glob("*/game_states.jsonl"))
    
    if not jsonl_files:
        print("❌ Nenhum arquivo encontrado")
        return
    
    jsonl_file = jsonl_files[0]
    
    # Ler primeira linha com screenshot
    with open(jsonl_file, "r", encoding="utf-8") as f:
        for line in f:
            state = json.loads(line)
            
            if state['obs'].get('obs_image'):
                # Decodificar base64
                img_data = base64.b64decode(state['obs']['obs_image'])
                img = Image.open(BytesIO(img_data))
                
                # Salvar
                output_path = "test_screenshot.png"
                img.save(output_path)
                
                print(f"✅ Screenshot extraído!")
                print(f"   Step: {state['iteration']}")
                print(f"   Tamanho: {img.size}")
                print(f"   Modo: {img.mode}")
                print(f"   Salvo em: {output_path}")
                
                break
        else:
            print("❌ Nenhum screenshot encontrado no arquivo")
    
    print("\n✅ Teste 2 completo!")

def test_action_distribution():
    """Exemplo: Analisar distribuição de ações"""
    print("\n" + "="*80)
    print("TESTE 3: Distribuição de ações")
    print("="*80)
    
    # Procurar arquivo
    game_logs = Path("game_logs")
    jsonl_files = list(game_logs.glob("*/game_states.jsonl"))
    
    if not jsonl_files:
        print("❌ Nenhum arquivo encontrado")
        return
    
    jsonl_file = jsonl_files[0]
    game_name = jsonl_file.parent.name
    
    print(f"📂 Analisando: {game_name}")
    print()
    
    # Contar ações
    actions = {}
    total = 0
    
    with open(jsonl_file, "r", encoding="utf-8") as f:
        for line in f:
            state = json.loads(line)
            action = state['action']
            actions[action] = actions.get(action, 0) + 1
            total += 1
    
    # Mostrar distribuição
    print(f"Total de steps: {total}")
    print(f"Ações únicas: {len(actions)}")
    print()
    print("Distribuição:")
    
    for action, count in sorted(actions.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / total) * 100
        bar = "█" * int(percentage / 2)
        print(f"  {action:30s}: {count:5d}x ({percentage:5.1f}%) {bar}")
    
    print("\n✅ Teste 3 completo!")

def test_score_progression():
    """Exemplo: Analisar progressão de score"""
    print("\n" + "="*80)
    print("TESTE 4: Progressão de score")
    print("="*80)
    
    # Procurar arquivo
    game_logs = Path("game_logs")
    jsonl_files = list(game_logs.glob("*/game_states.jsonl"))
    
    if not jsonl_files:
        print("❌ Nenhum arquivo encontrado")
        return
    
    jsonl_file = jsonl_files[0]
    
    # Coletar scores
    scores = []
    
    with open(jsonl_file, "r", encoding="utf-8") as f:
        for line in f:
            state = json.loads(line)
            scores.append(state['current_score'])
    
    # Estatísticas
    print(f"Total de steps: {len(scores)}")
    print(f"Score inicial: {scores[0]}")
    print(f"Score final: {scores[-1]}")
    print(f"Score máximo: {max(scores)}")
    print(f"Score mínimo: {min(scores)}")
    print(f"Score médio: {sum(scores) / len(scores):.2f}")
    
    # Mostrar progressão (a cada 10%)
    print("\nProgressão:")
    step_size = len(scores) // 10
    for i in range(0, len(scores), step_size):
        if i < len(scores):
            print(f"  Step {i:4d}: Score = {scores[i]:5d}")
    
    print("\n✅ Teste 4 completo!")

def test_game_info():
    """Exemplo: Inspecionar game_info"""
    print("\n" + "="*80)
    print("TESTE 5: Inspecionando game_info")
    print("="*80)
    
    # Procurar arquivo
    game_logs = Path("game_logs")
    jsonl_files = list(game_logs.glob("*/game_states.jsonl"))
    
    if not jsonl_files:
        print("❌ Nenhum arquivo encontrado")
        return
    
    jsonl_file = jsonl_files[0]
    
    # Ler primeira linha
    with open(jsonl_file, "r", encoding="utf-8") as f:
        first_line = f.readline()
        state = json.loads(first_line)
    
    game_info = state['obs']['game_info']
    
    print("Campos disponíveis em game_info:")
    for key, value in game_info.items():
        value_str = str(value)
        if len(value_str) > 100:
            value_str = value_str[:100] + "..."
        print(f"  - {key}: {value_str}")
    
    print("\n✅ Teste 5 completo!")

def main():
    print("""
╔════════════════════════════════════════════════════════════════╗
║           TESTE DE INSPEÇÃO DE PAYLOADS                        ║
╚════════════════════════════════════════════════════════════════╝

Este script demonstra como acessar e processar os dados salvos.

Executando testes...
""")
    
    try:
        test_read_jsonl()
        test_extract_screenshot()
        test_action_distribution()
        test_score_progression()
        test_game_info()
        
        print("\n" + "="*80)
        print("✅ TODOS OS TESTES COMPLETOS!")
        print("="*80)
        print("\n💡 Próximos passos:")
        print("   1. Veja o screenshot extraído: test_screenshot.png")
        print("   2. Use analyze_game_data.py para análise completa")
        print("   3. Adapte estes exemplos para suas necessidades")
        
    except Exception as e:
        print(f"\n❌ Erro durante testes: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
