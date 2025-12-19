#!/usr/bin/env python3
"""
Agente de DEBUG que imprime o payload completo durante a execução.
Use este agente para ver exatamente o que o jogo está enviando.
"""

import json
import os
from datetime import datetime

class DebugAgent:
    """
    Agente que apenas imprime o payload e retorna ação padrão.
    Use para inspecionar dados durante execução.
    """
    
    TRACK = "TRACK2"  # ou "TRACK1"
    
    def __init__(self):
        self.step_count = 0
        
        # Criar diretório para logs
        self.debug_dir = "debug_payloads"
        os.makedirs(self.debug_dir, exist_ok=True)
        
        print("\n" + "="*80)
        print("🔍 DEBUG AGENT INICIADO")
        print("="*80)
        print(f"📁 Logs serão salvos em: {self.debug_dir}/")
        print("="*80 + "\n")
    
    def act(self, obs):
        self.step_count += 1
        
        print("\n" + "="*80)
        print(f"📦 PAYLOAD RECEBIDO - STEP {self.step_count}")
        print("="*80)
        
        # 1. Imprimir estrutura
        print("\n📋 ESTRUTURA DO PAYLOAD:")
        print(f"  Keys: {list(obs.keys())}")
        
        # 2. Estado textual
        print("\n📝 ESTADO TEXTUAL (obs_str):")
        print("-" * 80)
        print(obs.get("obs_str", "N/A"))
        print("-" * 80)
        
        # 3. Screenshot info
        print("\n🖼️  SCREENSHOT (obs_image):")
        if obs.get("obs_image"):
            img = obs["obs_image"]
            print(f"  ✅ Screenshot disponível")
            print(f"     - Tipo: {type(img)}")
            print(f"     - Tamanho: {img.size if hasattr(img, 'size') else 'N/A'}")
            print(f"     - Modo: {img.mode if hasattr(img, 'mode') else 'N/A'}")
            
            # Salvar screenshot
            screenshot_path = os.path.join(self.debug_dir, f"step_{self.step_count:04d}.png")
            try:
                img.save(screenshot_path)
                print(f"     - Salvo em: {screenshot_path}")
            except Exception as e:
                print(f"     - ❌ Erro ao salvar: {e}")
        else:
            print("  ❌ Nenhum screenshot disponível")
        
        # 4. Game info
        print("\n📊 GAME INFO:")
        game_info = obs.get("game_info", {})
        if game_info:
            for key, value in game_info.items():
                # Truncar valores muito longos
                value_str = str(value)
                if len(value_str) > 200:
                    value_str = value_str[:200] + "..."
                print(f"  - {key}: {value_str}")
        else:
            print("  (vazio)")
        
        # 5. Salvar payload completo em JSON
        payload_path = os.path.join(self.debug_dir, f"step_{self.step_count:04d}_payload.json")
        try:
            # Preparar payload para JSON (remover objetos não serializáveis)
            json_payload = {
                "step": self.step_count,
                "timestamp": datetime.now().isoformat(),
                "obs_str": obs.get("obs_str"),
                "obs_image_str": obs.get("obs_image_str"),
                "game_info": obs.get("game_info"),
                "has_screenshot": obs.get("obs_image") is not None
            }
            
            with open(payload_path, "w", encoding="utf-8") as f:
                json.dump(json_payload, f, indent=2, ensure_ascii=False)
            
            print(f"\n💾 Payload salvo em: {payload_path}")
        except Exception as e:
            print(f"\n❌ Erro ao salvar payload: {e}")
        
        print("\n" + "="*80)
        print(f"⏸️  Aguardando próximo step...")
        print("="*80 + "\n")
        
        # Retornar ação padrão (depende do jogo)
        # Para Super Mario: "Jump Level: 0"
        # Para 2048: "right"
        # Para Pokémon: "press_button(A)"
        # Para StarCraft: "1: TRAIN PROBE"
        
        return "Jump Level: 0"  # Ajuste conforme o jogo


# Versões específicas por jogo
class DebugMarioAgent(DebugAgent):
    def act(self, obs):
        super().act(obs)
        return "Jump Level: 0"


class Debug2048Agent(DebugAgent):
    def act(self, obs):
        super().act(obs)
        return "right"


class DebugPokemonAgent(DebugAgent):
    def act(self, obs):
        super().act(obs)
        return "press_button(A)"


class DebugStarCraftAgent(DebugAgent):
    def act(self, obs):
        super().act(obs)
        return "1: TRAIN PROBE"


if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════════╗
║                    DEBUG AGENT - INSPECTOR                     ║
╚════════════════════════════════════════════════════════════════╝

Este agente imprime o payload completo durante a execução do jogo.

📝 COMO USAR:

1. Edite agents/config.py e substitua o agente:
   
   # Para Super Mario:
   from inspect_payload_live import DebugMarioAgent
   SuperMarioAgent = DebugMarioAgent
   
   # Para 2048:
   from inspect_payload_live import Debug2048Agent
   TwentyFourtyEightAgent = Debug2048Agent
   
   # Para Pokémon:
   from inspect_payload_live import DebugPokemonAgent
   PokemonAgent = DebugPokemonAgent
   
   # Para StarCraft:
   from inspect_payload_live import DebugStarCraftAgent
   StarCraftAgent = DebugStarCraftAgent

2. Rode o jogo:
   uv run python run.py --local --games super_mario

3. Veja os payloads sendo impressos no terminal!

4. Payloads e screenshots salvos em: debug_payloads/

═══════════════════════════════════════════════════════════════════
""")
