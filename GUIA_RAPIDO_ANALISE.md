# 🚀 Guia Rápido - Análise de Dados do Jogo

## 📋 Resumo

Você tem **3 formas** de acessar os dados (payload + screenshots):

1. **Durante execução** - Ver em tempo real
2. **Após execução** - Analisar histórico completo
3. **No código do agente** - Processar durante decisão

---

## 🎯 Método 1: Ver Dados em Tempo Real (Durante Execução)

### **Passo 1: Configurar Debug Agent**

Edite `agents/config.py`:

```python
# Adicione no topo
from inspect_payload_live import DebugMarioAgent, Debug2048Agent

# Substitua o agente que quer debugar
SuperMarioAgent = DebugMarioAgent
# ou
TwentyFourtyEightAgent = Debug2048Agent
```

### **Passo 2: Rodar o jogo**

```bash
uv run python run.py --local --games super_mario
```

### **Resultado:**

Você verá no terminal:

```
================================================================================
📦 PAYLOAD RECEBIDO - STEP 1
================================================================================

📋 ESTRUTURA DO PAYLOAD:
  Keys: ['obs_str', 'obs_image', 'obs_image_str', 'game_info']

📝 ESTADO TEXTUAL (obs_str):
--------------------------------------------------------------------------------
Position of Mario: (100, 40)
Positions of all objects:
- Bricks: [(140, 90), (170, 90)]
- Monster Goombas: [(150, 40)]
--------------------------------------------------------------------------------

🖼️  SCREENSHOT (obs_image):
  ✅ Screenshot disponível
     - Tipo: <class 'PIL.Image.Image'>
     - Tamanho: (256, 240)
     - Modo: RGB
     - Salvo em: debug_payloads/step_0001.png

📊 GAME INFO:
  - task_description: Navigate through the level...
  - prev_state_str: None

💾 Payload salvo em: debug_payloads/step_0001_payload.json
================================================================================
```

**Arquivos gerados:**
- `debug_payloads/step_0001.png` - Screenshot
- `debug_payloads/step_0001_payload.json` - Payload completo

---

## 📊 Método 2: Analisar Após Execução (Histórico Completo)

### **Passo 1: Rodar o jogo normalmente**

```bash
uv run python run.py --local --games super_mario
```

### **Passo 2: Analisar os dados**

```bash
python analyze_game_data.py super_mario
```

### **Resultado:**

```
📂 Analisando: game_logs\super_mario\game_states.jsonl
📁 Salvando em: analysis\super_mario

  ✅ Step   10: Score=  100, Action=Jump Level: 1
  ✅ Step   20: Score=  150, Action=Jump Level: 2
  ✅ Step   30: Score=  200, Action=Jump Level: 0
  ...

============================================================
✅ ANÁLISE COMPLETA!
============================================================
   📊 100 steps processados
   🖼️  100 screenshots salvos em: analysis\super_mario\screenshots
   📦 10 payloads salvos em: analysis\super_mario\payloads
   📈 Estatísticas: analysis\super_mario\statistics.json
   📝 Relatório: analysis\super_mario\report.txt
```

**Arquivos gerados:**

```
analysis/super_mario/
├── screenshots/
│   ├── step_0001.png
│   ├── step_0002.png
│   └── ... (todos os steps)
├── payloads/
│   ├── step_0010.json  (a cada 10 steps)
│   ├── step_0020.json
│   └── ...
├── statistics.json     (estatísticas completas)
└── report.txt          (relatório legível)
```

### **Ver relatório:**

```bash
type analysis\super_mario\report.txt
```

```
============================================================
RELATÓRIO DE ANÁLISE - SUPER_MARIO
============================================================

📊 ESTATÍSTICAS GERAIS
  Total de Steps: 100
  Score Final: 500
  Score Máximo: 500
  Score Médio: 250.50

🎮 DISTRIBUIÇÃO DE AÇÕES
  Jump Level: 0                 :    45x ( 45.0%)
  Jump Level: 1                 :    30x ( 30.0%)
  Jump Level: 2                 :    15x ( 15.0%)
  Jump Level: 3                 :    10x ( 10.0%)

📈 TOP 10 MUDANÇAS DE SCORE
  Step   12: Jump Level: 1      →   +10 (score: 110)
  Step   25: Jump Level: 2      →   +50 (score: 200)
  ...
```

### **Ver estatísticas JSON:**

```bash
type analysis\super_mario\statistics.json
```

```json
{
  "game_name": "super_mario",
  "total_steps": 100,
  "unique_actions": 4,
  "action_distribution": {
    "Jump Level: 0": 45,
    "Jump Level: 1": 30,
    "Jump Level: 2": 15,
    "Jump Level: 3": 10
  },
  "final_score": 500,
  "max_score": 500,
  "avg_score": 250.5,
  "score_changes": [...]
}
```

### **Ver screenshots:**

```bash
explorer analysis\super_mario\screenshots
```

### **Ver payload específico:**

```bash
type analysis\super_mario\payloads\step_0010.json
```

```json
{
  "iteration": 10,
  "obs": {
    "obs_str": "Position of Mario: (150, 40)\n...",
    "obs_image": "<saved to screenshots/step_0010.png>",
    "game_info": {
      "task_description": "Navigate through the level...",
      "prev_state_str": "Position of Mario: (140, 40)..."
    }
  },
  "action": "Jump Level: 1",
  "result": {
    "score": 110,
    "is_finished": false,
    "avg_score": 110
  },
  "current_score": 110
}
```

---

## 💻 Método 3: Processar no Código do Agente

### **Exemplo: Salvar screenshots durante decisão**

Edite seu agente (ex: `agents/openai_mario.py`):

```python
import os
from PIL import Image

class OpenAIMarioAgent:
    def __init__(self):
        self.client = openai.OpenAI()
        self.step_count = 0
        
        # Criar diretório para debug
        self.debug_dir = "agent_debug/super_mario"
        os.makedirs(self.debug_dir, exist_ok=True)
    
    def act(self, obs):
        self.step_count += 1
        
        # 1. ACESSAR ESTADO TEXTUAL
        state_text = obs["obs_str"]
        print(f"\n📝 Estado: {state_text[:100]}...")
        
        # 2. ACESSAR SCREENSHOT
        screenshot = obs["obs_image"]  # PIL.Image object
        if screenshot:
            # Salvar screenshot
            screenshot_path = os.path.join(
                self.debug_dir,
                f"step_{self.step_count:04d}.png"
            )
            screenshot.save(screenshot_path)
            print(f"🖼️  Screenshot salvo: {screenshot_path}")
        
        # 3. ACESSAR GAME INFO
        game_info = obs["game_info"]
        task = game_info.get("task_description", "N/A")
        prev_state = game_info.get("prev_state_str")
        
        print(f"📊 Task: {task[:50]}...")
        if prev_state:
            print(f"⏮️  Estado anterior: {prev_state[:50]}...")
        
        # 4. USAR OS DADOS PARA DECIDIR
        # ... sua lógica aqui ...
        
        action = "Jump Level: 1"
        return action
```

---

## 🎯 Casos de Uso Práticos

### **1. Debugar por que o agente está falhando**

```bash
# Use Debug Agent para ver exatamente o que está acontecendo
# Edite agents/config.py:
from inspect_payload_live import DebugMarioAgent
SuperMarioAgent = DebugMarioAgent

# Rode
uv run python run.py --local --games super_mario

# Veja os payloads em tempo real no terminal
```

### **2. Analisar estratégia do agente**

```bash
# Rode o jogo normalmente
uv run python run.py --local --games super_mario

# Analise depois
python analyze_game_data.py super_mario

# Veja o relatório
type analysis\super_mario\report.txt
```

### **3. Comparar diferentes agentes**

```bash
# Rode com agente 1
uv run python run.py --local --games super_mario
python analyze_game_data.py super_mario
move analysis\super_mario analysis\super_mario_agent1

# Rode com agente 2
# (mude o agente em agents/config.py)
uv run python run.py --local --games super_mario
python analyze_game_data.py super_mario
move analysis\super_mario analysis\super_mario_agent2

# Compare os relatórios
type analysis\super_mario_agent1\report.txt
type analysis\super_mario_agent2\report.txt
```

### **4. Criar dataset de treinamento**

```bash
# Rode o jogo
uv run python run.py --local --games super_mario

# Extraia screenshots + ações
python analyze_game_data.py super_mario

# Agora você tem:
# - analysis/super_mario/screenshots/*.png (imagens)
# - analysis/super_mario/payloads/*.json (ações + estados)
# 
# Use para treinar um modelo!
```

---

## 📁 Estrutura de Arquivos

```
ORAK_GAME/
├── game_logs/                          # Dados brutos (gerados automaticamente)
│   └── super_mario/
│       ├── game_states.jsonl           # ← HISTÓRICO COMPLETO (JSONL)
│       ├── game_server.log             # Log do server
│       └── game_results.json           # Resultado final
│
├── analysis/                           # Dados processados (após analyze_game_data.py)
│   └── super_mario/
│       ├── screenshots/                # ← SCREENSHOTS EXTRAÍDOS
│       │   ├── step_0001.png
│       │   └── ...
│       ├── payloads/                   # ← PAYLOADS EXTRAÍDOS
│       │   ├── step_0010.json
│       │   └── ...
│       ├── statistics.json             # ← ESTATÍSTICAS
│       └── report.txt                  # ← RELATÓRIO LEGÍVEL
│
└── debug_payloads/                     # Debug em tempo real (Debug Agent)
    ├── step_0001.png                   # Screenshots
    ├── step_0001_payload.json          # Payloads
    └── ...
```

---

## 🔧 Comandos Úteis

```bash
# Rodar jogo e ver dados em tempo real
uv run python run.py --local --games super_mario

# Analisar dados após execução
python analyze_game_data.py super_mario

# Ver relatório
type analysis\super_mario\report.txt

# Ver estatísticas
type analysis\super_mario\statistics.json

# Abrir pasta de screenshots
explorer analysis\super_mario\screenshots

# Ver payload específico
type analysis\super_mario\payloads\step_0010.json

# Ver histórico completo (JSONL)
type game_logs\super_mario\game_states.jsonl
```

---

## 💡 Dicas

1. **Use Debug Agent** para entender o formato dos dados
2. **Use analyze_game_data.py** para análise pós-execução
3. **Salve screenshots no agente** se precisar processar durante decisão
4. **Compare relatórios** para avaliar diferentes estratégias
5. **Use game_states.jsonl** para análises customizadas (é um arquivo JSONL simples)

---

## ❓ FAQ

**Q: Onde estão os screenshots?**
A: Em `game_logs/{game}/game_states.jsonl` (base64). Use `analyze_game_data.py` para extrair.

**Q: Como ver os dados em tempo real?**
A: Use o Debug Agent (veja Método 1).

**Q: Como processar os dados no meu agente?**
A: Acesse `obs["obs_str"]`, `obs["obs_image"]`, `obs["game_info"]` no método `act()`.

**Q: O arquivo JSONL é muito grande, como processar?**
A: Leia linha por linha:
```python
with open("game_logs/super_mario/game_states.jsonl") as f:
    for line in f:
        state = json.loads(line)
        # processar state...
```

**Q: Posso usar os screenshots para treinar um modelo?**
A: Sim! Use `analyze_game_data.py` para extrair todos os screenshots + ações.

---

Pronto! Agora você tem acesso completo a todos os dados do jogo! 🎉
