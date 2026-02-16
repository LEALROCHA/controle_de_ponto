
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas
from calendar import monthrange
from datetime import date
from reportlab.lib import colors
import locale
import os


def gerar_folha_ponto_normal(dados, mes, ano, arquivo_pdf):
    _gerar_pdf(dados, mes, ano, arquivo_pdf, tipo="normal")


def gerar_folha_ponto_salao(dados, mes, ano, arquivo_pdf):
    _gerar_pdf(dados, mes, ano, arquivo_pdf, tipo="salao")


def _gerar_pdf(dados, mes, ano, arquivo_pdf, tipo):

    try:
        locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
    except:
        pass

    pdf = canvas.Canvas(arquivo_pdf, pagesize=A4)
    largura_pagina, altura_pagina = A4

    y = altura_pagina - 2.2 * cm
    altura_linha = 0.65 * cm

    # ===== DEFINIÇÃO DAS COLUNAS =====
    if tipo == "normal":
        colunas = [
            ("DATA", 1.8),
            ("DIA", 1.4),
            ("ENTRADA", 2.4),
            ("JUST.", 1.0),
            ("ASSINATURA", 3.8),
            ("SAÍDA", 2.4),
            ("JUST.", 1.0),
            ("ASSINATURA", 3.6),
        ]
        titulo_tipo = "FOLHA INDIVIDUAL DE PONTO"
    else:
        colunas = [
            ("DATA", 1.8),
            ("DIA", 1.4),
            ("ENTRADA", 2.2),
            ("INÍCIO INT.", 2.2),
            ("FIM INT.", 2.2),
            ("SAÍDA", 2.2),
            ("ASSINATURA", 4.8),
        ]
        titulo_tipo = "FOLHA DE PONTO - SALÃO"

    # 🔥 CALCULAR LARGURA REAL DA TABELA
    largura_total = sum(largura for _, largura in colunas) * cm

    # 🔥 CENTRALIZAÇÃO PERFEITA
    x = (largura_pagina - largura_total) / 2

    # ===== TÍTULO =====
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawCentredString(
        largura_pagina / 2,
        y,
        f"{titulo_tipo} - {date(ano, mes, 1).strftime('%B/%Y').upper()}"
    )

    y -= 1.2 * cm

    pdf.setFont("Helvetica", 10)
    pdf.drawString(x, y, f"Empresa: {dados['empresa']}")
    pdf.drawString(x + largura_total / 2, y, f"Setor: {dados['setor']}")
    y -= 0.6 * cm

    pdf.drawString(x, y, f"Funcionário: {dados['nome']}")
    pdf.drawString(x + largura_total / 2, y, f"Função: {dados['funcao']}")
    y -= 0.6 * cm

    pdf.drawString(x, y, f"Matrícula: {dados['id']}")

    y -= 1 * cm

    # ===== CABEÇALHO =====
    pdf.setFont("Helvetica-Bold", 9)

    x_col = x
    for titulo, largura in colunas:
        largura_cm = largura * cm
        pdf.rect(x_col, y, largura_cm, altura_linha)
        pdf.drawCentredString(
            x_col + largura_cm / 2,
            y + 0.2 * cm,
            titulo
        )
        x_col += largura_cm

    y -= altura_linha

    # ===== DIAS DO MÊS =====
    dias_mes = monthrange(ano, mes)[1]
    pdf.setFont("Helvetica", 9)

    dias_semana = ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"]

    for dia in range(1, dias_mes + 1):
        data_atual = date(ano, mes, dia)
        dia_semana = dias_semana[data_atual.weekday()]

        # 🔥 DESTACAR FIM DE SEMANA (AGORA CORRETO)
        if dia_semana in ["SÁB", "DOM"]:
            pdf.setFillColor(colors.whitesmoke)
            pdf.rect(x, y, largura_total, altura_linha, fill=1, stroke=0)
            pdf.setFillColor(colors.black)

        x_col = x

        if tipo == "normal":
            valores = [f"{dia:02d}/{mes:02d}", dia_semana, "", "", "", "", "", ""]
        else:
            valores = [f"{dia:02d}/{mes:02d}", dia_semana, "", "", "", "", ""]

        for (valor, (_, largura)) in zip(valores, colunas):
            largura_cm = largura * cm
            pdf.rect(x_col, y, largura_cm, altura_linha)
            pdf.drawCentredString(
                x_col + largura_cm / 2,
                y + 0.2 * cm,
                valor
            )
            x_col += largura_cm

        y -= altura_linha

        if y < 2 * cm:
            pdf.showPage()
            pdf.setFont("Helvetica", 9)
            y = altura_pagina - 2 * cm

    # ===== ASSINATURAS =====
    y -= 1.2 * cm

    pdf.line(x + 2 * cm, y, x + 8 * cm, y)
    pdf.line(x + largura_total - 8 * cm, y, x + largura_total - 2 * cm, y)

    pdf.drawCentredString(x + 5 * cm, y - 0.4 * cm, "ASSINATURA DO FUNCIONÁRIO")
    pdf.drawCentredString(x + largura_total - 5 * cm, y - 0.4 * cm, "ASSINATURA DO RESPONSÁVEL")

    pdf.save()
    os.startfile(arquivo_pdf)
