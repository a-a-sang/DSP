import fitz

def number(doc, start=0):
    """Use physical PDF page numbers. Keep the cover blank."""
    for i in range(start,len(doc)):
        p=doc[i]
        label=str(i+1)
        width=fitz.get_text_length(label,fontname='helv',fontsize=10)
        p.insert_text(((p.rect.width-width)/2,p.rect.height-17),label,fontsize=10,color=(.19,.28,.36))
        ref=p.get_contents()[-1]
        doc.update_stream(ref,b'% DSP folio\n'+doc.xref_stream(ref))

def unnumber(doc):
    """Discard only the standalone edition's page numbers before combining it."""
    for p in doc:
        for ref in p.get_contents():
            if doc.xref_stream(ref).startswith(b'% DSP folio'):
                doc.update_stream(ref,b'')
