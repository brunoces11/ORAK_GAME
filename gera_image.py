#!/usr/bin/env python3
"""
Script para extrair imagens base64 dos arquivos game_states.jsonl
e convertê-las em arquivos JPG.
"""

import base64
import json
import os
from datetime import datetime
from pathlib import Path


# Mapeamento de jogos para diretórios
GAMES = {
    "1": {
        "name": "super_mario",
        "dir": "game_logs/super_mario",
        "display": "Super Mario"
    },
    "2": {
        "name": "pokemon_red",
        "dir": "game_logs/pokemon_red",
        "display": "Pokemon Red"
    },
    "3": {
        "name": "star_craft",
        "dir": "game_logs/star_craft",
        "display": "StarCraft"
    }
}


def get_base64_from_obs(obs: dict) -> str | None:
    """Tenta extrair base64 de obs_image ou obs_image_str."""
    # Tenta obs_image primeiro (usado pelo Super Mario)
    base64_str = obs.get("obs_image", "")
    if base64_str:
        return base64_str
    
    # Tenta obs_image_str como fallback
    base64_str = obs.get("obs_image_str", "")
    if base64_str:
        return base64_str
    
    return None


def decode_and_save_image(base64_str: str, output_path: Path) -> bool:
    """Decodifica base64 e salva como JPG."""
    try:
        image_data = base64.b64decode(base64_str)
        with open(output_path, "wb") as f:
            f.write(image_data)
        return True
    except Exception as e:
        print(f"  [ERRO] Falha ao decodificar/salvar imagem: {e}")
        return False


def process_game(game_name: str, game_dir: str, display_name: str) -> None:
    """Processa um jogo específico."""
    print(f"\n{'='*50}")
    print(f"Processando: {display_name}")
    print(f"{'='*50}")
    
    jsonl_path = Path(game_dir) / "game_states.jsonl"
    images_dir = Path(game_dir) / "images"
    
    # Verifica se o arquivo JSONL existe
    if not jsonl_path.exists():
        print(f"  [ERRO] Arquivo não encontrado: {jsonl_path}")
        return
    
    # Cria diretório de imagens se não existir
    images_dir.mkdir(parents=True, exist_ok=True)
    
    # Timestamp para nomes únicos (formato: minuto.hora.dia.mes.ano)
    timestamp = datetime.now().strftime("%M.%H.%d.%m.%Y")
    
    # Contadores
    total_lines = 0
    images_saved = 0
    images_skipped = 0
    errors = 0
    
    # Processa linha por linha (streaming)
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, start=1):
            total_lines += 1
            
            try:
                data = json.loads(line.strip())
            except json.JSONDecodeError as e:
                print(f"  [ERRO] Linha {line_num}: JSON inválido - {e}")
                errors += 1
                continue
            
            # Extrai iteration para o nome do arquivo
            iteration = data.get("iteration", line_num)
            
            # Tenta extrair base64 do obs
            obs = data.get("obs", {})
            base64_str = get_base64_from_obs(obs)
            
            if not base64_str:
                print(f"  [AVISO] Linha {line_num} (iteration {iteration}): Sem imagem base64")
                images_skipped += 1
                continue
            
            # Nome do arquivo: nome_game_timestamp_0001.jpg
            filename = f"{game_name}_{timestamp}_{iteration:04d}.jpg"
            output_path = images_dir / filename
            
            # Salva a imagem
            if decode_and_save_image(base64_str, output_path):
                images_saved += 1
            else:
                errors += 1
    
    # Resumo
    print(f"\n  Resumo para {display_name}:")
    print(f"    - Total de linhas processadas: {total_lines}")
    print(f"    - Imagens salvas: {images_saved}")
    print(f"    - Linhas sem imagem: {images_skipped}")
    print(f"    - Erros: {errors}")
    print(f"    - Diretório de saída: {images_dir}")


def main():
    print("\n" + "="*50)
    print("  GERADOR DE IMAGENS - game_states.jsonl")
    print("="*50)
    print("\nEscolha qual jogo processar:\n")
    print("  1 - Super Mario")
    print("  2 - Pokemon Red")
    print("  3 - StarCraft")
    print("  4 - Todos os jogos")
    print("  0 - Sair")
    
    choice = input("\nDigite sua escolha (0-4): ").strip()
    
    if choice == "0":
        print("\nOperação cancelada.")
        return
    
    if choice == "4":
        # Processa todos os jogos
        for game_key, game_info in GAMES.items():
            process_game(
                game_info["name"],
                game_info["dir"],
                game_info["display"]
            )
    elif choice in GAMES:
        # Processa jogo específico
        game_info = GAMES[choice]
        process_game(
            game_info["name"],
            game_info["dir"],
            game_info["display"]
        )
    else:
        print(f"\n[ERRO] Opção inválida: {choice}")
        return
    
    print("\n" + "="*50)
    print("  Processamento concluído!")
    print("="*50 + "\n")


if __name__ == "__main__":
    main()
