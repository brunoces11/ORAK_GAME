# 🎮 Como Acessar Dados do Jogo (Payload + Screenshots)

## 📦 Estrutura do Payload de Observação

Quando o agente recebe uma observação do jogo, ele recebe um **dicionário Python** com esta estrutura:

```python
obs = {
    "obs_str": str,           # Estado textual do jogo (posições, objetos, etc.)
    "obs_image": PIL.Image,   # Screenshot como objeto PIL Image
    "obs_image_str": str,     # String vazia (mantido por compatibilidade)
    "game_info": dict         # Informações adicionais do jogo
}
```

---

## 📍 Onde o Agente Recebe os Dados?

### **No método `act()` do agente:**

```python
# agents/openai_mario.py (exemplo)
class OpenAIMarioAgent:
    def act(self, obs):
        # ← AQUI você recebe o payload completo!
        
        # Acessar texto do estado
        state_text = obs["obs_str"]
        
        # Acessar screenshot
        screenshot = obs["obs_image"]  # PIL.Image object
        
        # Acessar informações extras
        game_info = obs["game_info"]
        
        # Decidir ação...
        return "Jump Level: 3"
```

---

## 🔍 Como Inspecionar os Dados Durante Execução?

### **Opção 1: Adicionar Prints no Agente**

```python
# agents/openai_mario.py
def act(self, obs):
    # Imprimir estrutura do payload
    print("\n" + "="*60)
    print("📦 PAYLOAD RECEBIDO:")
    print("="*60)
    
    # 1. Estado textual
    print("\n📝 Estado Textual (obs_str):")
    print(obs["obs_str"])
    
    # 2. Screenshot info
    print("\n🖼️ Screenshot (obs_image):")
    if obs["obs_image"]:
        print(f"  - Tipo: {type(obs['obs_image'])}")
        print(f"  - Tamanho: {obs['obs_image'].size}")
        print(f"  - Modo: {obs['obs_image'].mode}")
    else:
        print("  - Nenhum screenshot disponível")
    
    # 3. Game info
    print("\n📊 Game Info:")
    for key, value in obs["game_info"].items():
        print(f"  - {key}: {value}")
    
    print("="*60 + "\n")
    
    # Continuar com a lógica normal...
    action = "Jump Level: 0"
    return action
```

### **Opção 2: Salvar Screenshots em Disco**

```python
# agents/openai_mario.py
import os
from datetime import datetime

class OpenAIMarioAgent:
    def __init__(self):
        self.client = openai.OpenAI()
        self.step_count = 0
        
        # Criar diretório para screenshots
        self.screenshot_dir = "debug_screenshots/super_mario"
        os.makedirs(self.screenshot_dir, exist_ok=True)
    
    def act(self, obs):
        self.step_count += 1
        
        # Salvar screenshot
        if obs["obs_image"]:
            screenshot_path = os.path.join(
                self.screenshot_dir,
                f"step_{self.step_count:04d}.png"
            )
            obs["obs_image"].save(screenshot_path)
            print(f"📸 Screenshot salvo: {screenshot_path}")
        
        # Salvar payload completo em JSON
        payload_path = os.path.join(
            self.screenshot_dir,
            f"step_{self.step_count:04d}_payload.json"
        )
        
        import json
        with open(payload_path, "w", encoding="utf-8") as f:
            json.dump({
                "step": self.step_count,
                "obs_str": obs["obs_str"],
                "game_info": obs["game_info"],
                "screenshot_saved": screenshot_path
            }, f, indent=2, ensure_ascii=False)
        
        # Continuar com lógica normal...
        action = "Jump Level: 0"
        return action
```

---

## 📂 Onde os Dados São Salvos Automaticamente?

O framework **JÁ SALVA** todos os dados automaticamente em:

```
game_logs/{game_name}/game_states.jsonl
```

### **Estrutura do arquivo `game_states.jsonl`:**

Cada linha é um JSON com:

```json
{
  "iteration": 1,
  "obs": {
    "obs_str": "Position of Mario: (100, 40)\nPositions of all objects:\n- Monster Goombas: (140, 40)",
    "obs_image": "base64_encoded_screenshot_here...",
    "obs_image_str": "",
    "game_info": {
      "task_description": "Navigate through the level...",
      "prev_state_str": null
    }
  },
  "action": "Jump Level: 3",
  "result": {
    "score": 10,
    "is_finished": false,
    "avg_score": 10
  },
  "current_score": 10
}
```

### **Como ler e analisar:**

```python
import json
import base64
from PIL import Image
from io import BytesIO

# Ler arquivo JSONL
with open("game_logs/super_mario/game_states.jsonl", "r") as f:
    for line in f:
        state = json.loads(line)
        
        iteration = state["iteration"]
        obs_text = state["obs"]["obs_str"]
        action = state["action"]
        score = state["current_score"]
        
        print(f"\n=== Step {iteration} ===")
        print(f"Estado: {obs_text[:100]}...")
        print(f"Ação: {action}")
        print(f"Score: {score}")
        
        # Decodificar screenshot
        if state["obs"]["obs_image"]:
            img_data = base64.b64decode(state["obs"]["obs_image"])
            img = Image.open(BytesIO(img_data))
            img.save(f"screenshots/step_{iteration}.png")
            print(f"Screenshot salvo: screenshots/step_{iteration}.png")
```

---

## 🎯 Exemplos Práticos por Jogo

### **Super Mario**

```python
# Exemplo de obs_str para Super Mario
"""
Position of Mario: (100, 40)
Positions of all objects:
- Bricks: [(140, 90), (170, 90)]
- Question Blocks: [(200, 90)]
- Monster Goombas: [(150, 40), (170, 40)]
- Warp Pipes: [(300, 100, 60)]
- Flag: (3000, 40)
"""

# Exemplo de game_info
{
    "task_description": "Navigate through the level and reach the flagpole...",
    "prev_state_str": "Position of Mario: (90, 40)..."
}
```

### **Pokémon Red**

```python
# Exemplo de obs_str para Pokémon
"""
Player Position: (5, 3)
Map: pallet_town
Badges: 0
Party: [Pikachu (Lv 5, HP: 20/20)]
Available Actions:
- press_button(A)
- press_button(B)
- use_tool(move_to, (x=6, y=3))
"""

# Exemplo de game_info
{
    "task_description": "Collect all 8 gym badges...",
    "flags_collected": 0,
    "total_flags": 7
}
```

### **2048**

```python
# Exemplo de obs_str para 2048
"""
Board State:
[2, 4, 0, 0]
[0, 0, 0, 0]
[0, 0, 2, 0]
[0, 0, 0, 0]

Current Score: 8
Available Moves: up, down, left, right
"""

# Exemplo de game_info
{
    "task_description": "Combine tiles to reach 2048...",
    "current_score": 8,
    "max_tile": 4
}
```

### **StarCraft II**

```python
# Exemplo de obs_str para StarCraft II
"""
Resources: Minerals: 50, Vespene: 0
Units:
- Nexus (1): Health 1000/1000
- Probe (12): Gathering minerals
- Pylon (0): Not built

Enemy Units Visible: 0

Available Actions (max 5 per step):
1. BUILD PYLON
2. TRAIN PROBE
3. BUILD GATEWAY
...
"""

# Exemplo de game_info
{
    "task_description": "Build a base and defeat the enemy...",
    "game_time": "00:02:30",
    "supply": "12/15"
}
```

---

## 🛠️ Script de Análise Completo

Crie um arquivo `analyze_game_data.py`:

```python
#!/usr/bin/env python3
"""
Script para analisar dados salvos de uma execução do jogo.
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
        game_name: Nome do jogo (ex: "super_mario", "pokemon_red")
        output_dir: Diretório para salvar análise
    """
    # Criar diretórios
    output_path = Path(output_dir) / game_name
    screenshots_path = output_path / "screenshots"
    screenshots_path.mkdir(parents=True, exist_ok=True)
    
    # Ler arquivo JSONL
    states_file = Path("game_logs") / game_name / "game_states.jsonl"
    
    if not states_file.exists():
        print(f"❌ Arquivo não encontrado: {states_file}")
        return
    
    print(f"📂 Analisando: {states_file}")
    print(f"📁 Salvando em: {output_path}")
    
    # Estatísticas
    stats = {
        "total_steps": 0,
        "actions": {},
        "scores": [],
        "episodes": []
    }
    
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
                
                # Extrair screenshot
                if state["obs"].get("obs_image"):
                    try:
                        img_data = base64.b64decode(state["obs"]["obs_image"])
                        img = Image.open(BytesIO(img_data))
                        
                        screenshot_file = screenshots_path / f"step_{iteration:04d}.png"
                        img.save(screenshot_file)
                        
                        if iteration % 10 == 0:  # Log a cada 10 steps
                            print(f"  ✅ Step {iteration}: Score={score}, Action={action}")
                    except Exception as e:
                        print(f"  ⚠️  Erro ao decodificar screenshot step {iteration}: {e}")
                
                # Salvar payload completo (a cada 10 steps)
                if iteration % 10 == 0:
                    payload_file = output_path / f"step_{iteration:04d}_payload.json"
                    with open(payload_file, "w", encoding="utf-8") as pf:
                        # Remover imagem base64 para não poluir o JSON
                        state_copy = state.copy()
                        if "obs" in state_copy and "obs_image" in state_copy["obs"]:
                            state_copy["obs"]["obs_image"] = f"<saved to {screenshot_file.name}>"
                        
                        json.dump(state_copy, pf, indent=2, ensure_ascii=False)
                
            except Exception as e:
                print(f"  ❌ Erro na linha {line_num}: {e}")
    
    # Salvar estatísticas
    stats_file = output_path / "statistics.json"
    with open(stats_file, "w", encoding="utf-8") as f:
        json.dump({
            "total_steps": stats["total_steps"],
            "unique_actions": len(stats["actions"]),
            "action_distribution": stats["actions"],
            "final_score": stats["scores"][-1] if stats["scores"] else 0,
            "max_score": max(stats["scores"]) if stats["scores"] else 0,
            "avg_score": sum(stats["scores"]) / len(stats["scores"]) if stats["scores"] else 0
        }, f, indent=2)
    
    print(f"\n✅ Análise completa!")
    print(f"   - {stats['total_steps']} steps processados")
    print(f"   - {len(list(screenshots_path.glob('*.png')))} screenshots salvos")
    print(f"   - Estatísticas: {stats_file}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Uso: python analyze_game_data.py <game_name>")
        print("Exemplos:")
        print("  python analyze_game_data.py super_mario")
        print("  python analyze_game_data.py pokemon_red")
        print("  python analyze_game_data.py twenty_fourty_eight")
        sys.exit(1)
    
    game_name = sys.argv[1]
    analyze_game_states(game_name)
```

### **Como usar:**

```bash
# Após rodar o jogo
uv run python run.py --local --games super_mario

# Analisar os dados
python analyze_game_data.py super_mario

# Resultado:
# analysis/super_mario/
#   ├── screenshots/
#   │   ├── step_0001.png
#   │   ├── step_0002.png
#   │   └── ...
#   ├── step_0010_payload.json
#   ├── step_0020_payload.json
#   └── statistics.json
```

---

## 📊 Visualizar Screenshots em Sequência

Crie `view_screenshots.py`:

```python
#!/usr/bin/env python3
"""
Visualiza screenshots em sequência (como um vídeo).
"""

import os
import time
from PIL import Image
from pathlib import Path

def play_screenshots(game_name: str, fps: int = 2):
    """
    Mostra screenshots em sequência.
    
    Args:
        game_name: Nome do jogo
        fps: Frames por segundo (velocidade)
    """
    screenshots_dir = Path("analysis") / game_name / "screenshots"
    
    if not screenshots_dir.exists():
        print(f"❌ Diretório não encontrado: {screenshots_dir}")
        print("Execute primeiro: python analyze_game_data.py <game_name>")
        return
    
    screenshots = sorted(screenshots_dir.glob("step_*.png"))
    
    if not screenshots:
        print(f"❌ Nenhum screenshot encontrado em {screenshots_dir}")
        return
    
    print(f"🎬 Reproduzindo {len(screenshots)} screenshots a {fps} FPS")
    print("   Pressione Ctrl+C para parar")
    
    try:
        for screenshot in screenshots:
            img = Image.open(screenshot)
            img.show(title=f"Step {screenshot.stem}")
            time.sleep(1 / fps)
    except KeyboardInterrupt:
        print("\n⏹️  Reprodução interrompida")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Uso: python view_screenshots.py <game_name> [fps]")
        print("Exemplo: python view_screenshots.py super_mario 5")
        sys.exit(1)
    
    game_name = sys.argv[1]
    fps = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    
    play_screenshots(game_name, fps)
```

---

## 🎯 Resumo - Onde Acessar os Dados

| Dado | Onde Acessar | Formato |
|------|--------------|---------|
| **Payload completo** | `agent.act(obs)` | Dict Python |
| **Estado textual** | `obs["obs_str"]` | String |
| **Screenshot** | `obs["obs_image"]` | PIL.Image |
| **Game info** | `obs["game_info"]` | Dict |
| **Histórico completo** | `game_logs/{game}/game_states.jsonl` | JSONL |
| **Screenshots salvos** | Extrair de `game_states.jsonl` | Base64 → PNG |

---

## 💡 Dicas para Análise de Estratégia

### **1. Analisar Padrões de Ação**

```python
# Contar quais ações são mais usadas
actions = {}
with open("game_logs/super_mario/game_states.jsonl") as f:
    for line in f:
        state = json.loads(line)
        action = state["action"]
        actions[action] = actions.get(action, 0) + 1

print("Distribuição de ações:")
for action, count in sorted(actions.items(), key=lambda x: x[1], reverse=True):
    print(f"  {action}: {count}x")
```

### **2. Correlacionar Ações com Score**

```python
# Ver quais ações levam a aumento de score
with open("game_logs/super_mario/game_states.jsonl") as f:
    prev_score = 0
    for line in f:
        state = json.loads(line)
        action = state["action"]
        score = state["current_score"]
        
        if score > prev_score:
            print(f"✅ Score aumentou: {action} → +{score - prev_score}")
        
        prev_score = score
```

### **3. Identificar Momentos Críticos**

```python
# Encontrar steps onde o agente morreu ou perdeu
with open("game_logs/super_mario/game_states.jsonl") as f:
    for line in f:
        state = json.loads(line)
        
        if state["result"]["is_finished"]:
            iteration = state["iteration"]
            score = state["current_score"]
            action = state["action"]
            
            print(f"🎮 Game Over no step {iteration}")
            print(f"   Última ação: {action}")
            print(f"   Score final: {score}")
```

---

Agora você tem acesso completo a todos os dados! Quer que eu crie algum script específico para analisar algo em particular?
