# -*- coding: utf-8 -*-
"""Mekune Run & Learn: Run & Gun educativo con batallas por preguntas.

Mejoras incluidas:
- Colisión con suelo, muros, plataformas, bloques especiales y puertas.
- Mapas grandes de avance lateral.
- Puertas de cierre por nivel.
- Enemigos personalizados y jefes.
- Diálogos filosóficos entre Mekune y enemigos.
- Batalla con Mekune frente al enemigo.
- Responder bien = golpe visual al enemigo.
- Responder mal = golpe visual a Mekune.
- Pantalla de enemigo derrotado con burbuja de diálogo.
- Espacios para fondos, música y animación final por nivel.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path

import pygame

BASE_DIR = Path(__file__).resolve().parent.parent
RECURSOS_DIR = BASE_DIR / "recursos"
DATOS_DIR = BASE_DIR / "datos"
RG_DIR = RECURSOS_DIR / "run_gun"
SPRITES_DIR = RG_DIR / "sprites"
ENEMIGOS_DIR = RG_DIR / "enemigos"
FONDOS_DIR = RG_DIR / "fondos"
TILES_DIR = RG_DIR / "tiles"
MUSICA_DIR = RG_DIR / "musica"
ANIMACIONES_FIN_DIR = RG_DIR / "animaciones_fin"
QUESTIONS_FILE = DATOS_DIR / "questions.json"
SAVE_FILE = DATOS_DIR / "run_gun_save.json"

ANCHO, ALTO, FPS = 1200, 720, 60
TILE = 48
COLUMNAS_MAPA, FILAS_MAPA = 150, 15
MUNDO_ANCHO = COLUMNAS_MAPA * TILE
MUNDO_ALTO = FILAS_MAPA * TILE
GRAVEDAD = 0.78
VEL = 5
SALTO = -15

BLANCO=(255,255,255); NEGRO=(18,15,22); FONDO=(33,23,56); MORADO=(143,34,255)
MORADO_OSCURO=(81,36,124); TARJETA=(100,56,151); TEXTO_SEC=(222,206,238)
AMARILLO=(242,194,48); VERDE=(3,200,121); ROJO=(234,81,105); AZUL=(40,101,246)
CAFE=(126,83,48); PIEDRA=(110,110,120)
SOLIDOS={"G","W","B","P","D"}

COMUNIDADES_20=[
("Villa del Carbón","Saludos","Fácil"),("Loma Alta","Saludos","Fácil"),("Pueblo Nuevo","Números","Fácil"),
("San Luis Taxhimay","Números","Medio"),("San Martín Cachihuapan","Animales","Medio"),("Llano de Zacapexco","Colores","Medio"),
("Loma Alta Taxhimay","Vocabulario general","Medio"),("Los Arana","Animales","Medio"),("San Luis Anáhuac","Saludos","Difícil"),
("La Esperanza","Colores","Difícil"),("El Ocotal","Animales","Difícil"),("La Cruz y Carrizal","Vocabulario general","Difícil"),
("Las Moras","Colores","Difícil"),("Monte de Peña","Vocabulario general","Difícil"),("La Capilla","Saludos","Difícil"),
("San Isidro del Bosque","Animales","Extremo"),("La Cruz del Arenal","Números","Extremo"),("El Cerrito","Colores","Extremo"),
("Los Barbechos","Vocabulario general","Extremo"),("San Lucas","Vocabulario general","Extremo")]

def cargar_json(ruta, inicial):
    if not ruta.exists():
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(inicial, ensure_ascii=False, indent=4), encoding="utf-8")
        return inicial
    try: return json.loads(ruta.read_text(encoding="utf-8"))
    except Exception: return inicial

def guardar_json(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=4), encoding="utf-8")

def _buscar_recurso_imagen(nombre):
    """Busca imágenes en carpetas nuevas y anteriores del proyecto."""
    nombre = Path(nombre).name
    rutas = [
        BASE_DIR / nombre,
        RECURSOS_DIR / nombre,
        RECURSOS_DIR / "iconos" / "png_64" / nombre,
        RECURSOS_DIR / "rpg" / "sprites" / nombre,
        RECURSOS_DIR / "rpg" / "enemigos" / nombre,
        RECURSOS_DIR / "rpg" / "tiles" / nombre,
        RECURSOS_DIR / "rpg" / "animales" / nombre,
        RECURSOS_DIR / "rpg" / "comida" / nombre,
        RECURSOS_DIR / "run_gun" / "sprites" / nombre,
        RECURSOS_DIR / "run_gun" / "enemigos" / nombre,
        RECURSOS_DIR / "run_gun" / "tiles" / nombre,
    ]
    for ruta in rutas:
        if ruta.exists():
            return ruta
    return None


def cargar_imagen(ruta: Path, size, color):
    """Carga imagen desde ruta nueva o desde los recursos antiguos."""
    ruta_real = ruta if ruta.exists() else _buscar_recurso_imagen(ruta.name)

    if ruta_real and ruta_real.exists():
        try:
            img = pygame.image.load(str(ruta_real)).convert_alpha()
            return pygame.transform.smoothscale(img, size)
        except Exception:
            pass

    surf = pygame.Surface(size, pygame.SRCALPHA)
    surf.fill(color)
    return surf

def texto(surf, cad, font, color, x, y, centro=False):
    """Dibuja texto sin romper la ventana.

    Corrección importante:
    antes se intentaba modificar rect.topleft con __setitem__,
    pero rect.topleft es una tupla y eso causaba error en tiempo de ejecución.
    Ese error dejaba la pantalla negra en Run & Gun.
    """
    r = font.render(str(cad), True, color)
    rect = r.get_rect()

    if centro:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    surf.blit(r, rect)
    return rect

def lineas(cad, font, ancho):
    palabras=str(cad).split(); out=[]; act=""
    for p in palabras:
        pr=(act+" "+p).strip()
        if font.size(pr)[0] <= ancho: act=pr
        else:
            if act: out.append(act)
            act=p
    if act: out.append(act)
    return out

def musica(ruta, vol=0.45):
    try:
        if ruta.exists():
            pygame.mixer.music.load(str(ruta)); pygame.mixer.music.set_volume(vol); pygame.mixer.music.play(-1)
    except Exception: pass

@dataclass
class Pregunta:
    id:str; pregunta:str; opciones:list[str]; correcta:str; explicacion:str; categoria:str; dificultad:str

class Jugador:
    def __init__(self,nombre):
        self.nombre=nombre; self.x=120.0; self.y=420.0; self.vx=0.0; self.vy=0.0; self.w=42; self.h=58
        self.dir=1; self.en_suelo=False; self.hp_max=120; self.hp=self.hp_max; self.energia_max=100; self.energia=40
        self.puntos=0; self.aciertos=0; self.errores=0; self.nivel_exp=1; self.xp=0
    @property
    def rect(self): return pygame.Rect(int(self.x),int(self.y),self.w,self.h)
    def ganar_xp(self,c):
        self.xp += c; self.puntos += c*5
        if self.xp >= self.nivel_exp*100:
            self.xp=0; self.nivel_exp+=1; self.hp_max+=12; self.hp=self.hp_max; self.energia_max+=8; self.energia=self.energia_max

class EnemigoPersonalizado:
    def __init__(self, idx, comunidad, categoria, dificultad, x, y, jefe=False):
        self.nivel_idx=idx; self.comunidad=comunidad; self.categoria=categoria; self.dificultad=dificultad
        self.x=float(x); self.y=float(y); self.w=78 if jefe else 50; self.h=86 if jefe else 60; self.jefe=jefe
        self.hp_max=(180+idx*12) if jefe else (75+idx*6); self.hp=self.hp_max; self.danio=(25+idx//2) if jefe else (12+idx//3)
        self.vivo=True; self.derrotado=False
        tipos=["Sombra del Olvido","Centinela del Silencio","Eco de la Duda","Guardián de la Puerta","Vigía de las Palabras","Bestia de la Memoria"]
        self.nombre=f"Jefe de {comunidad}" if jefe else f"{tipos[idx%len(tipos)]} de {comunidad}"
        self.textura=f"jefe_nivel_{idx+1:02d}.png" if jefe else f"enemigo_nivel_{idx+1:02d}.png"
        self.dialogo_intro=(f"Te dices protector de {comunidad}, Mekune... pero acaso sabes nombrar aquello que dices defender?")
        self.dialogo_pregunta=("Entonces responde con verdad: si tu lengua guarda memoria, demuestra que puedes reconocerla.")
        self.dialogo_derrota=("Me has derrotado esta vez, guardián... pero volveré cuando olviden su lengua.")
    @property
    def rect(self): return pygame.Rect(int(self.x),int(self.y),self.w,self.h)

class CajaPregunta:
    def __init__(self,x,y): self.rect=pygame.Rect(x,y,44,44); self.usada=False
class PuertaNivel:
    def __init__(self,x,y): self.rect=pygame.Rect(x,y,72,108); self.abierta=False; self.pregunta_resuelta=False

class MekuneRunGun:
    def __init__(self,nombre_jugador="Jugador"):
        pygame.init()
        try:
            pygame.mixer.init()
            self.audio_activo = True
        except Exception as error:
            print("Audio desactivado en Run & Gun:", error)
            self.audio_activo = False
        self.pantalla=pygame.display.set_mode((ANCHO,ALTO)); pygame.display.set_caption("Ñötho Digital - Mekune Run & Learn")
        self.reloj=pygame.time.Clock(); self.ejecutando=True
        self.fuente_titulo=pygame.font.SysFont("Arial",34,bold=True); self.fuente=pygame.font.SysFont("Arial",22,bold=True)
        self.fuente_mediana=pygame.font.SysFont("Arial",18,bold=True); self.fuente_chica=pygame.font.SysFont("Arial",14,bold=True); self.fuente_mini=pygame.font.SysFont("Arial",12,bold=True)
        self.jugador=Jugador(nombre_jugador); self.mision_actual=0; self.max_desbloqueado=0; self.completadas=set(); self.estado="mapa"
        self.mensaje="Selecciona una comunidad para comenzar."; self.mapa=[]; self.enemigos=[]; self.cajas=[]; self.puerta=None; self.camara_x=0
        self.enemigo_actual=None; self.pregunta_actual=None; self.preguntas_usadas=set(); self.caja_actual=None; self.rects_opciones=[]
        self.anim_golpe=0; self.anim_golpe_objetivo=""; self.burbuja_texto=""; self.fin_batalla_recurso=""
        self.questions=self.cargar_preguntas(); self.texturas={}; self.cargar_texturas(); self.cargar_guardado()
    def cargar_texturas(self):
        self.texturas["mekune"]=cargar_imagen(SPRITES_DIR/"mekune_run.png",(54,66),AMARILLO)
        self.texturas["tierra"]=cargar_imagen(TILES_DIR/"tierra.png",(TILE,TILE),CAFE); self.texturas["muro"]=cargar_imagen(TILES_DIR/"muro.png",(TILE,TILE),PIEDRA)
        self.texturas["bloque_especial"]=cargar_imagen(TILES_DIR/"bloque_especial.png",(TILE,TILE),MORADO); self.texturas["plataforma"]=cargar_imagen(TILES_DIR/"plataforma.png",(TILE,TILE),(90,80,110))
        self.texturas["caja"]=cargar_imagen(TILES_DIR/"caja_pregunta.png",(44,44),AMARILLO); self.texturas["puerta"]=cargar_imagen(TILES_DIR/"puerta.png",(72,108),(125,82,44)); self.texturas["puerta_abierta"]=cargar_imagen(TILES_DIR/"puerta_abierta.png",(72,108),VERDE)
    def cargar_fondo_nivel(self):
        ruta=FONDOS_DIR/f"nivel_{self.mision_actual+1:02d}.png"
        if ruta.exists():
            try: return pygame.transform.smoothscale(pygame.image.load(str(ruta)).convert(),(ANCHO,ALTO))
            except Exception: return None
        return None
    def cargar_fondo_batalla(self):
        ruta=FONDOS_DIR/f"batalla_nivel_{self.mision_actual+1:02d}.png"
        if ruta.exists():
            try: return pygame.transform.smoothscale(pygame.image.load(str(ruta)).convert(),(ANCHO,ALTO))
            except Exception: return None
        return None
    def cargar_preguntas(self):
        datos=cargar_json(QUESTIONS_FILE,{}) ; qs=[]
        for cat, lista in datos.items():
            for p in lista:
                qs.append(Pregunta(p.get("id",p.get("pregunta","")),p.get("pregunta",""),list(p.get("opciones",[])),p.get("correcta",""),p.get("explicacion",""),p.get("categoria",cat),p.get("dificultad","Fácil")))
        return qs
    def cargar_guardado(self):
        s=cargar_json(SAVE_FILE,{}).get(self.jugador.nombre)
        if not s: return
        self.max_desbloqueado=min(s.get("max_desbloqueado",0),len(COMUNIDADES_20)-1); self.completadas=set(s.get("completadas",[]))
        self.jugador.puntos=s.get("puntos",self.jugador.puntos); self.jugador.aciertos=s.get("aciertos",0); self.jugador.errores=s.get("errores",0)
        self.jugador.nivel_exp=s.get("nivel_exp",1); self.jugador.xp=s.get("xp",0)
    def guardar(self):
        save=cargar_json(SAVE_FILE,{})
        save[self.jugador.nombre]={"max_desbloqueado":self.max_desbloqueado,"completadas":sorted(self.completadas),"puntos":self.jugador.puntos,"aciertos":self.jugador.aciertos,"errores":self.jugador.errores,"nivel_exp":self.jugador.nivel_exp,"xp":self.jugador.xp}
        guardar_json(SAVE_FILE,save)
    def crear_mapa_grande(self,idx):
        filas=[[" " for _ in range(COLUMNAS_MAPA)] for _ in range(FILAS_MAPA)]
        for c in range(COLUMNAS_MAPA): filas[13][c]="G"; filas[14][c]="G"
        random.seed(idx+100)
        for c in range(15,COLUMNAS_MAPA-15,18):
            for h in range(random.choice([2,3,4])): filas[12-h][c]="W"
        for c in range(10,COLUMNAS_MAPA-20,14):
            y=random.choice([7,8,9,10])
            for k in range(random.choice([3,4,5])): filas[y][min(c+k,COLUMNAS_MAPA-1)]="P"
        for c in range(25,COLUMNAS_MAPA-20,22):
            y=random.choice([6,7,8]); filas[y][c]="B"; filas[y][c+1]="B"
        puerta_col=COLUMNAS_MAPA-5; filas[11][puerta_col]="D"; filas[12][puerta_col]="D"
        return ["".join(f) for f in filas]
    def tile_en(self,f,c):
        if f<0 or f>=FILAS_MAPA or c<0 or c>=COLUMNAS_MAPA: return "W"
        return self.mapa[f][c]
    def rects_solidos_cercanos(self,rect):
        rs=[]; ci=max(0,rect.left//TILE-2); cf=min(COLUMNAS_MAPA,rect.right//TILE+3); fi=max(0,rect.top//TILE-2); ff=min(FILAS_MAPA,rect.bottom//TILE+3)
        for f in range(fi,ff):
            for c in range(ci,cf):
                ch=self.tile_en(f,c)
                if ch in SOLIDOS:
                    if ch=="D" and self.puerta and self.puerta.abierta: continue
                    rs.append(pygame.Rect(c*TILE,f*TILE,TILE,TILE))
        return rs
    def iniciar_mision(self,idx):
        if idx>self.max_desbloqueado: self.mensaje="Comunidad bloqueada. Completa la anterior."; return
        self.mision_actual=idx; com,cat,dif=COMUNIDADES_20[idx]
        self.mapa=self.crear_mapa_grande(idx); self.jugador.x=120; self.jugador.y=500; self.jugador.hp=self.jugador.hp_max; self.camara_x=0; self.enemigos=[]; self.cajas=[]; self.preguntas_usadas=set()
        self.puerta=PuertaNivel((COLUMNAS_MAPA-5)*TILE,11*TILE)
        posiciones=[900,1450,2050,2700,3300,3900,4700,5400,6100]
        for i in range(min(5+idx//3,len(posiciones))): self.enemigos.append(EnemigoPersonalizado(idx,com,cat,dif,posiciones[i],13*TILE-58,False))
        self.enemigos.append(EnemigoPersonalizado(idx,com,cat,dif,(COLUMNAS_MAPA-13)*TILE,13*TILE-82,True))
        for x in [700,1750,2900,4200,5650]: self.cajas.append(CajaPregunta(x,13*TILE-48))
        self.estado="nivel"; self.mensaje=f"Has llegado a {com}. Avanza y enfrenta a sus guardianes."; musica(MUSICA_DIR/f"nivel_{idx+1:02d}.mp3",0.35)
    def completar_mision(self):
        self.completadas.add(self.mision_actual)
        if self.mision_actual>=self.max_desbloqueado: self.max_desbloqueado=min(self.mision_actual+1,len(COMUNIDADES_20)-1)
        self.guardar(); self.estado="victoria" if len(self.completadas)>=len(COMUNIDADES_20) else "mapa"; self.mensaje=f"Completaste {COMUNIDADES_20[self.mision_actual][0]}."
    def seleccionar_pregunta(self,cat=None,dif=None):
        if cat is None or dif is None: _,cat,dif=COMUNIDADES_20[self.mision_actual]
        cand=[p for p in self.questions if p.categoria==cat and p.dificultad==dif and p.id not in self.preguntas_usadas]
        if not cand: cand=[p for p in self.questions if p.categoria==cat and p.dificultad==dif]
        if not cand: return Pregunta("demo","¿Qué significa “dehe” en español?",["agua","casa","fuego","sol"],"agua","“dehe” significa agua.",cat,dif)
        p=random.choice(cand); self.preguntas_usadas.add(p.id); p.opciones=list(p.opciones); random.shuffle(p.opciones); return p
    def iniciar_batalla(self,e):
        if not e.vivo: return
        self.enemigo_actual=e; self.pregunta_actual=self.seleccionar_pregunta(e.categoria,e.dificultad); self.burbuja_texto=e.dialogo_intro; self.anim_golpe=0; self.anim_golpe_objetivo=""; self.estado="batalla"; musica(MUSICA_DIR/f"batalla_nivel_{self.mision_actual+1:02d}.mp3",0.45)
    def responder_batalla(self,op):
        e=self.enemigo_actual
        if not e or not self.pregunta_actual: return
        if op==self.pregunta_actual.correcta:
            self.jugador.aciertos+=1; self.jugador.puntos+=120; self.jugador.energia=min(self.jugador.energia_max,self.jugador.energia+16); dano=38+self.jugador.nivel_exp*4; e.hp-=dano; self.anim_golpe=22; self.anim_golpe_objetivo="enemigo"; self.burbuja_texto=f"Tu respuesta tuvo fuerza. La palabra correcta fue: {self.pregunta_actual.correcta}."
            if e.hp<=0:
                e.vivo=False; e.derrotado=True; self.jugador.ganar_xp(100 if e.jefe else 45); self.fin_batalla_recurso=f"fin_batalla_nivel_{self.mision_actual+1:02d}.png"; self.estado="enemigo_derrotado"; return
        else:
            self.jugador.errores+=1; self.jugador.hp-=e.danio; self.anim_golpe=22; self.anim_golpe_objetivo="mekune"; self.burbuja_texto=f"Si olvidas la palabra, también se debilita el camino. La respuesta correcta era: {self.pregunta_actual.correcta}."
            if self.jugador.hp<=0: self.estado="derrota"; self.guardar(); return
        self.pregunta_actual=self.seleccionar_pregunta(e.categoria,e.dificultad)
    def responder_caja(self,op,puerta=False):
        ok=op==self.pregunta_actual.correcta
        if ok:
            self.jugador.aciertos+=1; self.jugador.hp=min(self.jugador.hp_max,self.jugador.hp+25); self.jugador.energia=min(self.jugador.energia_max,self.jugador.energia+30); self.jugador.puntos+=100
            if puerta: self.puerta.pregunta_resuelta=True; self.puerta.abierta=True; self.mensaje="La puerta escuchó tu palabra y se abrió."
            else: self.mensaje="La caja reconoció tu conocimiento. Recuperaste fuerza."
        else:
            self.jugador.errores+=1; self.jugador.hp-=18 if puerta else 12; self.mensaje=f"Respuesta correcta: {self.pregunta_actual.correcta}"
        if self.caja_actual: self.caja_actual.usada=True
        self.guardar(); self.estado="nivel"
    def manejar_eventos(self):
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: self.guardar(); self.ejecutando=False
            elif ev.type==pygame.KEYDOWN:
                if ev.key==pygame.K_ESCAPE:
                    if self.estado == "mapa":
                        self.guardar()
                        self.ejecutando = False
                    elif self.estado in ("nivel","batalla","pregunta_caja","pregunta_puerta","enemigo_derrotado","derrota","victoria"):
                        self.estado = "mapa"
                    else:
                        self.guardar()
                        self.ejecutando = False
                if self.estado=="nivel":
                    if ev.key==pygame.K_m: self.estado="mapa"
                    if ev.key==pygame.K_e: self.interactuar()
                if self.estado in ("batalla","pregunta_caja","pregunta_puerta"):
                    if ev.key in (pygame.K_1,pygame.K_KP1): self.elegir(0)
                    elif ev.key in (pygame.K_2,pygame.K_KP2): self.elegir(1)
                    elif ev.key in (pygame.K_3,pygame.K_KP3): self.elegir(2)
                    elif ev.key in (pygame.K_4,pygame.K_KP4): self.elegir(3)
                if self.estado=="enemigo_derrotado" and ev.key in (pygame.K_RETURN,pygame.K_SPACE): self.estado="nivel"
                if self.estado=="victoria" and ev.key==pygame.K_RETURN: self.estado="mapa"
            elif ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
                if self.estado=="mapa": self.click_mapa(ev.pos)
                elif self.estado in ("batalla","pregunta_caja","pregunta_puerta"):
                    for i,r in enumerate(self.rects_opciones):
                        if r.collidepoint(ev.pos): self.elegir(i)
    def elegir(self,i):
        if not self.pregunta_actual or i>=len(self.pregunta_actual.opciones): return
        op=self.pregunta_actual.opciones[i]
        if self.estado=="batalla": self.responder_batalla(op)
        elif self.estado=="pregunta_caja": self.responder_caja(op,False)
        elif self.estado=="pregunta_puerta": self.responder_caja(op,True)
    def click_mapa(self,pos):
        for i in range(len(COMUNIDADES_20)):
            x=120+(i%5)*215; y=155+(i//5)*105
            if pygame.Rect(x-36,y-36,72,72).collidepoint(pos): self.iniciar_mision(i); return
    def interactuar(self):
        jr=self.jugador.rect
        for e in self.enemigos:
            if e.vivo and jr.colliderect(e.rect.inflate(70,50)): self.iniciar_batalla(e); return
        for c in self.cajas:
            if not c.usada and jr.colliderect(c.rect.inflate(60,60)): self.caja_actual=c; self.pregunta_actual=self.seleccionar_pregunta(); self.estado="pregunta_caja"; return
        if self.puerta and jr.colliderect(self.puerta.rect.inflate(70,70)):
            if any(e.vivo for e in self.enemigos): self.mensaje="La puerta no se abrirá mientras queden guardianes."; return
            if not self.puerta.pregunta_resuelta: self.pregunta_actual=self.seleccionar_pregunta(); self.estado="pregunta_puerta"; return
            if self.puerta.abierta: self.completar_mision()
    def actualizar(self):
        if self.estado=="nivel": self.actualizar_nivel()
        if self.anim_golpe>0: self.anim_golpe-=1
    def actualizar_nivel(self):
        keys=pygame.key.get_pressed(); self.jugador.vx=0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: self.jugador.vx=-VEL; self.jugador.dir=-1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: self.jugador.vx=VEL; self.jugador.dir=1
        if (keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE]) and self.jugador.en_suelo: self.jugador.vy=SALTO; self.jugador.en_suelo=False
        self.jugador.vy+=GRAVEDAD; self.mover_colision(self.jugador.vx,0); self.mover_colision(0,self.jugador.vy); self.jugador.x=max(0,min(self.jugador.x,MUNDO_ANCHO-self.jugador.w))
        if self.jugador.y>MUNDO_ALTO+200: self.jugador.hp-=20; self.jugador.x=120; self.jugador.y=420
        self.camara_x=max(0,min(int(self.jugador.x-ANCHO//2),MUNDO_ANCHO-ANCHO))
        for e in self.enemigos:
            if e.vivo and self.jugador.rect.colliderect(e.rect): self.iniciar_batalla(e); break
    def mover_colision(self,dx,dy):
        if dx:
            self.jugador.x+=dx; rect=self.jugador.rect
            for s in self.rects_solidos_cercanos(rect):
                if rect.colliderect(s): self.jugador.x=s.left-self.jugador.w if dx>0 else s.right; rect=self.jugador.rect
        if dy:
            self.jugador.y+=dy; rect=self.jugador.rect; self.jugador.en_suelo=False
            for s in self.rects_solidos_cercanos(rect):
                if rect.colliderect(s):
                    if dy>0: self.jugador.y=s.top-self.jugador.h; self.jugador.vy=0; self.jugador.en_suelo=True
                    else: self.jugador.y=s.bottom; self.jugador.vy=0
                    rect=self.jugador.rect
    def dibujar(self):
        if self.estado=="mapa": self.draw_mapa()
        elif self.estado=="nivel": self.draw_nivel()
        elif self.estado=="batalla": self.draw_batalla()
        elif self.estado in ("pregunta_caja","pregunta_puerta"): self.draw_nivel(); self.draw_panel_pregunta("Pregunta de la puerta" if self.estado=="pregunta_puerta" else "Pregunta de conocimiento")
        elif self.estado=="enemigo_derrotado": self.draw_derrotado()
        elif self.estado=="victoria": self.draw_victoria()
        elif self.estado=="derrota": self.draw_derrota()
        pygame.display.flip()
    def draw_mapa(self):
        self.pantalla.fill(FONDO); texto(self.pantalla,"Mekune Run & Learn",self.fuente_titulo,AMARILLO,ANCHO//2,45,True); texto(self.pantalla,"Comunidades: derrota guardianes, abre puertas y recupera la memoria de la lengua.",self.fuente_mediana,TEXTO_SEC,ANCHO//2,82,True)
        for i,(com,cat,dif) in enumerate(COMUNIDADES_20):
            x=120+(i%5)*215; y=155+(i//5)*105; des=i<=self.max_desbloqueado; comp=i in self.completadas; col=VERDE if comp else AMARILLO if des else (90,80,110)
            pygame.draw.circle(self.pantalla,col,(x,y),32); pygame.draw.circle(self.pantalla,MORADO,(x,y),32,3); texto(self.pantalla,str(i+1),self.fuente,NEGRO if des else BLANCO,x,y,True); texto(self.pantalla,com[:20],self.fuente_chica,BLANCO if des else TEXTO_SEC,x,y+42,True); texto(self.pantalla,dif,self.fuente_chica,TEXTO_SEC,x,y+62,True)
        panel=pygame.Rect(60,615,1080,78); pygame.draw.rect(self.pantalla,(36,25,55),panel,border_radius=16); pygame.draw.rect(self.pantalla,MORADO,panel,2,border_radius=16); texto(self.pantalla,self.mensaje,self.fuente_mediana,AMARILLO,85,632); texto(self.pantalla,"Clic en comunidad desbloqueada | ESC salir",self.fuente_chica,TEXTO_SEC,85,662); texto(self.pantalla,f"Puntos: {self.jugador.puntos} | Aciertos: {self.jugador.aciertos} | Errores: {self.jugador.errores}",self.fuente_chica,VERDE,760,650)
    def draw_fondo_nivel(self):
        f=self.cargar_fondo_nivel()
        if f: self.pantalla.blit(f,(0,0)); return
        self.pantalla.fill((26,52,70)); pygame.draw.rect(self.pantalla,(56,116,63),(0,330,ANCHO,ALTO-330))
        for i in range(-200,ANCHO+300,230):
            x=i-int(self.camara_x*0.15)%230; pygame.draw.polygon(self.pantalla,(45,77,68),[(x,335),(x+115,180),(x+240,335)]); pygame.draw.polygon(self.pantalla,(57,88,73),[(x+90,345),(x+205,210),(x+330,345)])
    def draw_nivel(self):
        self.draw_fondo_nivel(); self.draw_tiles()
        for c in self.cajas:
            if not c.usada:
                r=pygame.Rect(c.rect.x-self.camara_x,c.rect.y,c.rect.w,c.rect.h); self.pantalla.blit(self.texturas["caja"],r); pygame.draw.rect(self.pantalla,BLANCO,r,2); texto(self.pantalla,"?",self.fuente,NEGRO,r.centerx,r.centery,True)
        if self.puerta:
            pr=pygame.Rect(self.puerta.rect.x-self.camara_x,self.puerta.rect.y,self.puerta.rect.w,self.puerta.rect.h); self.pantalla.blit(self.texturas["puerta_abierta"] if self.puerta.abierta else self.texturas["puerta"],pr); pygame.draw.rect(self.pantalla,VERDE if self.puerta.abierta else AMARILLO,pr,3); texto(self.pantalla,"PUERTA",self.fuente_mini,BLANCO,pr.centerx,pr.top-18,True)
        for e in self.enemigos:
            if e.vivo:
                r=pygame.Rect(e.rect.x-self.camara_x,e.rect.y,e.rect.w,e.rect.h); img=cargar_imagen(ENEMIGOS_DIR/e.textura,(e.w,e.h),MORADO if e.jefe else ROJO); self.pantalla.blit(img,r); pygame.draw.rect(self.pantalla,MORADO if e.jefe else ROJO,r,2); pygame.draw.rect(self.pantalla,ROJO,(r.x,r.y-11,r.w,7)); pygame.draw.rect(self.pantalla,VERDE,(r.x,r.y-11,int(r.w*e.hp/e.hp_max),7))
        jr=pygame.Rect(self.jugador.rect.x-self.camara_x,self.jugador.rect.y,self.jugador.rect.w,self.jugador.rect.h); self.pantalla.blit(self.texturas["mekune"],(jr.x-6,jr.y-7)); pygame.draw.rect(self.pantalla,AMARILLO,jr,2); self.draw_hud()
    def draw_tiles(self):
        ci=max(0,self.camara_x//TILE-2); cf=min(COLUMNAS_MAPA,(self.camara_x+ANCHO)//TILE+3)
        for f,linea in enumerate(self.mapa):
            for c in range(ci,cf):
                ch=linea[c]
                if ch==" ": continue
                x=c*TILE-self.camara_x; y=f*TILE
                if ch=="G": self.pantalla.blit(self.texturas["tierra"],(x,y))
                elif ch=="W": self.pantalla.blit(self.texturas["muro"],(x,y))
                elif ch=="B": self.pantalla.blit(self.texturas["bloque_especial"],(x,y)); pygame.draw.rect(self.pantalla,AMARILLO,(x+8,y+8,32,32),2)
                elif ch=="P": self.pantalla.blit(self.texturas["plataforma"],(x,y))
    def draw_hud(self):
        com,cat,dif=COMUNIDADES_20[self.mision_actual]; panel=pygame.Rect(18,16,1164,100); pygame.draw.rect(self.pantalla,(36,25,55),panel,border_radius=14); pygame.draw.rect(self.pantalla,MORADO,panel,2,border_radius=14); texto(self.pantalla,com,self.fuente,BLANCO,36,28); texto(self.pantalla,f"Categoría: {cat} | Dificultad: {dif}",self.fuente_chica,TEXTO_SEC,36,58); texto(self.pantalla,"A/D mover | W saltar | E interactuar | M mapa | ESC salir",self.fuente_chica,AMARILLO,36,82); pygame.draw.rect(self.pantalla,ROJO,(810,32,250,16),border_radius=8); pygame.draw.rect(self.pantalla,VERDE,(810,32,int(250*max(0,self.jugador.hp)/self.jugador.hp_max),16),border_radius=8); texto(self.pantalla,f"HP {self.jugador.hp}/{self.jugador.hp_max}",self.fuente_chica,BLANCO,1070,28); texto(self.pantalla,f"Enemigos: {sum(1 for e in self.enemigos if e.vivo)} | Puntos: {self.jugador.puntos}",self.fuente_chica,BLANCO,810,60); texto(self.pantalla,self.mensaje,self.fuente_chica,TEXTO_SEC,810,84)
    def burbuja(self,x,y,w,h,cad):
        pygame.draw.rect(self.pantalla,BLANCO,(x,y,w,h),border_radius=18); pygame.draw.rect(self.pantalla,MORADO,(x,y,w,h),3,border_radius=18)
        for i,l in enumerate(lineas(cad,self.fuente_chica,w-40)): texto(self.pantalla,l,self.fuente_chica,NEGRO,x+20,y+16+i*20)
    def draw_batalla(self):
        f=self.cargar_fondo_batalla(); self.pantalla.blit(f,(0,0)) if f else self.pantalla.fill((30,22,55)); pygame.draw.rect(self.pantalla,(43,79,70),(0,365,ANCHO,355))
        e=self.enemigo_actual; mx=230; ex=880
        if self.anim_golpe>0 and self.anim_golpe_objetivo=="mekune": mx += (-1 if self.anim_golpe%4<2 else 1)*18
        if self.anim_golpe>0 and self.anim_golpe_objetivo=="enemigo": ex += (-1 if self.anim_golpe%4<2 else 1)*18
        self.pantalla.blit(cargar_imagen(SPRITES_DIR/"mekune_batalla.png",(170,210),AMARILLO),(mx,310)); self.pantalla.blit(cargar_imagen(ENEMIGOS_DIR/e.textura,(190 if e.jefe else 150,210 if e.jefe else 175),MORADO if e.jefe else ROJO),(ex,285 if e.jefe else 315))
        if self.anim_golpe>0: pygame.draw.circle(self.pantalla,AMARILLO if self.anim_golpe_objetivo=="enemigo" else ROJO,(ex+80 if self.anim_golpe_objetivo=="enemigo" else mx+70,385),45,5); texto(self.pantalla,"¡GOLPE!" if self.anim_golpe_objetivo=="enemigo" else "¡DAÑO!",self.fuente_titulo,AMARILLO if self.anim_golpe_objetivo=="enemigo" else ROJO,ex+80 if self.anim_golpe_objetivo=="enemigo" else mx+70,270,True)
        panel=pygame.Rect(55,28,1090,125); pygame.draw.rect(self.pantalla,(36,25,55),panel,border_radius=16); pygame.draw.rect(self.pantalla,MORADO,panel,2,border_radius=16); texto(self.pantalla,e.nombre,self.fuente_titulo,AMARILLO,80,42); texto(self.pantalla,e.dialogo_pregunta,self.fuente_chica,TEXTO_SEC,80,84); texto(self.pantalla,f"Comunidad: {e.comunidad} | Dificultad: {e.dificultad}",self.fuente_chica,BLANCO,80,112); pygame.draw.rect(self.pantalla,ROJO,(710,50,360,18),border_radius=8); pygame.draw.rect(self.pantalla,VERDE,(710,50,int(360*max(0,e.hp)/e.hp_max),18),border_radius=8); texto(self.pantalla,f"Enemigo {max(0,e.hp)}/{e.hp_max}",self.fuente_chica,BLANCO,715,74); pygame.draw.rect(self.pantalla,ROJO,(710,100,360,18),border_radius=8); pygame.draw.rect(self.pantalla,VERDE,(710,100,int(360*max(0,self.jugador.hp)/self.jugador.hp_max),18),border_radius=8); texto(self.pantalla,f"Mekune {max(0,self.jugador.hp)}/{self.jugador.hp_max}",self.fuente_chica,BLANCO,715,124)
        self.burbuja(105,170,990,90,self.burbuja_texto or e.dialogo_intro); pp=pygame.Rect(80,495,1040,190); pygame.draw.rect(self.pantalla,(45,30,70),pp,border_radius=18); pygame.draw.rect(self.pantalla,MORADO,pp,2,border_radius=18); y=510
        for l in lineas(self.pregunta_actual.pregunta,self.fuente_mediana,960): texto(self.pantalla,l,self.fuente_mediana,BLANCO,105,y); y+=25
        self.opciones(105,565)
    def draw_panel_pregunta(self,tit):
        ov=pygame.Surface((ANCHO,ALTO),pygame.SRCALPHA); ov.fill((0,0,0,145)); self.pantalla.blit(ov,(0,0)); panel=pygame.Rect(120,115,960,500); pygame.draw.rect(self.pantalla,TARJETA,panel,border_radius=18); pygame.draw.rect(self.pantalla,MORADO,panel,3,border_radius=18); texto(self.pantalla,tit,self.fuente_titulo,AMARILLO,ANCHO//2,150,True); y=205
        for l in lineas(self.pregunta_actual.pregunta,self.fuente,840): texto(self.pantalla,l,self.fuente,BLANCO,170,y); y+=34
        self.opciones(170,340)
    def opciones(self,x0,y0):
        self.rects_opciones=[]; mx,my=pygame.mouse.get_pos()
        for i,op in enumerate(self.pregunta_actual.opciones[:4]):
            x=x0+(i%2)*500; y=y0+(i//2)*56; r=pygame.Rect(x,y,455,46); self.rects_opciones.append(r); pygame.draw.rect(self.pantalla,MORADO if r.collidepoint(mx,my) else (70,45,105),r,border_radius=12); pygame.draw.rect(self.pantalla,BLANCO,r,2,border_radius=12); texto(self.pantalla,f"{i+1}) {op}",self.fuente_chica,BLANCO,x+14,y+14)
    def draw_derrotado(self):
        self.pantalla.fill((25,20,45)); ruta=ANIMACIONES_FIN_DIR/self.fin_batalla_recurso
        if ruta.exists():
            try: self.pantalla.blit(pygame.transform.smoothscale(pygame.image.load(str(ruta)).convert_alpha(),(ANCHO,ALTO)),(0,0))
            except Exception: pass
        else: pygame.draw.circle(self.pantalla,(60,42,90),(ANCHO//2,330),190); pygame.draw.circle(self.pantalla,MORADO,(ANCHO//2,330),190,5)
        e=self.enemigo_actual
        if e: self.pantalla.blit(cargar_imagen(ENEMIGOS_DIR/e.textura,(150,190),ROJO),(ANCHO//2-75,230)); pygame.draw.line(self.pantalla,ROJO,(ANCHO//2-95,420),(ANCHO//2+95,420),6); self.burbuja(170,70,860,120,e.dialogo_derrota)
        texto(self.pantalla,"Enemigo derrotado",self.fuente_titulo,AMARILLO,ANCHO//2,540,True); texto(self.pantalla,"ENTER o ESPACIO para continuar",self.fuente_mediana,TEXTO_SEC,ANCHO//2,590,True)
    def draw_victoria(self): self.pantalla.fill(FONDO); texto(self.pantalla,"¡Campaña completada!",self.fuente_titulo,AMARILLO,ANCHO//2,190,True); texto(self.pantalla,"Mekune defendió las comunidades mediante conocimiento y memoria.",self.fuente,BLANCO,ANCHO//2,250,True); texto(self.pantalla,f"Puntos: {self.jugador.puntos} | Aciertos: {self.jugador.aciertos} | Errores: {self.jugador.errores}",self.fuente,VERDE,ANCHO//2,315,True); texto(self.pantalla,"ENTER para volver al mapa | ESC para salir",self.fuente_mediana,TEXTO_SEC,ANCHO//2,390,True)
    def draw_derrota(self): self.pantalla.fill(FONDO); texto(self.pantalla,"Mekune fue derrotado",self.fuente_titulo,ROJO,ANCHO//2,210,True); texto(self.pantalla,"Vuelve al mapa y reintenta la comunidad.",self.fuente,BLANCO,ANCHO//2,270,True); texto(self.pantalla,"ESC para volver al mapa.",self.fuente_mediana,TEXTO_SEC,ANCHO//2,340,True)
    def pantalla_error(self, error):
        """Muestra error visible en la ventana para evitar pantalla negra."""
        import traceback
        detalle = traceback.format_exc()
        print(detalle)

        esperando = True
        while esperando:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    esperando = False
                    self.ejecutando = False
                elif ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
                    esperando = False
                    self.ejecutando = False

            self.pantalla.fill(FONDO)
            texto(self.pantalla, "Error en Run & Gun", self.fuente_titulo, ROJO, ANCHO // 2, 170, True)
            texto(self.pantalla, "No es tu computadora: el modo tuvo un error interno.", self.fuente_mediana, BLANCO, ANCHO // 2, 225, True)
            texto(self.pantalla, "Presiona ESC o cierra la ventana.", self.fuente_mediana, AMARILLO, ANCHO // 2, 270, True)

            lineas = str(error).split("\n")
            y = 335
            for linea in lineas[:8]:
                texto(self.pantalla, linea[:105], self.fuente_chica, TEXTO_SEC, 80, y)
                y += 22

            pygame.display.flip()
            self.reloj.tick(30)

    def ejecutar(self):
        """Bucle principal con protección para que no se quede en pantalla negra."""
        while self.ejecutando:
            try:
                self.reloj.tick(FPS)
                self.manejar_eventos()
                self.actualizar()
                self.dibujar()
            except Exception as error:
                self.pantalla_error(error)
                break

        try:
            pygame.display.quit()
        except Exception:
            pass

def lanzar_run_gun(nombre_jugador="Jugador"):
    MekuneRunGun(nombre_jugador).ejecutar()
if __name__=="__main__": lanzar_run_gun("Jugador")
