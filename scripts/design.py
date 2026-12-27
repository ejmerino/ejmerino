"""Generates the static SVG panels of the profile README."""
from html import escape
W,G,DIM,BG,CARD,LINE="#FFFFFF","#E3C36B","#9CA0B8","#0B0C14","#12131F","#2A2B40"
FONT="Inter,'Segoe UI',Helvetica,Arial,sans-serif"
MONO="'JetBrains Mono',Consolas,Menlo,monospace"

def t(x,y,s,size,fill=W,weight=400,extra="",font=FONT):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{escape(s)}</text>'

def svg(w,h,label,body,style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
            f'<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#F6E3A8"/><stop offset=".5" stop-color="#C9A84C"/><stop offset="1" stop-color="#A87C2A"/></linearGradient>'
            f'<radialGradient id="o"><stop offset="0" stop-color="#C9A84C" stop-opacity=".35"/><stop offset="1" stop-color="#C9A84C" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="v"><stop offset="0" stop-color="#4B46B5" stop-opacity=".35"/><stop offset="1" stop-color="#4B46B5" stop-opacity="0"/></radialGradient>'
            f'<pattern id="p" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#FFFFFF" stroke-opacity=".045"/></pattern>'
            f'<clipPath id="c"><rect width="{w}" height="{h}" rx="20"/></clipPath></defs>'
            f'<style>{style}</style><g clip-path="url(#c)">{body}</g>'
            f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="20" fill="none" stroke="{LINE}"/></svg>')

def hero():
    b=(f'<rect width="900" height="360" fill="{BG}"/><rect width="900" height="360" fill="url(#p)"/>'
       '<circle class="f" cx="780" cy="40" r="260" fill="url(#o)"/><circle class="s" cx="90" cy="350" r="240" fill="url(#v)"/>'
       +t(52,70,"SOFTWARE ENGINEER  /  QUITO, ECUADOR",17,G,600,'letter-spacing="3"',MONO)
       +t(48,168,"Josue Merino",88,W,800,'letter-spacing="-3"')
       +'<rect x="52" y="190" width="96" height="6" rx="3" fill="url(#g)"/>'
       +t(52,244,"I design and ship web and mobile products,",27,"#D9DBE8")
       +t(52,280,"from the database to the last pixel.",27,"#D9DBE8")
       +t(52,328,"Co-founder & CEO at Alboware",19,DIM,600))
    css=".f{animation:a 9s ease-in-out infinite alternate}.s{animation:a 11s ease-in-out infinite alternate-reverse}@keyframes a{to{transform:translate(-50px,30px)}}@media(prefers-reduced-motion:reduce){.f,.s{animation:none}}"
    return svg(900,360,"Josue Merino, Software Engineer. Co-founder and CEO at Alboware",b,css)

def stack():
    rows=[("Frontend",["TypeScript","React","Next.js","Angular","Tailwind CSS"]),("Mobile",["Flutter","Dart"]),
          ("Backend",["Python / Django","Java / Spring","NestJS","C# / .NET"]),("Data",["PostgreSQL","MySQL","MongoDB","Supabase","Firebase"]),
          ("Cloud & Ops",["Docker","Azure","Linux"])]
    b=f'<rect width="900" height="360" fill="{BG}"/><rect width="900" height="360" fill="url(#p)"/>'
    for i,(name,items) in enumerate(rows):
        y=30+i*64; x=220
        b+=t(36,y+27,name,19,G,700)
        for s in items:
            w=int(len(s)*9.6)+32
            b+=f'<rect x="{x}" y="{y}" width="{w}" height="42" rx="10" fill="{CARD}" stroke="{LINE}"/>'+t(x+w/2,y+27,s,17,W,500,'text-anchor="middle"')
            x+=w+10
    return svg(900,360,"Tech stack: "+"; ".join(f"{n}: {', '.join(i)}" for n,i in rows),b)

if __name__=="__main__":
    out={"hero":hero(),"stack":stack()}
    for n,s in out.items():
        with open(f"assets/{n}.svg","w",encoding="utf-8") as f: f.write(s)
