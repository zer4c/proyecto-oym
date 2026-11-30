from django.utils.timezone import localtime
from fpdf import FPDF
from fpdf.enums import XPos, YPos

GREEN = (13, 91, 67)
DARK_GREEN = (7, 61, 46)
ORANGE = (244, 122, 55)
MINT = (223, 244, 232)
INK = (23, 52, 43)
MUTED = (76, 101, 92)


class InformeAmbiental(FPDF):
    def header(self):
        self.set_fill_color(*DARK_GREEN)
        self.rect(0, 0, self.w, 34, style='F')
        self.set_fill_color(*ORANGE)
        self.rect(0, 34, self.w, 1.5, style='F')
        self.set_xy(self.l_margin, 11)
        self.set_font('Helvetica', 'B', 18)
        self.set_text_color(255, 255, 255)
        self.cell(23, 9, 'Recicla')
        self.set_text_color(255, 176, 127)
        self.cell(0, 9, 'Edu')
        self.set_y(45)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', '', 9)
        self.set_text_color(*MUTED)
        self.cell(0, 6, f'ReciclaEdu  /  {self.page_no()}', align='R')


def construir_pdf(auditoria, conclusion):
    pdf = InformeAmbiental()
    pdf.set_margins(18, 18, 18)
    pdf.set_auto_page_break(True, margin=20)
    pdf.set_title('ReciclaEdu | Informe ambiental')
    pdf.set_author('ReciclaEdu')
    pdf.add_page()
    pdf.set_text_color(*INK)
    pdf.set_font('Helvetica', 'B', 25)
    pdf.cell(0, 13, 'Informe ambiental', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font('Helvetica', '', 11)
    pdf.set_text_color(*MUTED)
    fecha = localtime(auditoria.fecha_auditoria).strftime('%d/%m/%Y %H:%M')
    pdf.cell(0, 8, f'Auditoría {auditoria.pk}  /  {fecha}', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(6)

    pdf.set_fill_color(*MINT)
    pdf.set_text_color(*GREEN)
    pdf.set_font('Helvetica', 'B', 11)
    for etiqueta, valor in (
        ('Registros de residuos', str(auditoria.total_residuos_procesados)),
        ('Ingresos estimados', f'{auditoria.total_ingresos_bs:.2f} Bs.'),
        ('Costos estimados', f'{auditoria.total_egresos_bs:.2f} Bs.'),
        ('Balance neto estimado', f'{auditoria.balance_neto_bs:.2f} Bs.'),
        ('Impacto estimado de CO2', f'{auditoria.co2_mitigado_total_kg:.2f} kg'),
    ):
        pdf.cell(113, 9, '  ' + etiqueta, fill=True)
        pdf.cell(0, 9, valor + '  ', align='R', fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(10)
    pdf.set_text_color(*INK)
    pdf.set_font('Helvetica', 'B', 15)
    pdf.cell(0, 9, 'Conclusión', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font('Helvetica', '', 11)
    texto = conclusion.translate(str.maketrans({'–': '-', '—': '-', '’': "'", '₂': '2'}))
    pdf.multi_cell(0, 6, texto.encode('latin-1', errors='replace').decode('latin-1'))
    return bytes(pdf.output())
