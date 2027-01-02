from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import Table
from reportlab.platypus import TableStyle
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from config import convert_date
import os
import textwrap
from datetime import datetime
from env import *

from db import return_fw_data, return_fw_contact_df, return_company_data, return_company_address, return_company_contact, get_pallet_details

pdfmetrics.registerFont(TTFont('LVSerif', r'fonts\LiberationSerif-Regular.ttf'))
pdfmetrics.registerFont(TTFont('LVSerif-Bold', r'fonts\LiberationSerif-Bold.ttf'))
registerFontFamily('LVSerif', normal='LVSerif', bold='LVSerif-Bold')

pdfmetrics.registerFont(TTFont('LVLibSans', r'fonts\Liberation Sans\LiberationSans-Regular.ttf'))
pdfmetrics.registerFont(TTFont('LVLibSans-Bold', r'fonts\Liberation Sans\LiberationSans-Bold.ttf'))
registerFontFamily('LVLibSans', normal='LVLibSans', bold='LVLibSans-Bold')

document_title = 'GEMOSS CMR'
cmr_number = 100000
page_number = 1

# draws a small rectangle with a number of page inside of it.
def draw_number_box(pdf, x, y, number, color="#B00020"):
    width, height = 40, 26
    font, size = "LVLibSans-Bold", 16   # or "Arial-Bold"

    pdf.saveState()   # so the colour and font changes don't affect later drawing

    pdf.rect(x, y, width, height, stroke=0, fill=1)

    pdf.setFillColor(colors.white)
    pdf.setFont(font, size)
    pdf.drawCentredString(x + width / 2, y + height / 2 - size * 0.36, str(number))

    pdf.restoreState()

def draw_start(pdf, y, color):
    pdf.setFont("LVLibSans-Bold", 13)
    pdf.setFillColor(colors.HexColor(color))
    pdf.setStrokeColor(colors.HexColor(color))
    
    pdf.drawString(80, 798, f"CMR INTERNATIONAL CONSIGNMENT NOTE") # Draws text centered at the specified (x, y) position.
    y -= 8
    draw_number_box(pdf, 30, 790, page_number, color)
    y -= 5
    y_start = y
    
    pdf.setFillColor(colors.HexColor(color))
    pdf.line(30, y, 565, y) # horizontal
    y -= 8
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.drawString(33, y, "1 Sender (name, address, country)")
    pdf.drawString(303, y, "16 Carrier (name, address, country)")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.drawString(33, y, "Expéditeur")
    pdf.drawString(303, y, "Transporteur")
    y -= 10
    pdf.setFont("LVLibSans", 8)
    pdf.setFillColor("black")
    pdf.drawString(35, y, "NUTFAIR GMBH")
    pdf.drawString(305, y, "Hellmann Worldwide Logistics SIA")
    y -= 10
    pdf.drawString(35, y, "Carl Wolter GmbH")
    pdf.drawString(305, y, "Dēļu iela 2")
    y -= 10
    pdf.drawString(35, y, "Am Windhukkai 5")
    pdf.drawString(305, y, "Rīga, LV-1004")
    y -= 10
    pdf.drawString(35, y, "Hamburg, 20457")
    pdf.drawString(305, y, "Latvia")
    y -= 10
    pdf.drawString(35, y, "Germany")
    pdf.drawString(305, y, "VAT Nr: LV40103183374")
    y -= 5
    pdf.line(30, y, 565, y)
    y -= 8
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "2 Consignee (name, address, country)")
    pdf.drawString(303, y, "17 Successive carriers (name, address, receipt date, signature)")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.drawString(33, y, "Destinataire")
    pdf.drawString(303, y, "Transporteurs successifs")
    y -= 10
    pdf.setFont("LVLibSans", 8)
    pdf.setFillColor("black")
    pdf.drawString(35, y, "GEMOSS SIA")
    pdf.drawString(305, y, "VILKS SIA")
    y -= 10
    pdf.drawString(35, y, "Gemoss warehouse - Mūkusalas street 75A")
    pdf.drawString(305, y, "Katlakalna iela 9A")
    y -= 10
    pdf.drawString(35, y, "Mûkusalas iela 75A")
    pdf.drawString(305, y, "Rīga, LV-1073")
    y -= 10
    pdf.drawString(35, y, "Riga, LV-1004")
    pdf.drawString(305, y, "Latvia")
    y -= 10
    pdf.drawString(35, y, "Latvia")
    pdf.drawString(305, y, "VAT Nr: LV40103743254")
    y -= 5
    pdf.line(30, y, 565, y)
    y -= 8
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "3 Place of delivery of the goods")
    pdf.drawString(303, y, "18 Carrier's reservations and observations (state grounds)")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.drawString(33, y, "Lieu prévu pour la livraison")
    pdf.drawString(303, y, "Réserves et observations du transporteur")
    y -= 10
    pdf.setFont("LVLibSans", 8)
    pdf.setFillColor("black")
    pdf.drawString(35, y, "Mûkusalas iela 75A")
    y -= 10
    pdf.drawString(35, y, "Riga, LV-1004")
    y -= 5
    pdf.line(30, y, 301, y)
    y -= 8
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "4 Place and date of taking over the goods")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.drawString(33, y, "Lieu et date de la prise en charge")
    y -= 10
    pdf.setFont("LVLibSans", 8)
    pdf.setFillColor("black")
    pdf.drawString(35, y, "30.12.2026")
    y -= 10
    pdf.drawString(35, y, "Am Windhukkai 5")
    y -= 10
    pdf.drawString(35, y, "Hamburg, 20457")
    y -= 5
    pdf.line(30, y, 301, y)
    y -= 8
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "5 Documents attached")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.drawString(33, y, "Documents annexés")
    y -= 10
    pdf.setFont("LVLibSans", 8)
    pdf.setFillColor("black")
    pdf.drawString(35, y, "Invoice; Packing list")
    y -= 5
    pdf.line(30, y, 565, y)
    pdf.line(301, y_start, 301, y) # vertical centered  from top
    
    y_pallets_start = y
    y -= 8
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "6 Marks & Nos")
    pdf.drawString(103, y, "7 No. of pkgs ")
    pdf.drawString(153, y, "8 Packing")
    pdf.drawString(223, y, "9 Nature of goods")
    pdf.drawString(423, y, "10 Stat. No.")
    pdf.drawString(473, y, "11 Gross kg")
    pdf.drawString(523, y, "12 Volume m³")
    y -= 10
    pdf.setFont("LVLibSans", 8)
    pdf.setFillColor("black")
    pdf.drawString(35, y, "Pallet information")
    pdf.drawString(105, y, "5")
    pdf.drawString(155, y, "pallet")
    pdf.drawString(225, y, "Edible products L:120 W:80 H:240")
    pdf.drawString(475, y, "4000")
    pdf.drawString(525, y, "0.40 ldm")
    y -= 120
    pdf.line(30, y, 565, y)

    
    pdf.line(100, y_pallets_start, 100, y) # vertical middle #1 for pallet section
    pdf.line(150, y_pallets_start, 150, y) # vertical middle #2 for pallet section
    pdf.line(220, y_pallets_start, 220, y) # vertical middle #3 for pallet section
    pdf.line(420, y_pallets_start, 420, y) # vertical middle #4 for pallet section
    pdf.line(470, y_pallets_start, 470, y) # vertical middle #5 for pallet section
    pdf.line(520, y_pallets_start, 520, y) # vertical middle #6 for pallet section
    
    y -= 13
    
    pdf.setFont("LVLibSans-Bold", 8)
    pdf.setFillColor("black")
    pdf.drawString(33, y, f"TOTAL:  pallets/packages: 5  |   Weights: 4000 kg   |  LDM: 2.0   |   Volume: 10 m³")
    y -= 7
    pdf.line(30, y, 565, y) # horizontal
    
    y_middle = y
    y -= 10
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "13 Sender's instructions (customs and other formalities)")
    pdf.drawString(303, y, "19 Special agreements")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.drawString(33, y, "Instructions de l'expéditeur")
    pdf.drawString(303, y, "Conventions particulières")
    y -= 10
    pdf.setFont("LVLibSans", 8)
    pdf.setFillColor("black")
    pdf.drawString(35, y, "Fixed delivery time: 09:00-11:00")
    y -= 40
    pdf.line(30, y, 565, y) # horizontal
    y -= 8
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "14 Payment of carriage")
    pdf.drawString(303, y, "15 Cash on delivery")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.drawString(33, y, "Prescriptions d'affranchissement")
    pdf.drawString(303, y, "Remboursement")
    y -= 10
    pdf.setFont("LVLibSans", 8)
    pdf.setFillColor("black")
    pdf.drawString(35, y, "Bank transfer")
    y -= 10
    pdf.line(30, y, 565, y) # horizontal
    y -= 8
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "Declared value / special interest / insurance")
    pdf.drawString(303, y, "20 Charges: to be paid by sender / consignee")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.drawString(33, y, "Valeur déclarée / intérêt spécial / assurance")
    pdf.drawString(303, y, "À payer par")
    y -= 10
    pdf.setFont("LVLibSans", 8)
    pdf.setFillColor("black")
    pdf.drawString(35, y, "n/a")
    y -= 40
    pdf.line(30, y, 565, y) # horizontal
    y -= 8
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "21 Established in / on")
    pdf.drawString(303, y, "Cabotage / references")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.drawString(33, y, "Établie à / le")
    y -= 10
    pdf.setFont("LVLibSans", 8)
    pdf.setFillColor("black")
    pdf.drawString(35, y, "01.01.2027 (DD/MM/YYYY)")
    y -= 10
    pdf.line(30, y, 565, y) # horizontal
    pdf.line(301, y_middle, 301, y) # vertical centered  after pallet information
    y -= 8
        
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "Convention clause (Art. 6(1)(k))")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.setFillColor("black")
    pdf.drawString(33, y, "This carriage is subject, notwithstanding any clause to the contrary, to the Convention on the Contract for the International Carriage of Goods by Road (CMR). / Ce transport est soumis, nonobstant")
    y -= 7
    pdf.drawString(33, y, "toute clause contraire, à la Convention relative au contrat de transport international de marchandises par route (CMR).")
    y -= 5
    pdf.line(30, y, 565, y) # horizontal
    y_bottom = y
    y -= 8
    
    pdf.setFont("LVLibSans-Bold", 6)
    pdf.setFillColor(color)
    pdf.drawString(33, y, "22 Sender: signature and stamp")
    pdf.drawString(211, y, "23 Carrier: signature and stamp")
    pdf.drawString(389, y, "24 Goods received: consignee")
    y -= 7
    pdf.setFont("LVLibSans", 6)
    pdf.drawString(33, y, "Expéditeur")
    pdf.drawString(211, y, "Transporteur")
    pdf.drawString(389, y, "Destinataire")
    y -= 10
    pdf.setFont("LVLibSans", 6)
    pdf.setFillColor("black")
    pdf.drawString(389, y, "Place:")
    y -= 15
    pdf.drawString(389, y, "Date of delivery:")
    y -= 15
    pdf.drawString(389, y, "Name/surname:")
    y -= 15
    pdf.drawString(389, y, "Signature:")
    y -= 15
    pdf.drawString(389, y, "Stamp:")
    y -= 10
    pdf.line(30, y, 565, y) # horizontal
    pdf.line(208, y_bottom, 208, y) # vertical signature section line #1
    pdf.line(386, y_bottom, 386, y) # vertical signature section line #2

    pdf.line(30, y_start, 30, y) # vertical left from top
    pdf.line(565, y_start, 565, y) # vertical right  from top

def create_cmr(data=None):
    y = 798
    
    ### CREATES THE ACTUAL PDF FILE ###
    filename = f"Gemoss CMR Nr {cmr_number}.pdf"
    pdf_path = os.path.join(os.path.expanduser("~"), "Downloads", filename)
    
    pdf = canvas.Canvas(pdf_path)
    pdf.setTitle(document_title)
    
    color="#B00020"
    draw_start(pdf, y, color)
    
    pdf.showPage()
    pdf.save()
    os.startfile(pdf_path)
    
create_cmr()