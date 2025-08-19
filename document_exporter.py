"""
Document Exporter for School Allocation System
Handles PDF and DOC generation for professor reports
"""

from typing import Dict, List, Any
from io import BytesIO
import os
from datetime import datetime

# PDF generation
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# DOC generation
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT


class DocumentExporter:
    """Handles document export functionality"""
    
    @staticmethod
    def export_professor_pdf(professor_data: Dict[str, Any]) -> bytes:
        """Export professor report as PDF"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER
        )
        story.append(Paragraph(f"Relatório do Professor: {professor_data['professor_nome']}", title_style))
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
            # Create table for allocations
            table_data = [['Turma', 'Turno', 'Disciplina', 'Aulas/Semana']]
            
            turno_display = {'manha': 'Manhã', 'tarde': 'Tarde', 'noite': 'Noite', 'integral': 'Integral'}
            
            for alocacao in professor_data['alocacoes']:
                turno = turno_display.get(alocacao.get('turma_turno', 'manha'), 'Manhã')
                table_data.append([
                    alocacao['turma_nome'],
                    turno,
                    alocacao['disciplina_nome'],
                    str(alocacao.get('quantidade_aulas', 1))
                ])
            
            table = Table(table_data, colWidths=[2*inch, 1*inch, 2*inch, 1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(table)
        else:
            story.append(Paragraph("Nenhuma alocação realizada", info_style))
        
        story.append(Spacer(1, 30))
        
        # Footer
        footer_style = ParagraphStyle(
            'FooterStyle',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER
        )
        story.append(Paragraph(f"Relatório gerado em {datetime.now().strftime('%d/%m/%Y às %H:%M')}", footer_style))
        
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    
    @staticmethod
    def export_professor_docx(professor_data: Dict[str, Any]) -> bytes:
        """Export professor report as DOCX"""
        doc = Document()
        
        # Title
        title = doc.add_heading(f'Relatório do Professor: {professor_data["professor_nome"]}', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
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
            
            # Header row
            hdr_cells = table.rows[0].cells
            hdr_cells[0].text = 'Turma'
            hdr_cells[1].text = 'Turno'
            hdr_cells[2].text = 'Disciplina'
            hdr_cells[3].text = 'Aulas/Semana'
            
            # Make header bold
            for cell in hdr_cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
            
            turno_display = {'manha': 'Manhã', 'tarde': 'Tarde', 'noite': 'Noite', 'integral': 'Integral'}
            
            # Data rows
            for alocacao in professor_data['alocacoes']:
                row_cells = table.add_row().cells
                row_cells[0].text = alocacao['turma_nome']
                row_cells[1].text = turno_display.get(alocacao.get('turma_turno', 'manha'), 'Manhã')
                row_cells[2].text = alocacao['disciplina_nome']
                row_cells[3].text = str(alocacao.get('quantidade_aulas', 1))
        else:
            doc.add_paragraph('Nenhuma alocação realizada')
        
        # Footer
        doc.add_paragraph('')
        footer = doc.add_paragraph(f'Relatório gerado em {datetime.now().strftime("%d/%m/%Y às %H:%M")}')
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Save to BytesIO
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def export_all_professors_pdf(professors_data: List[Dict[str, Any]]) -> bytes:
        """Export all professors report as PDF"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=TA_CENTER
        )
        story.append(Paragraph("Relatório Geral de Professores", title_style))
        story.append(Spacer(1, 20))
        
        # Summary
        total_professores = len(professors_data)
        professores_com_alocacao = len([p for p in professors_data if p['alocacoes']])
        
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
        for professor_data in professors_data:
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