#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
========================================================================================
SISTEMA DE GESTÃO DE AGENDA POLÍTICA & FLUXO AUDIOVISUAL
----------------------------------------------------------------------------------------
Candidato: Igor Soares
Assessor de Campo / Videomaker / Redes Sociais: Felipe de Paula
Território: Estado de São Paulo (SP)
========================================================================================
"""

import sqlite3
import datetime
import sys

DB_NAME = "agenda_igor_soares.db"


def get_connection():
    """Retorna uma conexão ativa com o banco SQLite."""
    return sqlite3.connect(DB_NAME)


def init_db():
    """Inicializa as tabelas do sistema e checklist de equipamentos."""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        # Tabela Principal de Compromissos, Viagens e Mídias
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS compromissos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT NOT NULL,
                hora TEXT NOT NULL,
                municipio TEXT NOT NULL,
                regiao TEXT NOT NULL,
                local_evento TEXT NOT NULL,
                lideranca_contato TEXT,
                pauta_descricao TEXT NOT NULL,
                tipo_peca TEXT NOT NULL,
                equipamento TEXT,
                status_captura TEXT DEFAULT 'Pendente',
                status_edicao TEXT DEFAULT 'Pendente',
                status_publicacao TEXT DEFAULT 'Não Publicado',
                redes_alvo TEXT,
                link_drive TEXT,
                observacoes_gerais TEXT
            )
        """)

        # Tabela de Checklist de Equipamento de Campo
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS checklist_equipamento (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item TEXT NOT NULL,
                status TEXT DEFAULT 'Pendente'
            )
        """)

        # Insere itens padrão caso o checklist esteja vazio
        cursor.execute("SELECT COUNT(*) FROM checklist_equipamento")
        if cursor.fetchone()[0] == 0:
            itens_padrao = [
                ("3x Baterias da Câmera Carregadas", "Pendente"),
                ("Baterias e Hélices Extras do Drone", "Pendente"),
                ("Kit Lapela Sem Fio + Pilhas Novas", "Pendente"),
                ("Cartões SD Formatados e Vazios (128GB+)", "Pendente"),
                ("Gimbal / Estabilizador Calibrado", "Pendente"),
                ("SSD Portátil / Notebook para Backup", "Pendente"),
                ("Powerbank e Cabos para Celular (Stories)", "Pendente")
            ]
            cursor.executemany("INSERT INTO checklist_equipamento (item, status) VALUES (?, ?)", itens_padrao)

        conn.commit()


def exibir_cabecalho():
    print("\n" + "=" * 90)
    print(" 🏛️  PAINEL ESTRATÉGICO DE CAMPANHA - IGOR SOARES")
    print(" 🎥  Coordenação Audiovisual & Assessor de Campo: Felipe de Paula | São Paulo (SP)")
    print("=" * 90)


def dashboard_geral():
    """Métricas em tempo real sobre viagens, captação e postagens."""
    with get_connection() as conn:
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(DISTINCT municipio) FROM compromissos")
        total_municipios = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM compromissos")
        total_eventos = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM compromissos WHERE status_captura = 'Captado'")
        captados = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM compromissos WHERE status_edicao = 'Pronto'")
        editados = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM compromissos WHERE status_publicacao = 'Publicado'")
        publicados = cursor.fetchone()[0]

    exibir_cabecalho()
    print(" 📊 RESUMO DE INDICADORES (KPIs DE CAMPO):")
    print(f" • Municípios Percorridos/Agendados: {total_municipios} cidades")
    print(f" • Total de Atos Políticos:          {total_eventos} eventos")
    print(f" • Materiais Brutos Gravados:        {captados} coberturas")
    print(f" • Vídeos/Fotos Editados (Prontos):  {editados} peças")
    print(f" • Publicações no Ar (Redes):        {publicados} posts")
    print("=" * 90)


def adicionar_compromisso():
    print("\n" + "-" * 55)
    print(" ➕ CADASTRAR NOVO COMPROMISSO / VIAGEM")
    print("-" * 55)
    
    data = input("Data (AAAA-MM-DD) [Ex: 2026-09-10]: ").strip()
    hora = input("Horário (HH:MM) [Ex: 14:30]: ").strip()
    municipio = input("Município de SP [Ex: Barueri, Osasco, Santos]: ").strip()
    regiao = input("Região [Ex: RMSP, Sorocaba, Vale, Baixada]: ").strip()
    local_evento = input("Local / Ponto de Encontro: ").strip()
    lideranca = input("Liderança Local / Contato de Apoio: ").strip()
    pauta = input("Pauta do Evento / Proposta em Destaque: ").strip()
    tipo_peca = input("Mídia Prevista [Ex: Reels + Álbum Fotos + Drone]: ").strip()
    equipamento = input("Equipamento [Ex: Câmera + Lapela + Gimbal]: ").strip()
    redes = input("Redes de Destino [Ex: Instagram, TikTok, WhatsApp]: ").strip()
    drive = input("Pasta de Destino no Drive / Nuvem: ").strip()
    obs = input("Observações / Gancho de Abertura (Hook): ").strip()

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO compromissos 
            (data, hora, municipio, regiao, local_evento, lideranca_contato, pauta_descricao,
             tipo_peca, equipamento, redes_alvo, link_drive, observacoes_gerais)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (data, hora, municipio, regiao, local_evento, lideranca, pauta,
              tipo_peca, equipamento, redes, drive, obs))
        conn.commit()

    print(f"\n✅ Compromisso em {municipio} cadastrado com sucesso para Igor Soares!")


def listar_agenda(filtro_municipio=None):
    with get_connection() as conn:
        cursor = conn.cursor()
        if filtro_municipio:
            cursor.execute("""
                SELECT id, data, hora, municipio, regiao, local_evento, lideranca_contato, 
                       pauta_descricao, tipo_peca, status_captura, status_edicao, 
                       status_publicacao, redes_alvo, link_drive, observacoes_gerais
                FROM compromissos 
                WHERE municipio LIKE ?
                ORDER BY data ASC, hora ASC
            """, (f"%{filtro_municipio}%",))
        else:
            cursor.execute("""
                SELECT id, data, hora, municipio, regiao, local_evento, lideranca_contato, 
                       pauta_descricao, tipo_peca, status_captura, status_edicao, 
                       status_publicacao, redes_alvo, link_drive, observacoes_gerais
                FROM compromissos 
                ORDER BY data ASC, hora ASC
            """)
        registros = cursor.fetchall()

    if not registros:
        print("\n⚠️ Nenhum evento encontrado.")
        return

    print("\n" + "=" * 105)
    print(f"{'ROTEIRO DE VIAGENS & STATUS DE MÍDIA - CANDIDATO IGOR SOARES':^105}")
    print(f"{'Assessor Responsável: Felipe de Paula':^105}")
    print("=" * 105)

    for r in registros:
        print(f"\n📍 [ID #{r[0]}] 📅 {r[1]} às {r[2]} | {r[3]} ({r[4]})")
        print(f"   Local:       {r[5]}")
        print(f"   Liderança:   {r[6]}")
        print(f"   Pauta:       {r[7]}")
        print(f"   Mídia:       {r[8]}")
        print(f"   Status:      📸 Captação: [{r[9]}]  |  🎬 Edição: [{r[10]}]  |  🚀 Postagem: [{r[11]}]")
        print(f"   Canais:      {r[12]}")
        if r[13]:
            print(f"   Drive:       {r[13]}")
        if r[14]:
            print(f"   Obs/Gancho:  {r[14]}")
        print("-" * 105)


def atualizar_fluxo_trabalho():
    listar_agenda()
    try:
        evento_id = int(input("\nDigite o ID do evento que deseja atualizar: "))
    except ValueError:
        print("❌ ID inválido.")
        return

    print("\n1. Status de Captação:")
    print("   [1] Pendente  |  [2] Captado (Brutos Salvos)")
    cap = input("   Escolha (ENTER para manter): ").strip()

    print("\n2. Status de Edição:")
    print("   [1] Pendente  |  [2] Em Edição  |  [3] Pronto")
    edi = input("   Escolha (ENTER para manter): ").strip()

    print("\n3. Status de Publicação:")
    print("   [1] Não Publicado  |  [2] Agendado  |  [3] Publicado")
    pub = input("   Escolha (ENTER para manter): ").strip()

    mapa_cap = {"1": "Pendente", "2": "Captado"}
    mapa_edi = {"1": "Pendente", "2": "Em Edição", "3": "Pronto"}
    mapa_pub = {"1": "Não Publicado", "2": "Agendado", "3": "Publicado"}

    with get_connection() as conn:
        cursor = conn.cursor()
        if cap in mapa_cap:
            cursor.execute("UPDATE compromissos SET status_captura = ? WHERE id = ?", (mapa_cap[cap], evento_id))
        if edi in mapa_edi:
            cursor.execute("UPDATE compromissos SET status_edicao = ? WHERE id = ?", (mapa_edi[edi], evento_id))
        if pub in mapa_pub:
            cursor.execute("UPDATE compromissos SET status_publicacao = ? WHERE id = ?", (mapa_pub[pub], evento_id))
        conn.commit()

    print("\n✅ Fluxo audiovisual atualizado com sucesso!")


def gerenciar_checklist_equipamento():
    """Controle de baterias, cartões, lapelas e drone."""
    while True:
        print("\n" + "=" * 65)
        print(" 🎒 CHECKLIST TÉCNICO DE EQUIPAMENTOS - FELIPE DE PAULA")
        print("=" * 65)
        
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, item, status FROM checklist_equipamento")
            itens = cursor.fetchall()

        for it in itens:
            icone = "✅" if it[2] == "OK" else "⚠️"
            print(f" [{it[0]}] {icone} {it[1]} -> [{it[2]}]")

        print("\nOpções:")
        print("1. Alternar Status do Item (OK / Pendente)")
        print("2. Adicionar Novo Equipamento ao Checklist")
        print("3. Resetar Todos para 'Pendente' (Para Nova Viagem)")
        print("4. Voltar ao Menu Principal")

        sub = input("\nEscolha: ").strip()
        if sub == "1":
            try:
                item_id = int(input("Informe o ID do item: "))
                with get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT status FROM checklist_equipamento WHERE id = ?", (item_id,))
                    st = cursor.fetchone()
                    if st:
                        novo_st = "OK" if st[0] == "Pendente" else "Pendente"
                        cursor.execute("UPDATE checklist_equipamento SET status = ? WHERE id = ?", (novo_st, item_id))
                        conn.commit()
            except ValueError:
                print("❌ ID inválido.")
        elif sub == "2":
            novo_item = input("Nome do equipamento: ").strip()
            if novo_item:
                with get_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO checklist_equipamento (item, status) VALUES (?, 'Pendente')", (novo_item,))
                    conn.commit()
        elif sub == "3":
            with get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE checklist_equipamento SET status = 'Pendente'")
                conn.commit()
            print("🔄 Todos os itens foram marcados como 'Pendente'.")
        elif sub == "4":
            break


def menu_principal():
    init_db()
    while True:
        dashboard_geral()
        print(" [1] Visualizar Agenda Completa e Status de Postagens")
        print(" [2] Adicionar Novo Compromisso / Município de SP")
        print(" [3] Atualizar Status (Captação / Edição / Publicação)")
        print(" [4] Filtrar Roteiro por Município")
        print(" [5] Checklist de Equipamento Audiovisual (Baterias/Cartões)")
        print(" [6] Sair")
        
        opcao = input("\nSelecione uma opção [1-6]: ").strip()

        if opcao == "1":
            listar_agenda()
            input("\nPressione ENTER para voltar ao menu...")
        elif opcao == "2":
            adicionar_compromisso()
            input("\nPressione ENTER para continuar...")
        elif opcao == "3":
            atualizar_fluxo_trabalho()
            input("\nPressione ENTER para continuar...")
        elif opcao == "4":
            cidade = input("\nDigite o nome do município: ").strip()
            listar_agenda(filtro_municipio=cidade)
            input("\nPressione ENTER para voltar ao menu...")
        elif opcao == "5":
            gerenciar_checklist_equipamento()
        elif opcao == "6":
            print(f"\nEncerrando sistema. Bom trabalho nas viagens com Igor Soares, Felipe!\n")
            sys.exit(0)
        else:
            print("❌ Opção inválida. Tente novamente.")


if __name__ == "__main__":
    menu_principal()