import json,sys,re
sys.stdout.reconfigure(encoding='utf-8')
f=sys.argv[1]
d=json.load(open(f,encoding='utf-8'));c=d['content']
body=c['tabs'][0]['documentTab']['body']['content']
T="t.0"
def rgb(h):
    h=h.lstrip('#');return {"color":{"rgbColor":{"red":int(h[0:2],16)/255,"green":int(h[2:4],16)/255,"blue":int(h[4:6],16)/255}}}
def pt(v):return {"magnitude":v,"unit":"PT"}
def rng(s,e):return {"tabId":T,"startIndex":s,"endIndex":e}
def bd(col,w,pad):return {"color":rgb(col),"width":pt(w),"padding":pt(pad),"dashStyle":"SOLID"}
R=[]
R.append({"updateDocumentStyle":{"documentStyle":{"pageSize":{"width":pt(792),"height":pt(612)},"marginTop":pt(72),"marginBottom":pt(72),"marginLeft":pt(72),"marginRight":pt(72)},"fields":"pageSize,marginTop,marginBottom,marginLeft,marginRight","tabId":T}})
def ptext(p):
    return ''.join(x.get('textRun',{}).get('content','') for x in p['elements'])
def style_par(e,ps,pf,ts=None,tf=None,whole=False):
    s,en=e['startIndex'],e['endIndex']
    R.append({"updateParagraphStyle":{"range":rng(s,en),"paragraphStyle":ps,"fields":pf}})
    if ts: R.append({"updateTextStyle":{"range":rng(s,en-1),"textStyle":ts,"fields":tf}})
FONT={"weightedFontFamily":{"fontFamily":"Arial"}}
def brackets(e,skip_links=True):
    for x in e['elements']:
        tr=x.get('textRun')
        if not tr: continue
        if skip_links and tr['textStyle'].get('link'): continue
        for m in re.finditer(r'\([^()\n]+\)',tr['content']):
            s=x['startIndex']+m.start();en=x['startIndex']+m.end()
            R.append({"updateTextStyle":{"range":rng(s,en),"textStyle":{"foregroundColor":rgb('#1D4ED8')},"fields":"foregroundColor"}})
tables=[]
for e in body:
    if 'table' in e: tables.append(e);continue
    if 'paragraph' not in e: continue
    p=e['paragraph'];n=p['paragraphStyle'].get('namedStyleType');t=ptext(p)
    s,en=e['startIndex'],e['endIndex']
    hasimg=any('inlineObjectElement' in x for x in p['elements'])
    if n=='HEADING_1':
        style_par(e,{"alignment":"START","shading":{"backgroundColor":rgb('#1F3B8A')},"spaceAbove":pt(24),"spaceBelow":pt(12),"indentStart":pt(0)},"alignment,shading,spaceAbove,spaceBelow",{"foregroundColor":rgb('#FFFFFF'),"bold":True,"fontSize":pt(20),**FONT},"foregroundColor,bold,fontSize,weightedFontFamily")
    elif n=='HEADING_2':
        style_par(e,{"shading":{"backgroundColor":rgb('#F2F5FA')},"borderLeft":bd('#475469',4.5,6),"spaceAbove":pt(16),"spaceBelow":pt(8),"keepWithNext":True},"shading,borderLeft,spaceAbove,spaceBelow,keepWithNext",{"foregroundColor":rgb('#1F3B8A'),"bold":True,"fontSize":pt(14),**FONT},"foregroundColor,bold,fontSize,weightedFontFamily")
    elif n=='HEADING_3':
        style_par(e,{"borderBottom":{"color":{},"width":pt(0),"padding":pt(0),"dashStyle":"SOLID"},"spaceAbove":pt(12),"spaceBelow":pt(4),"keepWithNext":True},"spaceAbove,spaceBelow,keepWithNext",{"foregroundColor":rgb('#302E82'),"bold":True,"fontSize":pt(12),**FONT},"foregroundColor,bold,fontSize,weightedFontFamily")
    elif hasimg:
        R.append({"updateParagraphStyle":{"range":rng(s,en),"paragraphStyle":{"alignment":"CENTER","spaceAbove":pt(6),"spaceBelow":pt(2)},"fields":"alignment,spaceAbove,spaceBelow"}})
    elif (t.startswith('Diagram ') and ':' in t[:12]) or t.startswith('Real-life photo:'):
        style_par(e,{"alignment":"CENTER","spaceAbove":pt(0),"spaceBelow":pt(8)},"alignment,spaceAbove,spaceBelow",{"italic":True,"bold":False,"fontSize":pt(10),"foregroundColor":rgb('#596678'),**FONT},"italic,bold,fontSize,foregroundColor,weightedFontFamily")
    elif t.startswith('How to read Diagram'):
        style_par(e,{"alignment":"START","shading":{"backgroundColor":rgb('#E0F2FE')},"borderLeft":bd('#0284C7',3.5,6),"spaceAbove":pt(4),"spaceBelow":pt(10)},"alignment,shading,borderLeft,spaceAbove,spaceBelow",{"fontSize":pt(11),"foregroundColor":rgb('#1E293B'),"italic":False,**FONT},"fontSize,foregroundColor,italic,weightedFontFamily")
        k=t.index(':')+1
        R.append({"updateTextStyle":{"range":rng(s,s+k),"textStyle":{"bold":True,"foregroundColor":rgb('#302E82')},"fields":"bold,foregroundColor"}})
        for m in re.finditer(r'\b(First|Second|Third),',t):
            R.append({"updateTextStyle":{"range":rng(s+m.start(),s+m.end()),"textStyle":{"bold":True,"foregroundColor":rgb('#302E82')},"fields":"bold,foregroundColor"}})
        brackets(p)
    elif t.startswith('Key idea:'):
        style_par(e,{"shading":{"backgroundColor":rgb('#FFF7D9')},"borderLeft":bd('#B5540A',4,8),"spaceAbove":pt(6),"spaceBelow":pt(10)},"shading,borderLeft,spaceAbove,spaceBelow",{"fontSize":pt(11),"foregroundColor":rgb('#1E293B'),**FONT},"fontSize,foregroundColor,weightedFontFamily")
        R.append({"updateTextStyle":{"range":rng(s,s+9),"textStyle":{"bold":True,"foregroundColor":rgb('#302E82')},"fields":"bold,foregroundColor"}})
        brackets(p)
    else:
        if t.strip()=='' : 
            R.append({"updateParagraphStyle":{"range":rng(s,en),"paragraphStyle":{"spaceAbove":pt(0),"spaceBelow":pt(0)},"fields":"spaceAbove,spaceBelow"}})
            continue
        R.append({"updateParagraphStyle":{"range":rng(s,en),"paragraphStyle":{"alignment":"START","spaceAbove":pt(0),"spaceBelow":pt(8),"lineSpacing":115},"fields":"alignment,spaceAbove,spaceBelow,lineSpacing"}})
        R.append({"updateTextStyle":{"range":rng(s,en-1),"textStyle":{"fontSize":pt(11),**FONT},"fields":"fontSize,weightedFontFamily"}})
        # ordering marker lead-ins and labels
        for m in re.finditer(r'^(Series:|Key idea:)|(?<=\|\s)(Problem:|Step:|Status:)|\b(First,|Second,|Third,)',t):
            R.append({"updateTextStyle":{"range":rng(s+m.start(),s+m.end()),"textStyle":{"bold":True,"foregroundColor":rgb('#302E82')},"fields":"bold,foregroundColor"}})
        brackets(p)
        if not any(x.get('textRun',{}).get('textStyle',{}).get('foregroundColor') for x in p['elements']):
            R.append({"updateTextStyle":{"range":rng(s,en-1),"textStyle":{"foregroundColor":rgb('#1E293B')},"fields":"foregroundColor"}})
# tables compact
CB={"color":rgb('#CBD5E1'),"width":pt(0.5),"dashStyle":"SOLID"}
for e in tables:
    tb=e['table'];ts=e['startIndex'];ncol=tb['columns'];rows=tb['tableRows'];nr=len(rows)
    hdr=[''.join(x.get('textRun',{}).get('content','') for pp in c['content'] for x in pp['paragraph']['elements']).strip() for c in rows[0]['tableCells']]
    if hdr[0] in ('#','Step'): w=[54]+[(648-54)/(ncol-1)]*(ncol-1)
    elif hdr[0]=='Pillar': w=[110,200,70,268]
    elif hdr[0]=='Decision': w=[120,150,278,100]
    else: w=[648/ncol]*ncol
    TS={"index":ts,"tabId":T}
    for ci in range(ncol):
        R.append({"updateTableColumnProperties":{"tableStartLocation":TS,"columnIndices":[ci],"tableColumnProperties":{"widthType":"FIXED_WIDTH","width":pt(round(w[ci],2))},"fields":"widthType,width"}})
    def tr_(r0,c0,rs,cs):return {"tableCellLocation":{"tableStartLocation":TS,"rowIndex":r0,"columnIndex":c0},"rowSpan":rs,"columnSpan":cs}
    R.append({"updateTableCellStyle":{"tableRange":tr_(0,0,nr,ncol),"tableCellStyle":{"paddingTop":pt(6),"paddingBottom":pt(6),"paddingLeft":pt(8),"paddingRight":pt(8),"contentAlignment":"MIDDLE","borderTop":CB,"borderBottom":CB,"borderLeft":CB,"borderRight":CB},"fields":"paddingTop,paddingBottom,paddingLeft,paddingRight,contentAlignment,borderTop,borderBottom,borderLeft,borderRight"}})
    R.append({"updateTableCellStyle":{"tableRange":tr_(0,0,1,ncol),"tableCellStyle":{"backgroundColor":rgb('#475469')},"fields":"backgroundColor"}})
    for ri in range(1,nr):
        R.append({"updateTableCellStyle":{"tableRange":tr_(ri,0,1,ncol),"tableCellStyle":{"backgroundColor":rgb('#FFFFFF' if ri%2==1 else '#F2F5FA')},"fields":"backgroundColor"}})
    ps0=rows[0]['tableCells'][0]['startIndex'];pe=rows[-1]['tableCells'][-1]['endIndex']
    R.append({"updateParagraphStyle":{"range":rng(ps0,pe),"paragraphStyle":{"alignment":"START","spaceAbove":pt(0),"spaceBelow":pt(0)},"fields":"alignment,spaceAbove,spaceBelow"}})
    R.append({"updateTextStyle":{"range":rng(ps0,pe-1),"textStyle":{"fontSize":pt(10),"bold":False,**FONT},"fields":"fontSize,bold,weightedFontFamily"}})
    for ri,row in enumerate(rows):
        for ci,cell in enumerate(row['tableCells']):
            cs,ce=cell['startIndex']+1,cell['endIndex']-1
            if ce<=cs: continue
            if ri==0: R.append({"updateTextStyle":{"range":rng(cs,ce),"textStyle":{"bold":True,"foregroundColor":rgb('#FFFFFF')},"fields":"bold,foregroundColor"}})
            elif ci==0:
                hasl=any(x.get('textRun',{}).get('textStyle',{}).get('link') for pp in cell['content'] for x in pp['paragraph']['elements'])
                R.append({"updateTextStyle":{"range":rng(cs,ce),"textStyle":{"bold":True,**({} if hasl else {"foregroundColor":rgb('#302E82')})},"fields":"bold"+("" if hasl else ",foregroundColor")}})
            if ri>0:
                for pp in cell['content']: brackets(pp['paragraph'])
print(len(R),c['revisionId'],file=sys.stderr)
json.dump({"rev":c['revisionId'],"reqs":R},open('fmt_out.json','w'))
