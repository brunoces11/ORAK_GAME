"""
Loop Orchestrator para o StartKit
Executa o StartKit múltiplas vezes de forma sequencial.

Uso:
    uv run python loop.py --local                           # 10 loops (padrão), todos os jogos
    uv run python loop.py --local --games twenty_fourty_eight  # 10 loops, jogo específico
    uv run python loop.py --local --5x                      # 5 loops
    uv run python loop.py --local --games super_mario --20x # 20 loops, jogo específico

Todos os argumentos (exceto --Nx) são repassados diretamente ao run.py
"""

import subprocess
import sys
import os
import re
from datetime import datetime


def get_timestamp():
    """Retorna timestamp no formato minutos_horas_dia_mes_ano"""
    return datetime.now().strftime("%M_%H_%d_%m_%Y")


def get_timestamp_readable():
    """Retorna timestamp legível para logs"""
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


def parse_loop_count(args):
    """
    Extrai o número de loops do formato --Nx dos argumentos.
    Retorna (loop_count, remaining_args)
    """
    loop_count = 10  # padrão
    remaining_args = []
    
    pattern = re.compile(r'^--(\d+)x$')
    
    for arg in args:
        match = pattern.match(arg)
        if match:
            loop_count = int(match.group(1))
        else:
            remaining_args.append(arg)
    
    return loop_count, remaining_args


def setup_log_dir():
    """Cria diretório de logs se não existir"""
    log_dir = os.path.join("game_logs", "loop")
    os.makedirs(log_dir, exist_ok=True)
    return log_dir


def create_log_file(log_dir):
    """Cria arquivo de log com timestamp"""
    timestamp = get_timestamp()
    log_filename = f"loop_{timestamp}.log"
    log_path = os.path.join(log_dir, log_filename)
    return log_path


def log_message(log_file, message, also_print=True):
    """Escreve mensagem no log e opcionalmente no console"""
    timestamp = get_timestamp_readable()
    formatted = f"[{timestamp}] {message}"
    
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(formatted + "\n")
    
    if also_print:
        print(formatted)


def run_startkit(run_args):
    """
    Executa o StartKit como processo filho e aguarda término.
    Retorna (success, return_code, duration_seconds)
    """
    cmd = [sys.executable, "run.py"] + run_args
    
    start_time = datetime.now()
    
    try:
        result = subprocess.run(
            cmd,
            cwd=os.getcwd(),
            check=False  # Não lança exceção em caso de erro
        )
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        success = result.returncode == 0
        return success, result.returncode, duration
        
    except Exception as e:
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        return False, -1, duration


def format_duration(seconds):
    """Formata duração em formato legível"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"


def main():
    # Parse argumentos
    args = sys.argv[1:]
    loop_count, run_args = parse_loop_count(args)
    
    # Validação
    if loop_count <= 0:
        print("Erro: número de loops deve ser positivo")
        sys.exit(1)
    
    # Setup logs
    log_dir = setup_log_dir()
    log_file = create_log_file(log_dir)
    
    # Determinar jogos (para log)
    games = "todos"
    if "--games" in run_args:
        try:
            idx = run_args.index("--games")
            game_list = []
            for i in range(idx + 1, len(run_args)):
                if run_args[i].startswith("--"):
                    break
                game_list.append(run_args[i])
            if game_list:
                games = ", ".join(game_list)
        except:
            pass
    
    # Log inicial - Sumário
    log_message(log_file, "=" * 60)
    log_message(log_file, "LOOP ORCHESTRATOR - INÍCIO")
    log_message(log_file, "=" * 60)
    log_message(log_file, f"Loops programados: {loop_count}")
    log_message(log_file, f"Jogos: {games}")
    log_message(log_file, f"Argumentos para run.py: {' '.join(run_args) if run_args else '(nenhum)'}")
    log_message(log_file, f"Comando: {sys.executable} run.py {' '.join(run_args)}")
    log_message(log_file, "-" * 60)
    
    # Estatísticas
    results = []
    total_start = datetime.now()
    
    # Loop principal
    for i in range(1, loop_count + 1):
        log_message(log_file, "")
        log_message(log_file, f">>> LOOP {i}/{loop_count} - INICIANDO")
        
        success, return_code, duration = run_startkit(run_args)
        
        status = "SUCESSO" if success else f"FALHA (código: {return_code})"
        duration_str = format_duration(duration)
        
        log_message(log_file, f"<<< LOOP {i}/{loop_count} - {status} - Duração: {duration_str}")
        
        results.append({
            "loop": i,
            "success": success,
            "return_code": return_code,
            "duration": duration
        })
    
    # Sumário final
    total_end = datetime.now()
    total_duration = (total_end - total_start).total_seconds()
    
    successful = sum(1 for r in results if r["success"])
    failed = len(results) - successful
    
    log_message(log_file, "")
    log_message(log_file, "=" * 60)
    log_message(log_file, "LOOP ORCHESTRATOR - SUMÁRIO FINAL")
    log_message(log_file, "=" * 60)
    log_message(log_file, f"Total de loops executados: {len(results)}")
    log_message(log_file, f"Sucessos: {successful}")
    log_message(log_file, f"Falhas: {failed}")
    log_message(log_file, f"Tempo total: {format_duration(total_duration)}")
    log_message(log_file, f"Arquivo de log: {log_file}")
    log_message(log_file, "=" * 60)
    
    # Detalhes por loop
    if failed > 0:
        log_message(log_file, "")
        log_message(log_file, "Detalhes das falhas:")
        for r in results:
            if not r["success"]:
                log_message(log_file, f"  - Loop {r['loop']}: código {r['return_code']}")
    
    log_message(log_file, "")
    log_message(log_file, "Loop orchestrator encerrado.")
    
    # Exit code baseado em falhas
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
