import csv
import io
from io import BytesIO
from datetime import datetime
from typing import List, Dict, Any

# Importações para PDF
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# Importações para DOCX
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

class ReportExporter:
    """Utility class for exporting reports in different formats"""
    
    @staticmethod
    def export_turmas_csv(dados: List[Dict[str, Any]]) -> str:
        """Export turmas report to CSV format"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow(['Turma', 'Turno', 'Aulas por Semana', 'Disciplina', 'Professor', 'Quantidade de Aulas'])
        
        # Data rows
        for turma_data in dados:
            turma_nome = turma_data['turma_nome']
            turma_turno = turma_data.get('turma_turno', 'Não informado')
            aulas_semana = turma_data['aulas_por_semana']
            
            if turma_data['disciplinas']:
                for disciplina in turma_data['disciplinas']:
                    writer.writerow([
                        turma_nome,
                        turma_turno,
                        aulas_semana,
                        disciplina['disciplina_nome'],
                        disciplina['professor_nome'],
                        disciplina.get('quantidade_aulas', 1)
                    ])
            else:
                writer.writerow([turma_nome, turma_turno, aulas_semana, 'Sem alocações', '', ''])
        
        content = output.getvalue()
        output.close()
        return content
        
    @staticmethod
    def export_professores_report(dados: List[Dict[str, Any]], escola_nome: str = '') -> bytes:
        """Export all professors report as PDF (Ata por Professor)"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Importar a imagem da logo
        from reportlab.platypus import Image
        import os
        # Tentar primeiro com PNG, depois com JPG, e por último SVG
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'logo_sc.png')
        if not os.path.exists(logo_path):
            logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'logo_sc.jpg')
            if not os.path.exists(logo_path):
                logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'logo_sc.svg')
        
        # Verificar se o arquivo existe
        if os.path.exists(logo_path):
            # Criar tabela para alinhar logo e cabeçalho
            header_style = ParagraphStyle(
                'Header',
                parent=styles['Normal'],
                fontSize=12,
                alignment=TA_LEFT,
                spaceAfter=6
            )
            
            # Criar os parágrafos do cabeçalho
            header_text = [
                Paragraph("ESTADO DE SANTA CATARINA", header_style),
                Paragraph("SECRETARIA DE ESTADO DA EDUCAÇÃO", header_style),
                Paragraph("COORDENADORIA REGIONAL DE CONCÓRDIA", header_style)
            ]
            
            if escola_nome:
                header_text.append(Paragraph(f"{escola_nome}", header_style))
            
            # Adicionar logo e cabeçalho em uma tabela lado a lado
            logo_img = Image(logo_path, width=1*inch, height=1*inch)
            header_data = [[logo_img, header_text]]
            header_table = Table(header_data, colWidths=[1.2*inch, 5*inch])
            header_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (0, 0), 'TOP'),
                ('ALIGN', (0, 0), (0, 0), 'CENTER'),
                ('VALIGN', (1, 0), (1, 0), 'MIDDLE'),
                ('ALIGN', (1, 0), (1, 0), 'LEFT'),
                ('LEFTPADDING', (1, 0), (1, 0), 10),
            ]))
            
            story.append(header_table)
        else:
            # Fallback para o cabeçalho original se a logo não for encontrada
            header_style = ParagraphStyle(
                'Header',
                parent=styles['Normal'],
                fontSize=12,
                alignment=TA_CENTER,
                spaceAfter=6
            )
            story.append(Paragraph("ESTADO DE SANTA CATARINA", header_style))
            story.append(Paragraph("SECRETARIA DE ESTADO DA EDUCAÇÃO", header_style))
            story.append(Paragraph("COORDENADORIA REGIONAL DE CONCÓRDIA", header_style))
            if escola_nome:
                story.append(Paragraph(f"{escola_nome}", header_style))
        
        story.append(Spacer(1, 20))
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER
        )
        story.append(Paragraph("Ata por Professor", title_style))
        story.append(Spacer(1, 20))
        
        # Summary
        total_professores = len(dados)
        professores_com_alocacao = len([p for p in dados if p['alocacoes']])
        
        summary_style = ParagraphStyle(
            'SummaryStyle',
            parent=styles['Normal'],
            fontSize=12,
            spaceAfter=12
        )
        
        story.append(Paragraph("<b>Resumo Geral</b>", styles['Heading2']))
        story.append(Paragraph(f"<b>Total de Professores:</b> {total_professores}", summary_style))
        story.append(Paragraph(f"<b>Professores com Alocação:</b> {professores_com_alocacao}", summary_style))
        story.append(Spacer(1, 20))
        
        # Individual professor reports
        for professor_data in dados:
            story.append(Paragraph(f"<b>{professor_data['professor_nome']}</b>", styles['Heading3']))
            
            info_style = ParagraphStyle(
                'InfoStyle',
                parent=styles['Normal'],
                fontSize=10,
                spaceAfter=8
            )
            
            if professor_data['disciplinas_habilitadas']:
                disciplinas_text = ", ".join(professor_data['disciplinas_habilitadas'])
                story.append(Paragraph(f"<b>Disciplinas:</b> {disciplinas_text}", info_style))
            
            if professor_data['alocacoes']:
                story.append(Paragraph("<b>Alocações:</b>", info_style))
                for alocacao in professor_data['alocacoes']:
                    turno_display = {'manha': 'Manhã', 'tarde': 'Tarde', 'noite': 'Noite', 'integral': 'Integral'}
                    turno = turno_display.get(alocacao.get('turma_turno', 'manha'), 'Manhã')
                    aulas = alocacao.get('quantidade_aulas', 1)
                    story.append(Paragraph(f"• {alocacao['turma_nome']} ({turno}) - {alocacao['disciplina_nome']} - {aulas} aulas", info_style))
            else:
                story.append(Paragraph("Nenhuma alocação", info_style))
            
            story.append(Spacer(1, 15))
        
        # Footer
        footer_style = ParagraphStyle(
            'FooterStyle',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER
        )
        story.append(Spacer(1, 30))
        story.append(Paragraph(f"Relatório gerado em {datetime.now().strftime('%d/%m/%Y às %H:%M')}", footer_style))
        
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    
    @staticmethod
    def export_professores_csv(dados: List[Dict[str, Any]]) -> str:
        """Export professores report to CSV format"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow(['Professor', 'Disciplinas Habilitadas', 'Turma', 'Disciplina Lecionada', 'Turno', 'Quantidade de Aulas'])
        
        # Data rows
        for professor_data in dados:
            professor_nome = professor_data['professor_nome']
            disciplinas_hab = ', '.join(professor_data['disciplinas_habilitadas'])
            
            if professor_data['alocacoes']:
                for alocacao in professor_data['alocacoes']:
                    writer.writerow([
                        professor_nome,
                        disciplinas_hab,
                        alocacao['turma_nome'],
                        alocacao['disciplina_nome'],
                        alocacao.get('turma_turno', 'Não informado'),
                        alocacao.get('quantidade_aulas', 1)
                    ])
            else:
                writer.writerow([professor_nome, disciplinas_hab, 'Sem alocações', '', '', ''])
        
        content = output.getvalue()
        output.close()
        return content
    
    @staticmethod
    def export_professor_individual_csv(professor_data: Dict[str, Any]) -> str:
        """Export individual professor report to CSV format"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header with professor info
        writer.writerow(['Relatório Individual de Professor'])
        writer.writerow(['Professor:', professor_data['professor_nome']])
        writer.writerow(['Data:', datetime.now().strftime('%d/%m/%Y %H:%M')])
        writer.writerow([])  # Empty row
        
        writer.writerow(['Disciplinas Habilitadas:'])
        for disciplina in professor_data['disciplinas_habilitadas']:
            writer.writerow(['', disciplina])
        writer.writerow([])  # Empty row
        
        # Allocations table
        writer.writerow(['Turma', 'Disciplina', 'Turno', 'Quantidade de Aulas'])
        
        total_aulas = 0
        for alocacao in professor_data['alocacoes']:
            quantidade = alocacao.get('quantidade_aulas', 1)
            total_aulas += quantidade
            writer.writerow([
                alocacao['turma_nome'],
                alocacao['disciplina_nome'],
                alocacao.get('turma_turno', 'Não informado'),
                quantidade
            ])
        
        writer.writerow([])  # Empty row
        writer.writerow(['Total de Aulas:', total_aulas])
        writer.writerow(['Total de Turmas:', len(professor_data['alocacoes'])])
        
        content = output.getvalue()
        output.close()
        return content
    
    @staticmethod
    def export_professor_individual_report(professor_data: Dict[str, Any], escola_nome: str = '') -> bytes:
        """Export individual professor report as PDF"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Importar a imagem da logo
        from reportlab.platypus import Image
        import os
        # Tentar primeiro com PNG, depois com JPG, e por último SVG
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'logo_sc.png')
        if not os.path.exists(logo_path):
            logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'logo_sc.jpg')
            if not os.path.exists(logo_path):
                logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'logo_sc.svg')
        
        # Verificar se o arquivo existe
        if os.path.exists(logo_path):
            # Criar tabela para alinhar logo e cabeçalho
            header_style = ParagraphStyle(
                'Header',
                parent=styles['Normal'],
                fontSize=12,
                alignment=TA_LEFT,
                spaceAfter=6
            )
            
            # Criar os parágrafos do cabeçalho
            header_text = [
                Paragraph("ESTADO DE SANTA CATARINA", header_style),
                Paragraph("SECRETARIA DE ESTADO DA EDUCAÇÃO", header_style),
                Paragraph("COORDENADORIA REGIONAL DE CONCÓRDIA", header_style)
            ]
            
            if escola_nome:
                header_text.append(Paragraph(f"{escola_nome}", header_style))
            
            # Adicionar logo e cabeçalho em uma tabela lado a lado
            logo_img = Image(logo_path, width=1*inch, height=1*inch)
            header_data = [[logo_img, header_text]]
            header_table = Table(header_data, colWidths=[1.2*inch, 5*inch])
            header_table.setStyle(TableStyle([
                ('VALIGN', (0, 0), (0, 0), 'TOP'),
                ('ALIGN', (0, 0), (0, 0), 'CENTER'),
                ('VALIGN', (1, 0), (1, 0), 'MIDDLE'),
                ('ALIGN', (1, 0), (1, 0), 'LEFT'),
                ('LEFTPADDING', (1, 0), (1, 0), 10),
            ]))
            
            story.append(header_table)
        else:
            # Fallback para o cabeçalho original se a logo não for encontrada
            header_style = ParagraphStyle(
                'Header',
                parent=styles['Normal'],
                fontSize=12,
                alignment=TA_CENTER,
                spaceAfter=6
            )
            story.append(Paragraph("ESTADO DE SANTA CATARINA", header_style))
            story.append(Paragraph("SECRETARIA DE ESTADO DA EDUCAÇÃO", header_style))
            story.append(Paragraph("COORDENADORIA REGIONAL DE CONCÓRDIA", header_style))
            if escola_nome:
                story.append(Paragraph(f"{escola_nome}", header_style))
        
        story.append(Spacer(1, 20))
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER
        )
        story.append(Paragraph(f"ATA por Professor: {professor_data['professor_nome']}", title_style))
        story.append(Spacer(1, 20))
        
        # Professor Info
        info_style = ParagraphStyle(
            'InfoStyle',
            parent=styles['Normal'],
            fontSize=12,
            spaceAfter=12
        )
        
        story.append(Paragraph("<b>Informações do Professor</b>", styles['Heading2']))
        story.append(Paragraph(f"<b>Nome:</b> {professor_data['professor_nome']}", info_style))
        story.append(Paragraph(f"<b>Total de Aulas:</b> {professor_data.get('total_aulas', 0)} aulas por semana", info_style))
        story.append(Paragraph(f"<b>Total de Turmas:</b> {professor_data.get('total_turmas', 0)} turmas", info_style))
        story.append(Spacer(1, 20))
        
        # Disciplinas Habilitadas
        story.append(Paragraph("<b>Disciplinas Habilitadas</b>", styles['Heading2']))
        if professor_data['disciplinas_habilitadas']:
            for disciplina in professor_data['disciplinas_habilitadas']:
                story.append(Paragraph(f"• {disciplina}", info_style))
        else:
            story.append(Paragraph("Nenhuma disciplina habilitada", info_style))
        story.append(Spacer(1, 20))
        
        # Alocações
        story.append(Paragraph("<b>Alocações Atuais</b>", styles['Heading2']))
        if professor_data['alocacoes']:
            # Create table data
            table_data = [
                ['Turma', 'Disciplina', 'Turno', 'Quantidade de Aulas']
            ]
            
            for alocacao in professor_data['alocacoes']:
                table_data.append([
                    alocacao['turma_nome'],
                    alocacao['disciplina_nome'],
                    alocacao.get('turma_turno', 'Não informado'),
                    str(alocacao.get('quantidade_aulas', 1))
                ])
            
            # Create table
            table = Table(table_data, colWidths=[2*inch, 2*inch, 1.5*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            story.append(table)
        else:
            story.append(Paragraph("Nenhuma alocação registrada", info_style))
        
        # Adicionar espaço para assinaturas
        story.append(Spacer(1, 60))
        
        # Criar tabela para assinaturas
        signature_style = ParagraphStyle(
            'SignatureStyle',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER
        )
        
        # Linha para assinatura
        line_style = ParagraphStyle(
            'LineStyle',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER
        )
        
        # Tabela com duas colunas para assinaturas
        signature_data = [
            [Paragraph("_______________________________", line_style), 
             Paragraph("_______________________________", line_style)],
            [Paragraph("Professor(a)", signature_style), 
             Paragraph("Gestão Escolar", signature_style)]
        ]
        
        signature_table = Table(signature_data, colWidths=[3*inch, 3*inch])
        signature_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        story.append(signature_table)
        
        # Build PDF
        doc.build(story)
        pdf_data = buffer.getvalue()
        buffer.close()
        return pdf_data
        
    @staticmethod
    def export_professor_individual_docx(professor_data: Dict[str, Any], escola_nome: str = '') -> bytes:
        """Export individual professor report as DOCX"""
        doc = Document()
        buffer = BytesIO()
        
        # Importar a imagem da logo
        import os
        from docx.shared import Cm
        # Tentar primeiro com PNG, depois com JPG, e por último SVG
        logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'logo_sc.png')
        if not os.path.exists(logo_path):
            logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'logo_sc.jpg')
            if not os.path.exists(logo_path):
                logo_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'images', 'logo_sc.svg')
        
        # Criar tabela para o cabeçalho com logo
        header_table = doc.add_table(rows=1, cols=2)
        header_table.style = 'Table Grid'
        header_table.autofit = False
        
        # Definir larguras das colunas
        for cell in header_table.columns[0].cells:
            cell.width = Cm(3)  # Largura da coluna da logo
        
        for cell in header_table.columns[1].cells:
            cell.width = Cm(12)  # Largura da coluna do texto
        
        # Célula para a logo
        logo_cell = header_table.cell(0, 0)
        
        # Verificar se o arquivo existe
        if os.path.exists(logo_path):
            logo_paragraph = logo_cell.paragraphs[0]
            logo_run = logo_paragraph.add_run()
            logo_run.add_picture(logo_path, width=Cm(2.5))
            logo_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Célula para o texto do cabeçalho
        text_cell = header_table.cell(0, 1)
        
        # Adicionar textos do cabeçalho
        header_paragraph = text_cell.paragraphs[0]
        header_paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        header_run = header_paragraph.add_run("ESTADO DE SANTA CATARINA\n")
        header_run.bold = True
        
        header_run = header_paragraph.add_run("SECRETARIA DE ESTADO DA EDUCAÇÃO\n")
        header_run.bold = True
        
        header_run = header_paragraph.add_run("COORDENADORIA REGIONAL DE CONCÓRDIA")
        header_run.bold = True
        
        if escola_nome:
            header_run = header_paragraph.add_run(f"\n{escola_nome}")
            header_run.bold = True
        
        doc.add_paragraph()
        
        # Title
        title = doc.add_heading(f'ATA por Professor: {professor_data["professor_nome"]}', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        doc.add_paragraph()
        
        # Professor Info Section
        doc.add_heading('Informações do Professor', level=1)
        p = doc.add_paragraph()
        p.add_run('Nome: ').bold = True
        p.add_run(professor_data['professor_nome'])
        
        p = doc.add_paragraph()
        p.add_run('Total de Aulas: ').bold = True
        p.add_run(f"{professor_data.get('total_aulas', 0)} aulas por semana")
        
        p = doc.add_paragraph()
        p.add_run('Total de Turmas: ').bold = True
        p.add_run(f"{professor_data.get('total_turmas', 0)} turmas")
        
        # Disciplinas Habilitadas
        doc.add_heading('Disciplinas Habilitadas', level=1)
        if professor_data['disciplinas_habilitadas']:
            for disciplina in professor_data['disciplinas_habilitadas']:
                doc.add_paragraph(disciplina, style='List Bullet')
        else:
            doc.add_paragraph('Nenhuma disciplina habilitada')
        
        # Alocações
        doc.add_heading('Alocações Atuais', level=1)
        if professor_data['alocacoes']:
            # Create table
            table = doc.add_table(rows=1, cols=4)
            table.style = 'Table Grid'
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            
            # Add header row
            header_cells = table.rows[0].cells
            header_cells[0].text = 'Turma'
            header_cells[1].text = 'Disciplina'
            header_cells[2].text = 'Turno'
            header_cells[3].text = 'Quantidade de Aulas'
            
            # Make header bold
            for cell in header_cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.bold = True
            
            # Add data rows
            for alocacao in professor_data['alocacoes']:
                row_cells = table.add_row().cells
                row_cells[0].text = alocacao['turma_nome']
                row_cells[1].text = alocacao['disciplina_nome']
                row_cells[2].text = alocacao.get('turma_turno', 'Não informado')
                row_cells[3].text = str(alocacao.get('quantidade_aulas', 1))
        else:
            doc.add_paragraph('Nenhuma alocação registrada')
        
        # Adicionar espaço para assinaturas
        doc.add_paragraph()
        doc.add_paragraph()
        doc.add_paragraph()
        
        # Criar tabela para assinaturas
        signature_table = doc.add_table(rows=2, cols=2)
        signature_table.style = 'Table Grid'
        signature_table.alignment = WD_TABLE_ALIGNMENT.CENTER
        
        # Adicionar linhas para assinatura
        cell1 = signature_table.cell(0, 0)
        cell1.text = "_______________________________"
        cell1_para = cell1.paragraphs[0]
        cell1_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        cell2 = signature_table.cell(0, 1)
        cell2.text = "_______________________________"
        cell2_para = cell2.paragraphs[0]
        cell2_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Adicionar legendas
        cell3 = signature_table.cell(1, 0)
        cell3.text = "Professor(a)"
        cell3_para = cell3.paragraphs[0]
        cell3_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        cell4 = signature_table.cell(1, 1)
        cell4.text = "Gestão Escolar"
        cell4_para = cell4.paragraphs[0]
        cell4_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Remover bordas da tabela
        for row in signature_table.rows:
            for cell in row.cells:
                cell.border = None
        
        # Save document to buffer
        doc.save(buffer)
        docx_data = buffer.getvalue()
        buffer.close()
        return docx_data
    
    @staticmethod
    def get_general_summary(dados_turmas: List[Dict[str, Any]], dados_professores: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate general summary statistics"""
        total_turmas = len(dados_turmas)
        total_professores = len(dados_professores)
        
        # Count allocations
        total_alocacoes = 0
        total_aulas_alocadas = 0
        turmas_com_alocacao = 0
        professores_com_alocacao = 0
        
        for turma in dados_turmas:
            if turma['disciplinas']:
                turmas_com_alocacao += 1
                for disciplina in turma['disciplinas']:
                    total_alocacoes += 1
                    total_aulas_alocadas += disciplina.get('quantidade_aulas', 1)
        
        for professor in dados_professores:
            if professor['alocacoes']:
                professores_com_alocacao += 1
        
        # Calculate total possible classes per week
        total_aulas_semana = sum(turma['aulas_por_semana'] for turma in dados_turmas)
        
        return {
            'total_turmas': total_turmas,
            'total_professores': total_professores,
            'total_alocacoes': total_alocacoes,
            'total_aulas_alocadas': total_aulas_alocadas,
            'total_aulas_semana': total_aulas_semana,
            'turmas_com_alocacao': turmas_com_alocacao,
            'professores_com_alocacao': professores_com_alocacao,
            'percentual_turmas_alocadas': round((turmas_com_alocacao / total_turmas * 100) if total_turmas > 0 else 0, 1),
            'percentual_professores_alocados': round((professores_com_alocacao / total_professores * 100) if total_professores > 0 else 0, 1),
            'percentual_aulas_alocadas': round((total_aulas_alocadas / total_aulas_semana * 100) if total_aulas_semana > 0 else 0, 1)
        }

class TurnoManager:
    """Utility class for managing shift information"""
    
    TURNOS = [
        ('manha', 'Manhã'),
        ('tarde', 'Tarde'),
        ('noite', 'Noite'),
        ('integral', 'Integral')
    ]
    
    @staticmethod
    def get_turnos():
        """Get all available shifts"""
        return TurnoManager.TURNOS
    
    @staticmethod
    def get_turno_display(turno_key):
        """Get display name for shift key"""
        for key, display in TurnoManager.TURNOS:
            if key == turno_key:
                return display
        return turno_key

class ValidationUtils:
    """Utility class for data validation"""
    
    @staticmethod
    def validate_quantidade_aulas(quantidade):
        """Validate lesson quantity"""
        try:
            quantidade_int = int(quantidade)
            if quantidade_int < 1 or quantidade_int > 20:
                return False, "Quantidade de aulas deve ser entre 1 e 20"
            return True, quantidade_int
        except (ValueError, TypeError):
            return False, "Quantidade de aulas deve ser um número válido"
    
    @staticmethod
    def validate_turno(turno):
        """Validate shift"""
        valid_turnos = [key for key, _ in TurnoManager.TURNOS]
        if turno not in valid_turnos:
            return False, f"Turno deve ser um dos seguintes: {', '.join(valid_turnos)}"
        return True, turno