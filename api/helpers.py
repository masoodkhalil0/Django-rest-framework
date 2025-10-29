from io import BytesIO
from django.template.loader import get_template
from xhtml2pdf import pisa
import uuid
from django.conf import settings
import os

def save_pdf(params: dict):
    template = get_template('pdf.html')
    html = template.render(params)
    
    file_name = uuid.uuid4()
    
    try:
        # Ensure media directory exists
        os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
        
        # Create the correct file path
        file_path = os.path.join(settings.MEDIA_ROOT, f'{file_name}.pdf')
        
        # Generate PDF and save to file
        with open(file_path, 'wb') as output:
            pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), output)
        
        if pdf.err:
            return '', False
            
        return file_name, True
        
    except Exception as e:
        print(f"Error generating PDF: {e}")
        return '', False