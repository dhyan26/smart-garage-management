import os
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image

def generate_invoice_pdf(invoice, service, customer, vehicle, parts_list):
    """
    Generates a professional PDF invoice for a completed service.
    Saves to static/uploads/invoices/invoice_<id>.pdf
    """
    upload_dir = Path(__file__).resolve().parent.parent / 'static' / 'uploads' / 'invoices'
    os.makedirs(upload_dir, exist_ok=True)

    filename = f"invoice_{invoice.id}.pdf"
    filepath = upload_dir / filename

    doc = SimpleDocTemplate(
        str(filepath),
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    story = []
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'InvoiceTitle',
        parent=styles['Heading1'],
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#0f172a'),
        fontName='Helvetica-Bold'
    )
    subtitle_style = ParagraphStyle(
        'InvoiceSub',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#64748b')
    )
    section_heading = ParagraphStyle(
        'SecHeading',
        parent=styles['Heading2'],
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#2563eb'),
        fontName='Helvetica-Bold'
    )

    # Header Table
    header_data = [
        [
            Paragraph("<b>SMART GARAGE AUTO CARE</b><br/><font color='#64748b' size='9'>Multi-Brand Auto Repair & Service Center<br/>100 Outer Ring Road, HSR Layout, Bengaluru - 560102<br/>Phone: +91 (080) 2345-6789 | GSTIN: 29AAAAA0000A1Z5</font>", subtitle_style),
            Paragraph(f"<font color='#2563eb' size='20'><b>INVOICE</b></font><br/><br/><b>Invoice #:</b> INV-{invoice.id:05d}<br/><b>Date:</b> {invoice.invoice_date.strftime('%Y-%m-%d')}<br/><b>Status:</b> {invoice.payment_status.upper()}", subtitle_style)
        ]
    ]
    header_table = Table(header_data, colWidths=[300, 240])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('ALIGN', (1,0), (1,0), 'RIGHT'),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 15))

    # Customer & Vehicle Info
    info_data = [
        [
            Paragraph("<b>BILLED TO:</b>", section_heading),
            Paragraph("<b>VEHICLE DETAILS:</b>", section_heading)
        ],
        [
            Paragraph(f"<b>{customer.name}</b><br/>Phone: {customer.phone}<br/>Email: {customer.email or 'N/A'}<br/>Address: {customer.address or 'N/A'}", subtitle_style),
            Paragraph(f"<b>{vehicle.year} {vehicle.make} {vehicle.model}</b><br/>Plate: {vehicle.license_plate}<br/>VIN: {vehicle.vin or 'N/A'}<br/>Odometer: {vehicle.mileage} km", subtitle_style)
        ]
    ]
    info_table = Table(info_data, colWidths=[270, 270])
    info_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#e2e8f0')),
        ('PADDING', (0,0), (-1,-1), 10),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 20))

    # Itemized Breakdown Table
    header_style = ParagraphStyle('TH', parent=subtitle_style, textColor=colors.white, fontName='Helvetica-Bold')
    table_data = [
        [
            Paragraph("Item Description", header_style),
            Paragraph("Qty/Hours", header_style),
            Paragraph("Unit Price", header_style),
            Paragraph("Total Amount", header_style)
        ]
    ]

    # Service Labor
    labor_cost = float(service.calculate_total_labor_cost())
    mechanic_name = service.mechanic.name if service.mechanic else "General Technician"
    table_data.append([
        Paragraph(f"<b>Labor & Diagnostics:</b> {service.service_type} ({mechanic_name})", subtitle_style),
        Paragraph(f"{service.labor_hours or 0.0} hrs", subtitle_style),
        Paragraph(f"Rs. {float(service.mechanic.hourly_rate if service.mechanic else 350):,.2f}", subtitle_style),
        Paragraph(f"Rs. {labor_cost:,.2f}", subtitle_style)
    ])

    # Parts List
    for item in parts_list:
        part_total = float(item.unit_price) * item.quantity
        table_data.append([
            Paragraph(f"<b>Part:</b> {item.part.part_name} ({item.part.part_number})", subtitle_style),
            Paragraph(f"{item.quantity}", subtitle_style),
            Paragraph(f"Rs. {float(item.unit_price):,.2f}", subtitle_style),
            Paragraph(f"Rs. {part_total:,.2f}", subtitle_style)
        ])

    items_table = Table(table_data, colWidths=[260, 80, 100, 100])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e293b')),
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ('ALIGN', (3,0), (3,-1), 'RIGHT'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#e2e8f0')),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 15))

    # Summary Totals Table
    summary_data = [
        ["Subtotal:", f"Rs. {float(invoice.total_amount):,.2f}"],
        ["GST Tax (18%):", f"Rs. {float(invoice.tax_amount):,.2f}"],
        ["Discount:", f"-Rs. {float(invoice.discount_amount):,.2f}"],
        ["GRAND TOTAL:", f"Rs. {float(invoice.final_amount):,.2f}"]
    ]
    summary_table = Table(summary_data, colWidths=[400, 140])
    summary_table.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'RIGHT'),
        ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,-1), (-1,-1), 12),
        ('TEXTCOLOR', (0,-1), (-1,-1), colors.HexColor('#2563eb')),
        ('LINEABOVE', (0,-1), (-1,-1), 1, colors.HexColor('#0f172a')),
        ('PADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 30))

    # Footer note
    footer_p = Paragraph("Thank you for choosing Smart Garage! For inquiries, contact support@smartgarage.in.", subtitle_style)
    story.append(footer_p)

    doc.build(story)

    return f"uploads/invoices/{filename}"
