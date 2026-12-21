#!/usr/bin/env python3
"""Render SVG plates to PNG or multipage PDF with local librsvg and cairo.

python3 bell-render.py input.svg out.png --width 1280
python3 bell-render.py plates/*.svg book.pdf --width 960
"""
import argparse,ctypes as c,os,sys,math,xml.etree.ElementTree as ET
from pathlib import Path
P,D,I,U,S=c.c_void_p,c.c_double,c.c_int,c.c_uint,c.c_char_p
def F(lib,name,ret,*args):
    fn=getattr(lib,name); fn.restype=ret; fn.argtypes=args
    return fn
font=c.CDLL("libfontconfig.so.1")
fc=F(font,"FcConfigGetCurrent",P)()
add=F(font,"FcConfigAppFontAddFile",I,P,S)
folder=Path('/mnt/c/Windows/Fonts')
for file in ('msyh.ttc','msyhbd.ttc','msyhl.ttc','simsun.ttc','simhei.ttf','simfang.ttf','Deng.ttf','Dengb.ttf','simkai.ttf','georgia.ttf','georgiab.ttf','times.ttf','consola.ttf'):
    fp=folder/file
    if fp.is_file(): add(fc,os.fsencode(fp))
car=c.CDLL('libcairo.so.2')
rsvg=c.CDLL('librsvg-2.so.2')
unref=F(c.CDLL('libgobject-2.0.so.0'),'g_object_unref',None,P)
load=F(rsvg,'rsvg_handle_new_from_file',P,S,P)
render=F(rsvg,'rsvg_handle_render_document',I,P,P,P,P)
class Rect(c.Structure):
    _fields_=[(k,D) for k in ('x','y','width','height')]
new=F(car,'cairo_image_surface_create',P,I,I,I)
newpdf=F(car,'cairo_pdf_surface_create',P,S,D,D)
page_size=F(car,'cairo_pdf_surface_set_size',None,P,D,D)
cr=F(car,'cairo_create',P,P)
write=F(car,'cairo_surface_write_to_png',I,P,S)
page=F(car,'cairo_show_page',None,P)
end=F(car,'cairo_surface_finish',None,P)
status=F(car,'cairo_surface_status',I,P)
rem=F(car,'cairo_destroy',None,P)
free=F(car,'cairo_surface_destroy',None,P)
def execute(inputs,output,width=0):
    pdf=output.lower().endswith('.pdf')
    if len(inputs)>1 and not pdf: raise ValueError('one SVG per PNG')
    surface=None
    for p in inputs:
        a=ET.parse(p).getroot().attrib
        if 'viewBox' in a: _,_,w,h=map(float,a['viewBox'].replace(',',' ').split())
        else: w,h=(float(a[k].replace('px','')) for k in ('width','height'))
        if width: h=h*width/w; w=width
        w,h=math.ceil(w),math.ceil(h)
        if not surface: surface=newpdf(os.fsencode(output),w,h) if pdf else new(0,w,h)
        if pdf: page_size(surface,w,h)
        handle=load(os.fsencode(p),None)
        if not handle: raise ValueError('invalid SVG '+str(p))
        context=cr(surface)
        if not render(handle,context,c.byref(Rect(0,0,w,h)),None): raise RuntimeError(p)
        if pdf: page(context)
        elif write(surface,os.fsencode(output)): raise IOError(output)
        rem(context); unref(handle)
    end(surface)
    if status(surface): raise RuntimeError('cairo error '+output)
    free(surface)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('inputs',nargs='+')
    parser.add_argument('output')
    parser.add_argument('--width','-w',type=int,default=0)
    a=parser.parse_args()
    execute(a.inputs,a.output,a.width)
