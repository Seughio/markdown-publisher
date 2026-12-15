"""Bind the ten actual design notes. No printing, cropping or scaling of article pages."""
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import NameObject, DictionaryObject, TextStringObject
from pypdf.generic import Fit

from editions import PRESS, NOTES, check_samples
from printshop import ROOT, SOURCE, BRAND, CACHE, WEB, FONTS


def proof_fonts(folder):
    # Typst 0.14 reads static faces. Unique local family names avoid collisions
    # with system fonts. These instances live only in the temporary build directory.
    for name, weight, optical, alias in [
            ('display',650,26,'MP Display'), ('sans',530,14,'MP Sans'),
            ('serif',425,12,'MP Serif'), ('italic',470,28,'MP Serif')]:
        font=TTFont(FONTS[name],recalcTimestamp=False)
        axes={axis.axisTag: weight if axis.axisTag=='wght' else optical for axis in font['fvar'].axes}
        instance=instantiateVariableFont(font,axes,inplace=True)
        style='Italic' if name=='italic' else 'Regular'
        new={1:alias,2:style,3:alias+' '+style,4:alias+' '+style,6:alias.replace(' ','')+'-'+style,
             16:alias,17:style}
        for record in instance['name'].names:
            if record.nameID in new:
                record.string=new[record.nameID].encode(record.getEncoding())
        instance.save(folder/(name+'.ttf'))


def bind(folder):
    proof_fonts(folder)
    # A 300 ppi impression keeps the collection small enough to browse.
    plate=Image.open(BRAND/'illustration/reading-room.png').convert('RGB')
    plate.thumbnail((2480,1240),Image.Resampling.LANCZOS)
    CACHE.mkdir(parents=True, exist_ok=True)
    plate.save(CACHE/'volume-cover.jpg',quality=96,subsampling=0,optimize=True)
    pdf=folder/'binding.pdf'
    typst=os.environ.get('MD2PDF_TYPST','typst')
    env=os.environ.copy()
    env.pop('TYPST_FONT_PATHS',None)
    subprocess.run([typst,'compile','--root',str(ROOT),'--creation-timestamp','0',
                    '--ignore-system-fonts','--font-path',str(folder),
                    str(SOURCE/'binding.typ'),str(pdf)],env=env,check=True)
    binding=PdfReader(pdf)
    writer = PdfWriter()
    writer.pdf_header='%PDF-1.7'
    writer.add_metadata({'/Title':'Design Notes · Ten publishing layouts',
                         '/Author':'Markdown Publisher','/Creator':'Markdown Publisher · Brand Series',
                         '/Subject':'Ten original manuscripts and their printed pages',
                         '/Producer':'Typst and pypdf'})
    writer.add_page(binding.pages[0])
    writer.add_page(binding.pages[1])
    for c in NOTES.values():
        source=PdfReader(PRESS/c['pdf'])
        if len(source.pages)!=1:
            raise ValueError('Review the contents page for '+c['name'])
        writer.add_page(source.pages[0])
    writer.add_page(binding.pages[2])
    writer.add_outline_item('Design Notes',0,fit=Fit.fit())
    index=writer.add_outline_item('Contents',1,fit=Fit.fit())
    mm=72/25.4
    for j,c in enumerate(NOTES.values()):
        title=f"{j+1:02d}   {c['title']}"
        writer.add_outline_item(title,j+2,parent=index,fit=Fit.fit())
        y=297-(78+j*18.2)
        link=Link(rect=(19*mm,(y-18)*mm,191*mm,(y-.2)*mm),target_page_index=j+2,fit=Fit.fit())
        link[NameObject('/Contents')]=TextStringObject(title)
        dest=writer.add_annotation(1,link)
        # ISO 32000 local destinations use a page reference.
        dest['/Dest'][0]=writer.pages[j+2].indirect_reference
    writer.add_outline_item('Colophon',12,fit=Fit.fit())
    writer.add_annotation(0,Link(rect=(18*mm,202*mm,190*mm,252*mm),target_page_index=1,
                                 fit=Fit.fit()))['/Dest'][0]=writer.pages[1].indirect_reference
    writer.page_mode='/UseOutlines'
    writer.root_object[NameObject('/Lang')]=TextStringObject('en')
    writer.root_object[NameObject('/ViewerPreferences')]=DictionaryObject({
        NameObject('/PrintScaling'):NameObject('/None')})
    writer.write(WEB/'design-notes.pdf')


def build():
    check_samples()
    with TemporaryDirectory() as temp:
        bind(Path(temp))


if __name__=='__main__':
    build()
