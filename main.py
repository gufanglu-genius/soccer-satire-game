#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔════════════════════════════════════════════════════════════════════╗
║    挑战你的极限！战胜蓝白  v2.1                                     ║
║    Challenge Your Limits! Defeat the Blue & White                  ║
║                                                                   ║
║    A satirical pixel-art football simulation game                  ║
║    Built with Pygame — Python 3.8+                                ║
║                                                                   ║
║    v2.1 — Attack/defense balance, floating text, shot→goal logic  ║
╚════════════════════════════════════════════════════════════════════╝
"""

import pygame, sys, random, math, os
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Tuple, Optional

# ═══════════════════════════════════════════════════════════════════
# INIT
# ═══════════════════════════════════════════════════════════════════
pygame.init()
W, H = 1280, 800
FPS = 60
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("挑战你的极限！战胜蓝白")
clock = pygame.time.Clock()
random.seed()

# ═══════════════════════════════════════════════════════════════════
# COLORS
# ═══════════════════════════════════════════════════════════════════
class C:
    BLACK=(0,0,0); WHITE=(255,255,255); DARK_BG=(12,12,32)
    PANEL_BG=(18,18,42); FIELD_GREEN=(68,148,0); DARK_GREEN=(34,120,15)
    LIGHT_GREEN=(144,238,144); GRASS1=(60,140,10); GRASS2=(76,156,0); SKY_BLUE=(135,206,235)
    ARG_BLUE=(108,172,228); GOLD=(255,215,0); RED=(220,20,60)
    DARK_RED=(160,10,30); ORANGE=(255,165,0); YELLOW=(255,248,0)
    GRAY=(128,128,128); DARK_GRAY=(48,48,48); LIGHT_GRAY=(180,180,180)
    NETHERLANDS_ORANGE=(255,115,0); PLAYER_RED=(240,60,60); PLAYER_BLUE=(60,60,240)
    PITCH_LINE=(255,255,255); GOAL_NET=(210,210,210); SKIN=(255,218,185)
    BROWN=(139,69,19); PURPLE=(128,0,128); BENCH_ROOF=(100,100,120)

# ═══════════════════════════════════════════════════════════════════
# FONTS
# ═══════════════════════════════════════════════════════════════════
def _find_font(size:int, bold:bool=False)->pygame.font.Font:
    paths=["/System/Library/Fonts/PingFang.ttc",
           "/System/Library/Fonts/STHeiti Medium.ttc",
           "/System/Library/Fonts/Hiragino Sans GB.ttc",
           "/Library/Fonts/Arial Unicode.ttf",
           "C:\\Windows\\Fonts\\msyh.ttc",
           "C:\\Windows\\Fonts\\simhei.ttf",
           "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"]
    for p in paths:
        if os.path.exists(p):
            try: return pygame.font.Font(p,size)
            except: continue
    return pygame.font.Font(None,size)

def F(s,b=False): return _find_font(s,b)

# ═══════════════════════════════════════════════════════════════════
# GAME STATE
# ═══════════════════════════════════════════════════════════════════
class State(Enum):
    TITLE=auto(); MODE_SELECT=auto(); DIFFICULTY=auto()
    TEAM_NAME=auto(); PITCH_PREVIEW=auto(); MATCH=auto()
    RESULT=auto(); PRESS=auto(); CREDITS=auto()

# ═══════════════════════════════════════════════════════════════════
# DIFFICULTY
# ═══════════════════════════════════════════════════════════════════
@dataclass
class Diff:
    name:str; stadium:str; desc:str; us:int; them:int; clr:Tuple
DIFFS=[Diff("简易","里斯本","Easy — Lisbon\n本方 8:2 开局",8,2,C.LIGHT_GREEN),
       Diff("中等","伯纳乌","Medium — Bernabeu\n本方 2:0 开局",2,0,C.YELLOW),
       Diff("困难","斯坦福桥","Hard — Stamford Bridge\n本方 1:1 开局",1,1,C.ORANGE),
       Diff("噩梦","安菲尔德","Nightmare — Anfield\n本方 0:3 落后开局",0,3,C.RED)]

# ═══════════════════════════════════════════════════════════════════
# EVENT TYPE & EVENT
# ═══════════════════════════════════════════════════════════════════
class EvType(Enum):
    USER_ATTACK=auto()   # Your team is shooting
    ARG_ATTACK=auto()    # Argentina is attacking

@dataclass
class Event:
    etype:EvType
    title:str; desc:str
    opt_a:str; opt_b:str
    res_a:str; res_b:str
    sa:Tuple[int,int]; sb:Tuple[int,int]  # (Δyou, Δargentina)
    ref:str; is_pen:bool=False; red_chance:float=0.0; is_dutch:bool=False

# ═══════════════════════════════════════════════════════════════════
# EVENT POOL — 4 user attacks + 5 argentina attacks = 9 picked randomly
# ═══════════════════════════════════════════════════════════════════

# ── USER ATTACK EVENTS (4) — Your team shoots! ──
USER_EVENTS = [
    Event(EvType.USER_ATTACK,
        title="⚡ 闪电反击！你的机会",
        desc="你队中场断球成功！前锋如离弦之箭冲向阿根廷禁区。\n阿根廷后防线措手不及——\n这是你队全场最好的射门机会！",
        opt_a="A. 直接爆射！大力出奇迹",
        opt_b="B. 冷静推射远角",
        res_a="你队前锋拔脚怒射！球如炮弹般飞向球门——\n门将扑救不及！球进了！！！\n\n…但VAR灯亮了。\n「射门前0.3秒，进攻方球员的\n  鼻毛超出了越位线0.5毫米。」\n\n进球取消。阿根廷球权。\n\n📜 参考：2026 阿根廷vs埃及 VAR回溯取消进球",
        res_b="你队前锋冷静推射远角！\n球划出一道优美的弧线——\n击中门柱内侧！弹入球门！！！\n\n全场寂静…VAR沉默了5秒…\n裁判指向中圈——进球有效！！！\n\n⚽ 你队终于攻破了阿根廷的球门！",
        sa=(0,0), sb=(1,0),
        ref="VAR超精细越位判罚 vs 合法进球"),

    Event(EvType.USER_ATTACK,
        title="🎯 禁区内混战·趁乱破门",
        desc="角球开出！禁区内一片混乱——\n球在你队前锋和阿根廷后卫之间来回弹跳。\n所有人都在抢——这是千载难逢的射门机会！",
        opt_a="A. 趁乱捅射！",
        opt_b="B. 控制住球再射",
        res_a="前锋伸出长腿——球被捅向了球门！\n门将视线被挡——球滚入网窝！！！\n\n阿根廷球员集体举手：「犯规！」\n裁判跑了过来…\n指向中圈——进球有效！！\n\n「没看到犯规」——裁判\n（实际上阿根廷球员在投诉自己被犯规）",
        res_b="你队球员试图控球——\n但阿根廷后卫一脚解围！\n球飞向了…裁判？\n\n裁判：「嗯？我怎么在这里？」\n阿根廷趁势发动反击。\n\n错失良机！",
        sa=(1,0), sb=(0,0),
        ref="禁区内混战的两种结局"),

    Event(EvType.USER_ATTACK,
        title="🏃 单刀赴会！直面门将",
        desc="你队发动致命直塞！前锋单刀直面阿根廷门将！\n门将弃门出击——\n这是改写比分的绝佳时刻！",
        opt_a="A. 挑射越过门将头顶",
        opt_b="B. 晃过门将推空门",
        res_a="前锋轻盈一挑——球划出美妙抛物线，\n越过门将伸展的指尖…\n坠入空门！！！\n\nGOOOOOOAL！！！\n裁判没有吹罚——全场震惊。\n\n⚽ 一记世界级的挑射破门！",
        res_b="前锋假动作晃过门将——\n面对空门推射！！！\n\n…但门将在你队球员身后拉了一把球衣。\n裁判：「这是正常的身体接触。」\n\n球缓缓滚向球门——\n被回追的阿根廷后卫在门线上解围！\n\n错失空门！裁判拒判点球。\n📜 参考：2022决赛 Otamendi犯规仅判点球无红牌\n  （但这次连点球都没有）",
        sa=(1,0), sb=(0,0),
        ref="单刀球的两种命运"),

    Event(EvType.USER_ATTACK,
        title="💥 禁区前沿任意球·致命区域",
        desc="你队在禁区弧顶获得任意球！\n这是贝克汉姆区域——距离完美，角度绝佳。\n人墙正在排列…全场屏息…",
        opt_a="A. 直接轰门！绕过人墙",
        opt_b="B. 战术任意球配合",
        res_a="你队任意球专家助跑…起脚！\n球绕过人墙——划出完美弧线——\n门将飞身扑救！！！\n\n球擦着横梁下沿钻入球门死角！！！\nGOOOOOOAL！！！\n\n裁判没有找到任何取消的理由。\n⚽ 一脚世界波！",
        res_b="战术任意球——短传配合！\n第二点球员迎球怒射！！！\n\n球飞向球门——但阿根廷球员\n在禁区内用手臂挡出了射门！\n\n裁判：「手臂紧贴身体，无意手球。」\n你队获得角球——角球开出，被解围。\n\n📜 参考：阿根廷多场比赛中的争议手球判罚",
        sa=(1,0), sb=(0,0),
        ref="任意球攻防 — 争议手球不判"),
]

# ── ARGENTINA ATTACK EVENTS (5) — You defend ──
ARG_EVENTS = [
    Event(EvType.ARG_ATTACK,
        title="⚡ 阿根廷反击·梅西带球",
        desc="阿根廷发动快速反击！梅西在中场拿球，\n开始了他标志性的盘带——连过两人！\n你的防线正在后退…",
        opt_a="A. 包夹防守，双人盯防梅西",
        opt_b="B. 造越位陷阱",
        res_a="你队两人上前包夹！梅西被逼到了边线——\n他传中了！阿根廷前锋头球攻门！！！\n\n球被门将奋勇扑出！\n…但裁判吹哨了。\n「防守方在盯防梅西时进行了眼神接触，\n  构成精神侵略——点球。」\n\n梅西站上点球点…深呼吸…\n\n📜 参考：2022多场比赛中裁判被指过度保护梅西",
        res_b="你队防线整齐上提——越位！\n边裁举旗了！\n\n…但裁判没有理会。\n「进攻方没有从不越位位置获利。」\n\n阿根廷传中——后点包抄——\n头球攻门！！！球进了。\n\nVAR没有介入。\n📜 参考：2022决赛 阿根廷多次越位争议",
        sa=(0,0), sb=(0,1),
        ref="梅西被过度保护+越位争议",
        is_pen=True),

    Event(EvType.ARG_ATTACK,
        title="🌪 边路传中·禁区危机",
        desc="阿根廷边锋下底传中！球画出一道弧线飞入禁区…\n你队后卫和阿根廷前锋同时起跳争顶！\n禁区里挤满了人——",
        opt_a="A. 头球解围！",
        opt_b="B. 卡住身位，让门将出击",
        res_a="你队后卫高高跃起——将球顶出禁区！\n但阿根廷球员应声倒地，\n抱着头在草地上翻滚…\n\n裁判：「防守方在争顶过程中\n  头部过于坚硬，构成危险防守。」\n黄牌+点球！\n\n梅西主罚…",
        res_b="你队后卫卡住身位——但阿根廷边锋抢先一步！\n一记低平球横扫门前——\n后点阿根廷前锋拍马赶到——\n推射空门！！！球进了！！！\n\nGOAL！阿根廷从运动战中得分！\n你队后卫举手示意越位——\n边裁的旗没有举起来。\n\n📜 参考：阿根廷运动战进球+越位争议",
        sa=(0,0), sb=(0,1),
        ref="阿根廷禁区倒地获点球争议（A=点球喜剧 B=运动战进球）",
        is_pen=True),

    Event(EvType.ARG_ATTACK,
        title="🎯 阿根廷任意球·危险位置",
        desc="阿根廷在禁区前沿获得任意球。\n梅西站在球前——这个距离是他的射程。\n人墙排了6个人——但梅西的表情很专注…",
        opt_a="A. 排7人人墙，封死角度",
        opt_b="B. 让人墙起跳干扰",
        res_a="你队排了7人人墙——梅西看了看，\n助跑…起脚！\n\n球打在了人墙上！！！\n…但裁判吹哨了。\n「人墙在梅西射门时进行了\n  战术性呼吸——点球。」\n\n梅西再次站上点球点…\n\n📜 参考：阿根廷多场获争议任意球/点球判罚",
        res_b="人墙在梅西触球瞬间起跳！\n球从人墙下方钻过——直奔球门下角！\n\n门将侧身扑救————扑空了！！！\n球钻入网窝死角！！！\n\n梅西任意球直接破门！！！\n裁判指向中圈——进球有效。\n\n（这是梅西本场唯一不需要\n  裁判帮助的进球）\n📜 参考：梅西任意球确实有实力",
        sa=(0,0), sb=(0,1),
        ref="梅西任意球+争议改判点球（A=点球喜剧 B=梅西直接破门）",
        is_pen=True),

    Event(EvType.ARG_ATTACK,
        title="🟧 橙衣军团的抵抗·荷兰时刻",
        desc="阿根廷球员一脚「解围」——\n球精准地飞向对方替补席！\n水瓶和战术板四散飞溅。\n你队替补球员全体起立！\n\n🟧 荷兰专属事件",
        opt_a="A. 保持冷静，继续比赛",
        opt_b="B. 冲上去讨说法！",
        res_a="你队球员强忍怒火。裁判：「正常传球失误。」\n但阿根廷球员故意从你队替补席前\n跑过，做出了挑衅手势。\n\n你队球员咬牙坚持。\n\n📜 参考：2022 阿根廷vs荷兰\nParedes踢球射向荷兰替补席\nVan Dijk冲撞Paredes引发群殴",
        res_b="你队球员冲向阿根廷替补席理论！\n双方球员扭打在一起！\n裁判疯狂出牌——\n\n你队：2张黄牌。阿根廷：0张。\n「是你们先动手的」——裁判。\n\n趁着你队球员还在争论，\n阿根廷快发任意球——传中——头球破门！\n\n📜 参考：2022 阿根廷vs荷兰 18黄1红\n阿根廷球员踢替补席未受重罚",
        sa=(0,0), sb=(0,1),
        ref="2022 阿根廷vs荷兰 Paredes踢替补席+群殴",
        is_dutch=True, red_chance=0.3),

    Event(EvType.ARG_ATTACK,
        title="⏰ 最后时刻·全线压上",
        desc="比赛进入最后关头！阿根廷全线压上进攻。\n你方禁区前风声鹤唳——\n阿根廷连续三脚射门被挡出！\n球又回到了阿根廷脚下…",
        opt_a="A. 全员退守，誓死捍卫",
        opt_b="B. 留下前锋反击",
        res_a="你队十人全部退守禁区！\n阿根廷在禁区外连续传递——\n第24脚传球后，一名阿根廷球员\n在禁区内倒地。\n\n裁判——指向了点球点！！！\n「防守方站得太密集，\n  阻碍了进攻方的移动空间。」\n\n梅西走向点球点——全场屏息…\n\n📜 参考：阿根廷末段频繁获点球",
        res_b="你队留下一名前锋在前场——\n阿根廷全线压上！传中！！！\n\n球被你队后卫顶出——正好落到\n你队前锋脚下！反击！！！\n\n…但裁判吹停了比赛。\n「反击速度过快，超越了人类极限，\n  涉嫌使用违禁科技。」\n\n阿根廷获得前场任意球——\n梅西传中——后点包抄——头球破门！\n\n📜 参考：阿根廷多场末段争议判罚",
        sa=(0,0), sb=(0,1),
        ref="末段争议判罚+反击被吹停",
        is_pen=True),
]

# ── EXTRA ARG EVENTS (for variety rotation) ──
ARG_EXTRAS = [
    Event(EvType.ARG_ATTACK,
        title="👑 上帝之手2.0",
        desc="阿根廷前锋在禁区内争顶——\n他用手臂将球拍进了球门！\n慢镜头清晰显示——这是手球。\n裁判正在等待VAR…",
        opt_a="A. 向裁判展示手球动作",
        opt_b="B. 等待VAR裁决",
        res_a="裁判：「在阿根廷，我们称之为\n  马拉多纳文化遗产保护条例。」\n进球有效！！！\n\n你队因「不尊重足球文化遗产」被警告。\n\n📜 参考：1986 马拉多纳「上帝之手」\n阿根廷人至今引以为豪",
        res_b="VAR用了整整3分钟审查——\n结论：「手臂处于自然位置。」\n（自然位置=高举过头顶）\n\n进球有效。阿根廷球员集体做出\n马拉多纳式的挥拳庆祝。\n\n📜 参考：1986上帝之手+近年争议手球",
        sa=(0,1), sb=(0,1),
        ref="1986 马拉多纳上帝之手"),

    Event(EvType.ARG_ATTACK,
        title="🟧 裁判的扑克牌·Lahoz降临",
        desc="场上气氛骤然紧张——裁判开始\n从他的口袋里疯狂掏牌！\n黄牌像雪花一样飞舞——\n双方球员都在围着他理论。\n\n🟧 荷兰专属",
        opt_a="A. 保持克制，远离冲突",
        opt_b="B. 加入「讨论」",
        res_a="你队球员明智地避开了混乱——\n阿根廷球员趁机在禁区前沿\n完成了一脚冷射！\n球击中横梁弹出！\n\n逃过一劫！裁判没有表示。\n📜 参考：2022阿根廷vs荷兰 18黄1红\n裁判Lahoz赛后即被FIFA遣送回国",
        res_b="你队球员围上去理论——\n裁判看到你队球员——直接红牌！\n「你队球衣颜色干扰了判罚尺度。」\n\n阿根廷利用人数优势破门得分！\n\n📜 参考：2022 Lahoz创纪录出牌 18黄1红",
        sa=(0,0), sb=(0,1),
        ref="2022 阿根廷vs荷兰 Lahoz 18黄1红",
        is_dutch=True, red_chance=0.0),

    Event(EvType.ARG_ATTACK,
        title="🗣 「你在看什么？傻瓜！」",
        desc="比赛暂停时，梅西突然走向你队替补席，\n对着某人大声咆哮！\n唇语专家紧急解读中…\n\n🟧 荷兰专属",
        opt_a="A. 默默承受球王的怒火",
        opt_b="B. 「你有什么资格吼我们？！」",
        res_a="梅西吼完转身离去。你队球员面面相觑。\n这句名言后来被印在T恤和马克杯上：\n「¿Qué mirás, bobo?」\n\n你队保持了冷静——比赛继续。\n📜 参考：2022 Messi赛后怒怼Weghorst\n成为全球meme",
        res_b="你队球员回嘴！梅西大怒——\n裁判跑来给了你队一张黄牌：\n「对球王不敬。」\n\n趁你队心态失衡，阿根廷快速开球——\n边路突破传中——头球破门！\n\n📜 参考：Messi经典怒吼 名言被印成商品热卖",
        sa=(0,0), sb=(0,1),
        ref="2022 Messi 'Que miras bobo' 对Weghorst",
        is_dutch=True),
]

def pick_events(mode:str)->List[Event]:
    """Pick 4 user-attack + 5 argentina-attack events, shuffle order."""
    # Pick from pools
    user_pool = list(USER_EVENTS)
    arg_pool = list(ARG_EVENTS) + list(ARG_EXTRAS)
    random.shuffle(user_pool)
    random.shuffle(arg_pool)

    selected_user = user_pool[:4]
    selected_arg = arg_pool[:5]

    # Create ordered list: interleave but start with Argentina attack
    # Pattern: ARG, USER, ARG, USER, ARG, USER, ARG, USER, ARG
    result = []
    for i in range(5):
        result.append(selected_arg[i])
        if i < 4:
            result.append(selected_user[i])

    return result


# ═══════════════════════════════════════════════════════════════════
# FLOATING TEXT ANIMATION
# ═══════════════════════════════════════════════════════════════════
@dataclass
class FloatText:
    text:str; x:float; y:float
    life:float; max_life:float; color:Tuple; font_size:int

    @property
    def alive(self)->bool: return self.life > 0
    @property
    def alpha(self)->int: return int(255 * min(1.0, self.life / (self.max_life * 0.5)))

    def update(self, dt:float):
        self.life -= dt

    def draw(self, surf):
        font = _find_font(self.font_size, True)
        alpha = self.alpha
        # Simple dark shadow behind text
        s = font.render(self.text, True, (20, 20, 20))
        s.set_alpha(alpha)
        r = s.get_rect(center=(int(self.x), int(self.y)))
        surf.blit(s, (r.x + 1, r.y + 1))
        # Main text
        s = font.render(self.text, True, self.color)
        s.set_alpha(alpha)
        r = s.get_rect(center=(int(self.x), int(self.y)))
        surf.blit(s, r)


# ═══════════════════════════════════════════════════════════════════
# MATCH ENGINE
# ═══════════════════════════════════════════════════════════════════
class MatchEngine:
    def __init__(self, mode:str, difficulty:Optional[int], team_name:str):
        self.mode=mode; self.difficulty=difficulty; self.team_name=team_name
        self.your_score=0; self.argentina_score=0
        self.penalties_missed=0; self.your_reds=0
        self.shot_bench_used=False; self.log:List[str]=[]

        if mode=="opposition" and difficulty is not None:
            d=DIFFS[difficulty]
            self.your_score=d.us; self.argentina_score=d.them
            self.events=pick_events("opposition")
        elif mode=="argentina":
            self.your_score=0; self.argentina_score=0
            self.events=pick_events("argentina")
        self.event_idx=0
        self.last_result=""
        self.just_scored_user=False
        self.just_scored_arg=False

    @property
    def current_event(self)->Optional[Event]:
        if self.event_idx<len(self.events): return self.events[self.event_idx]
        return None

    @property
    def is_over(self)->bool: return self.event_idx>=len(self.events)

    @property
    def minute(self)->int:
        return 10+self.event_idx*10

    def process(self, choice:str, is_arg:bool=False)->str:
        ev=self.current_event
        if not ev: return "比赛结束！"

        result=""; dy,da=0,0
        self.just_scored_user=False; self.just_scored_arg=False

        if choice=="A": result=ev.res_a; dy,da=ev.sa
        elif choice=="B": result=ev.res_b; dy,da=ev.sb
        elif choice=="C" and is_arg: result=self._do_bench_shot(); dy,da=1,0

        # ── Argentina mode fix: swap score direction ──
        # In Argentina mode: your_score=Argentina, argentina_score=opponent
        # Event tuples designed for opposition mode (dy=you, da=Argentina)
        # ARG_ATTACK: "Argentina scores"→da=1, but in ARG mode that means Argentina=you scores→dy=1
        # Only swap event tuples (A/B choices), NOT option C (already correct dy=1,da=0)
        if is_arg and ev.etype == EvType.ARG_ATTACK and choice != "C":
            dy, da = da, dy

        old_you=self.your_score; old_arg=self.argentina_score
        self.your_score+=dy; self.argentina_score+=da

        # Track if user scored
        if self.your_score>old_you: self.just_scored_user=True
        if self.argentina_score>old_arg: self.just_scored_arg=True

        # Penalty miss detection
        if ev.is_pen:
            self.penalties_missed+=1

        # Red card
        if random.random()<ev.red_chance:
            self.your_reds+=1
            result+=f"\n\n🔴 {self.team_name}球员被红牌罚下！"

        self.log.append(f"[{self.minute}'] {ev.title} → {choice}")
        self.last_result=result
        self.event_idx+=1
        return result

    def _do_bench_shot(self)->str:
        self.shot_bench_used=True
        r=random.choice([
            "德保罗一脚爆射飞向对方替补席！\n水瓶和毛巾漫天飞舞！\n裁判：「正常的传球失误，没有恶意。」",
            "恩佐在边线「解围」——球精准击中\n对方教练的战术板！裁判示意比赛继续。",
            "阿尔瓦雷斯大力射门！球偏离球门，\n直接击中对方替补前锋的面门！\n裁判：「意外事件，不予处罚。」",
            "梅西亲自操刀——一记「精准传球」\n击中对方替补席最大声的球员。\n裁判鼓掌：「这就是球王的视野！」",
        ])
        if random.random()<0.4:
            r+="\n\n🔴 对方球员因激烈抗议，被红牌罚下！"
        else:
            r+="\n\n对方球员敢怒不敢言。"
        return r

    def penalty_miss_text(self)->str:
        msgs=[
            "😱 球王又罚丢了点球！",
            "💀 点球射向了安第斯山脉！",
            "🤯 飞向了拉普拉塔河！",
            "😤 球击中了角旗杆顶端！",
            "🥶 12码…屏息…射偏了！",
            "💩 梅西点球魔咒继续！",
            "🫠 飞向观众席第三排！",
            "🙈 射向了月球引力范围外！",
            "🤪 球踢到了自己脸上！",
        ]
        return random.choice(msgs)

    def final_score(self)->Tuple[int,int]:
        return (self.your_score, self.argentina_score)


# ═══════════════════════════════════════════════════════════════════
# PIXEL RENDERER
# ═══════════════════════════════════════════════════════════════════
class Pix:
    @staticmethod
    def text(surf,text,x,y,font,color,center=False,shadow=True):
        if shadow:
            s=font.render(text,True,C.DARK_GRAY)
            r=s.get_rect(center=(x+2,y+2)) if center else None
            surf.blit(s,r if center else (x+2,y+2))
        s=font.render(text,True,color)
        r=s.get_rect(center=(x,y)) if center else None
        surf.blit(s,r if center else (x,y))

    @staticmethod
    def btn(surf,rect,text,font,bg,fg=C.WHITE,hover=False):
        sr=rect.copy(); sr.x+=4; sr.y+=4
        pygame.draw.rect(surf,C.DARK_GRAY,sr); pygame.draw.rect(surf,C.BLACK,sr,2)
        b=tuple(min(255,c+35) for c in bg) if hover else bg
        pygame.draw.rect(surf,b,rect)
        bc=C.WHITE if hover else C.LIGHT_GRAY
        pygame.draw.rect(surf,bc,rect,3 if hover else 2)
        ir=rect.inflate(-6,-6)
        hl=tuple(min(255,c+50) for c in bg)
        pygame.draw.rect(surf,hl,ir,1)
        ts=font.render(text,True,fg)
        tr=ts.get_rect(center=rect.center)
        surf.blit(ts,tr)

    @staticmethod
    def panel(surf,rect,title="",border=C.GOLD):
        sr=rect.copy(); sr.x+=6; sr.y+=6
        pygame.draw.rect(surf,C.BLACK,sr); pygame.draw.rect(surf,C.DARK_GRAY,sr,2)
        pygame.draw.rect(surf,C.PANEL_BG,rect)
        pygame.draw.rect(surf,border,rect,3)
        if title:
            tb=pygame.Rect(rect.x,rect.y,rect.w,38)
            pygame.draw.rect(surf,border,tb)
            Pix.text(surf,title,rect.x+20,rect.y+6,F(26,True),C.BLACK,shadow=False)

    @staticmethod
    def draw_pitch(surf,your_score:int,arg_score:int,is_arg:bool=False):
        PTOP,PBOT=0,460; PLEFT,PRIGHT=30,W-30
        PW,PH=PRIGHT-PLEFT,PBOT-PTOP; CX,CY=PLEFT+PW//2,PTOP+PH//2

        # Sky + stands
        pygame.draw.rect(surf,C.SKY_BLUE,(0,0,W,PBOT))
        for i in range(0,W,24):
            sh=70+(i%48)*3
            pygame.draw.rect(surf,(sh,sh,sh),(i,0,24,50))
        pygame.draw.rect(surf,C.DARK_GRAY,(0,45,W,8))

        # Grass
        pygame.draw.rect(surf,C.FIELD_GREEN,(PLEFT,55,PW,PH-55))
        for sx in range(PLEFT,PRIGHT,60):
            alt=C.DARK_GREEN if (sx//60)%2==0 else C.GRASS1
            pygame.draw.rect(surf,alt,(sx,55,30,PH-55))
        pygame.draw.rect(surf,C.PITCH_LINE,(PLEFT,55,PW,PH-55),3)

        # Center
        pygame.draw.line(surf,C.PITCH_LINE,(CX,55),(CX,PBOT),3)
        pygame.draw.circle(surf,C.PITCH_LINE,(CX,CY),70,3)
        pygame.draw.circle(surf,C.PITCH_LINE,(CX,CY),4)

        # RIGHT GOAL (opponent)
        gl,gr=CY,PRIGHT-4
        gt,gb=gl-38,gl+38
        pygame.draw.rect(surf,C.PITCH_LINE,(gr,gt,5,76),3)
        for ny in range(gt,gb,7):
            for nx in range(gr+5,gr+22,7):
                pygame.draw.line(surf,C.GOAL_NET,(nx,ny),(nx+4,ny+4),1)

        # Opponent penalty spot: 1M from goal
        opx,opy=gr-22,gl
        pygame.draw.circle(surf,C.RED,(opx,opy),7)
        pygame.draw.circle(surf,C.PITCH_LINE,(opx,opy),7,2)
        for r in range(10,18,3):
            s2=pygame.Surface((r*2,r*2),pygame.SRCALPHA)
            pygame.draw.circle(s2,(255,215,0,40),(r,r),r)
            surf.blit(s2,(opx-r,opy-r))

        # Oversized penalty area
        ba=pygame.Rect(CX,60,PRIGHT-CX,PBOT-115)
        pygame.draw.rect(surf,(255,255,255,60),ba,2)

        # Tiny GK area
        gk=pygame.Rect(gr-55,gl-32,55,64)
        pygame.draw.rect(surf,C.YELLOW,gk,3)
        for sy in range(gk.top+4,gk.bottom,10):
            pygame.draw.line(surf,(255,255,0,80),(gk.left+4,sy),(gk.left+15,sy),3)

        # LEFT GOAL (Argentina)
        agl,agr=PLEFT-22,PLEFT+4
        agt,agb=gl-38,gl+38
        pygame.draw.rect(surf,C.PITCH_LINE,(agl,agt,22,76),3)
        for ny in range(agt,agb,7):
            for nx in range(agl,agl+16,7):
                pygame.draw.line(surf,C.GOAL_NET,(nx,ny),(nx+4,ny+4),1)
        aa=pygame.Rect(PLEFT,gl-110,190,220)
        pygame.draw.rect(surf,C.PITCH_LINE,aa,3)
        pygame.draw.circle(surf,C.PITCH_LINE,(PLEFT+140,gl),5)
        pygame.draw.circle(surf,C.PITCH_LINE,(PLEFT+140,gl),5,2)
        pygame.draw.rect(surf,C.PITCH_LINE,(PLEFT,gl-55,75,110),3)

        # Benches
        Pix._bench(surf,8,100,"阿根廷",C.ARG_BLUE)
        Pix._bench(surf,W-62,100,"替补席",C.PLAYER_RED)

        # Players
        Pix._player(surf,PLEFT+190,gl-28,C.ARG_BLUE,"10")
        Pix._player(surf,PLEFT+120,gl+40,C.ARG_BLUE,"9")
        Pix._player(surf,PLEFT+220,gl+50,C.ARG_BLUE,"7")
        Pix._player(surf,opx+60,gl,C.PLAYER_RED,"9")
        Pix._player(surf,opx+90,gl-50,C.PLAYER_RED,"11")

        # Referee
        rx,ry=CX,CY-40
        pygame.draw.rect(surf,C.BLACK,(rx-3,ry-6,6,12))
        pygame.draw.rect(surf,C.SKIN,(rx-2,ry-10,4,5))
        pygame.draw.rect(surf,C.YELLOW,(rx+4,ry-2,5,7))

        # Scoreboard — labels depend on mode
        sbw,sbh=360,50; sbx=CX-sbw//2
        sbg=pygame.Rect(sbx,2,sbw,sbh)
        pygame.draw.rect(surf,C.DARK_GRAY,sbg)
        pygame.draw.rect(surf,C.PITCH_LINE,sbg,3)
        if is_arg:
            Pix.text(surf,"阿根廷",sbx+50,sbg.centery-18,F(14),C.ARG_BLUE,center=True)
            Pix.text(surf,"对手",sbx+sbw-50,sbg.centery-18,F(14),C.RED,center=True)
        else:
            Pix.text(surf,"你队",sbx+50,sbg.centery-18,F(14),C.LIGHT_GRAY,center=True)
            Pix.text(surf,"阿根廷",sbx+sbw-50,sbg.centery-18,F(14),C.ARG_BLUE,center=True)
        Pix.text(surf,f"{your_score}  —  {arg_score}",CX,sbg.centery+5,F(36,True),C.WHITE,center=True)

        # Minute display
        min_label=F(18).render(f"⏱ 90'",True,C.LIGHT_GRAY)
        surf.blit(min_label,(CX-25,CY-90))

    @staticmethod
    def _bench(surf,x,y,label,color):
        bw,bh=50,100
        pygame.draw.rect(surf,C.BENCH_ROOF,(x-4,y-12,bw+8,14))
        pygame.draw.rect(surf,C.DARK_GRAY,(x-4,y-12,bw+8,14),2)
        pygame.draw.rect(surf,color,(x,y,bw,bh))
        pygame.draw.rect(surf,C.WHITE,(x,y,bw,bh),2)
        for i in range(4):
            px,py=x+8+i*12,y+bh-25
            pygame.draw.rect(surf,C.SKIN,(px,py-8,8,8))
            pygame.draw.rect(surf,color,(px,py,8,14))
        Pix.text(surf,label,x+bw//2,y+bh+14,F(14),C.WHITE,center=True)

    @staticmethod
    def _player(surf,x,y,color,num=""):
        pygame.draw.rect(surf,C.DARK_GRAY,(x-3,y+7,3,7))
        pygame.draw.rect(surf,C.DARK_GRAY,(x+1,y+7,3,7))
        pygame.draw.rect(surf,color,(x-5,y-7,10,15))
        pygame.draw.rect(surf,C.DARK_GRAY,(x-5,y-7,10,15),1)
        pygame.draw.rect(surf,C.SKIN,(x-4,y-13,8,8))
        if num:
            ns=F(10).render(num,True,C.WHITE)
            surf.blit(ns,(x-ns.get_width()//2,y-2))


# ═══════════════════════════════════════════════════════════════════
# PARTICLE
# ═══════════════════════════════════════════════════════════════════
class Particle:
    def __init__(self,x,y,color,vx,vy,life):
        self.x=x;self.y=y;self.color=color
        self.vx=vx;self.vy=vy;self.life=life;self.max_life=life
    def update(self):
        self.x+=self.vx;self.y+=self.vy;self.vy+=0.15;self.life-=1
    @property
    def alive(self)->bool: return self.life>0
    def draw(self,surf):
        sz=max(1,self.life//12)
        a=int(255*self.life/self.max_life)
        s=pygame.Surface((sz*2,sz*2),pygame.SRCALPHA)
        s.fill((*self.color,a)); surf.blit(s,(int(self.x),int(self.y)))


# ═══════════════════════════════════════════════════════════════════
# MAIN GAME
# ═══════════════════════════════════════════════════════════════════
class Game:
    def __init__(self):
        self.state=State.TITLE; self.next_state=State.TITLE
        self.running=True; self.clock_t=0.0
        self.trans_alpha=255; self.transitioning=True
        self.mode=""; self.difficulty=None; self.team_name=""
        self.cursor_on=True; self.cursor_timer=0.0; self.error_msg=""
        self.engine=None; self.show_result=False
        self.result_text=""; self.choice_made=False
        self.hover_opt=""; self.hover_diff=-1
        self.hover_ma=False; self.hover_mb=False
        self.particles:List[Particle]=[]
        self.floats:List[FloatText]=[]
        self.penalty_float_timer=0.0
        self.showing_penalty_float=False
        self.celebration_particles=False

    def _go(self,target:State):
        self.next_state=target; self.transitioning=True; self.trans_alpha=0

    def _reset(self): self.__init__()

    def _pop(self,x,y,n=15,color=C.GOLD):
        for _ in range(n):
            self.particles.append(Particle(x,y,color,
                random.uniform(-3,3),random.uniform(-5,1),random.randint(15,55)))

    def _spawn_penalty_float(self):
        """Show simple penalty-miss text in upper-mid screen."""
        if self.engine:
            txt = self.engine.penalty_miss_text()
            # Position: center of pitch area, upper portion
            self.floats.clear()  # Only one at a time
            self.floats.append(FloatText(
                txt, W // 2, 200, 2.2, 2.2, C.GOLD, 42))

    def _spawn_goal_celebration(self):
        """Spawn celebration particles."""
        for _ in range(50):
            self.particles.append(Particle(W//2,230,C.GOLD,
                random.uniform(-6,6),random.uniform(-10,2),random.randint(40,90)))

    def handle(self,event):
        if event.type==pygame.QUIT: self.running=False; return
        mx,my=pygame.mouse.get_pos()
        if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
            self._click(mx,my)
        if event.type==pygame.KEYDOWN: self._key(event)

    def _click(self,mx,my):
        self._pop(mx,my,10)
        if self.transitioning: return
        st=self.state

        if st==State.TITLE: self._go(State.MODE_SELECT)
        elif st==State.MODE_SELECT:
            ra=pygame.Rect(W//2-350,250,700,140)
            rb=pygame.Rect(W//2-350,440,700,140)
            if ra.collidepoint(mx,my): self.mode="opposition"; self._go(State.DIFFICULTY)
            elif rb.collidepoint(mx,my): self.mode="argentina"; self._go(State.PITCH_PREVIEW)
        elif st==State.DIFFICULTY:
            for i in range(len(DIFFS)):
                x=100+(i%2)*580; y=160+(i//2)*270
                if pygame.Rect(x,y,520,230).collidepoint(mx,my):
                    self.difficulty=i; self._go(State.TEAM_NAME)
        elif st==State.TEAM_NAME:
            if self.team_name:
                if pygame.Rect(W//2-150,480,300,70).collidepoint(mx,my):
                    self._start_match()
        elif st==State.PITCH_PREVIEW: self._start_match()
        elif st==State.MATCH: self._match_click(mx,my)
        elif st==State.RESULT: self._go(State.PRESS)
        elif st==State.PRESS: self._go(State.CREDITS)
        elif st==State.CREDITS: self._reset()

    def _match_click(self,mx,my):
        if not self.engine: return
        if self.engine.is_over:
            if self.show_result: self._go(State.RESULT)
            return
        if self.show_result:
            self.show_result=False; self.choice_made=False
            self.result_text=""
            self.showing_penalty_float=False
            self.penalty_float_timer=0.0
            if self.engine.is_over: self._go(State.RESULT)
            return

        is_arg=(self.mode=="argentina")
        if is_arg:
            rc=pygame.Rect(W//2-290,660,580,55)
            if rc.collidepoint(mx,my):
                self.result_text=self.engine.process("C",is_arg)
                self._on_choice_made()
                self._pop(rc.centerx,rc.centery,25,C.RED)
                return
        ra=pygame.Rect(80,725,520,55)
        rb=pygame.Rect(680,725,520,55)
        if ra.collidepoint(mx,my):
            self.result_text=self.engine.process("A",is_arg)
            self._on_choice_made()
        elif rb.collidepoint(mx,my):
            self.result_text=self.engine.process("B",is_arg)
            self._on_choice_made()

    def _on_choice_made(self):
        self.show_result=True; self.choice_made=True
        eng=self.engine
        if eng:
            # Check if this was a penalty event → spawn floating text
            ev=eng.events[eng.event_idx-1] if eng.event_idx>0 else None
            if ev and ev.is_pen:
                self.showing_penalty_float=True
                self.penalty_float_timer=0.0
                # Spawn penalty float immediately
                self._spawn_penalty_float()
            # Goal celebration
            if eng.just_scored_user:
                self._spawn_goal_celebration()

    def _key(self,event):
        if self.state==State.TEAM_NAME:
            if event.key==pygame.K_RETURN and self.team_name: self._start_match()
            elif event.key==pygame.K_BACKSPACE: self.team_name=self.team_name[:-1]; self.error_msg=""
            elif event.unicode and event.unicode.strip():
                ch=event.unicode
                if len(self.team_name)<6 and (ord(ch)>127 or ch.isascii()):
                    self.team_name+=ch; self.error_msg=""
                elif len(self.team_name)>=6: self.error_msg="最多6个字符！"

    def _start_match(self):
        if self.mode=="opposition":
            self.engine=MatchEngine("opposition",self.difficulty,self.team_name)
        else:
            self.engine=MatchEngine("argentina",None,"你的球队")
        self.show_result=False; self.result_text=""; self.choice_made=False
        self.floats.clear()
        self.showing_penalty_float=False
        self._go(State.MATCH)

    def update(self,dt):
        self.clock_t+=dt

        # Transition
        if self.transitioning:
            self.trans_alpha+=dt*550
            if self.trans_alpha>=255:
                self.trans_alpha=255; self.state=self.next_state; self.transitioning=False
        else:
            self.trans_alpha=max(0,self.trans_alpha-dt*550)

        # Cursor
        self.cursor_timer+=dt; self.cursor_on=(self.cursor_timer%0.7)<0.35

        # Particles
        for p in self.particles[:]:
            p.update()
            if not p.alive: self.particles.remove(p)

        # Floating text
        for f in self.floats[:]:
            f.update(dt)
            if not f.alive: self.floats.remove(f)

        # Hover
        mx,my=pygame.mouse.get_pos()
        self.hover_opt=""; self.hover_diff=-1; self.hover_ma=self.hover_mb=False

        if self.state==State.MODE_SELECT:
            self.hover_ma=pygame.Rect(W//2-350,250,700,140).collidepoint(mx,my)
            self.hover_mb=pygame.Rect(W//2-350,440,700,140).collidepoint(mx,my)
        elif self.state==State.DIFFICULTY:
            for i in range(len(DIFFS)):
                x=100+(i%2)*580; y=160+(i//2)*270
                if pygame.Rect(x,y,520,230).collidepoint(mx,my): self.hover_diff=i
        elif self.state==State.MATCH and self.engine and not self.show_result:
            if self.mode=="argentina":
                if pygame.Rect(W//2-290,660,580,55).collidepoint(mx,my): self.hover_opt="C"
            if pygame.Rect(80,725,520,55).collidepoint(mx,my): self.hover_opt="A"
            elif pygame.Rect(680,725,520,55).collidepoint(mx,my): self.hover_opt="B"

    def draw(self):
        s=screen; s.fill(C.DARK_BG); st=self.state

        if st==State.TITLE:
            s.fill(C.DARK_BG)
            for _ in range(60):
                pygame.draw.circle(s,(random.randint(80,255),)*3,
                    (random.randint(0,W),random.randint(0,H//2)),random.randint(1,3))
            Pix.text(s,"挑战你的极限！",W//2,140,F(68,True),C.WHITE,center=True)
            Pix.text(s,"战胜蓝白",W//2,230,F(48,True),C.GOLD,center=True)
            sc=1.0+math.sin(self.clock_t*2.5)*0.04
            f2=_find_font(int(100*sc),True)
            Pix.text(s,"借你吉言",W//2,420,f2,C.GOLD,center=True)
            a=int(128+math.sin(self.clock_t*1.8)*127)
            pt=F(24).render("— 点击屏幕开始游戏 —",True,(a,a,a))
            s.blit(pt,(W//2-pt.get_width()//2,580))
            Pix.text(s,"v2.1 | 像素讽刺工作室",W//2,H-30,F(16),C.DARK_GRAY,center=True)

        elif st==State.MODE_SELECT:
            s.fill(C.DARK_BG)
            Pix.text(s,"选择你的视角",W//2,80,F(48,True),C.WHITE,center=True)
            ra=pygame.Rect(W//2-350,250,700,140)
            Pix.btn(s,ra,"对抗视角",F(42,True),
                C.DARK_GREEN if not self.hover_ma else (70,200,70),C.WHITE,self.hover_ma)
            Pix.text(s,"你率领球队对抗阿根廷 —— 挑战不可能",W//2,400,F(20),C.LIGHT_GRAY,center=True)
            rb=pygame.Rect(W//2-350,440,700,140)
            Pix.btn(s,rb,"阿根廷视角",F(42,True),
                C.ARG_BLUE if not self.hover_mb else (140,200,250),C.WHITE,self.hover_mb)
            Pix.text(s,"化身阿根廷 —— 体验被裁判全方位宠爱的感觉",W//2,590,F(20),C.LIGHT_GRAY,center=True)

        elif st==State.DIFFICULTY:
            s.fill(C.DARK_BG)
            Pix.text(s,"选择难度",W//2,50,F(48,True),C.WHITE,center=True)
            for i,d in enumerate(DIFFS):
                x=100+(i%2)*580; y=160+(i//2)*270
                r=pygame.Rect(x,y,520,230)
                Pix.btn(s,r,d.name,F(42,True),d.clr,
                    C.BLACK if d.clr in(C.YELLOW,C.LIGHT_GREEN) else C.WHITE,
                    self.hover_diff==i)
                Pix.text(s,f"🏟 {d.stadium}",x+30,y+80,F(28),C.WHITE)
                Pix.text(s,d.desc,x+30,y+130,F(22),C.LIGHT_GRAY)

        elif st==State.TEAM_NAME:
            s.fill(C.DARK_BG)
            Pix.text(s,"为你的球队命名",W//2,150,F(48,True),C.GOLD,center=True)
            Pix.text(s,"（最多6个中文字符）",W//2,220,F(24),C.LIGHT_GRAY,center=True)
            ir=pygame.Rect(W//2-250,300,500,80)
            pygame.draw.rect(s,C.DARK_GRAY,(ir.x+4,ir.y+4,ir.w,ir.h))
            pygame.draw.rect(s,C.BLACK,ir); pygame.draw.rect(s,C.GOLD,ir,3)
            dn=self.team_name or ""
            if self.cursor_on and len(self.team_name)<6: dn+="▌"
            Pix.text(s,dn,W//2,ir.centery,F(42,True),C.WHITE,center=True)
            if self.error_msg: Pix.text(s,self.error_msg,W//2,400,F(22),C.RED,center=True)
            if self.team_name:
                Pix.btn(s,pygame.Rect(W//2-150,480,300,70),"确 认",F(40,True),C.GOLD,C.BLACK)
            Pix.text(s,f"{len(self.team_name)}/6",ir.right+10,ir.bottom-20,F(22),
                C.RED if len(self.team_name)>=6 else C.LIGHT_GRAY)

        elif st==State.PITCH_PREVIEW:
            Pix.draw_pitch(s,0,0,True)
            pr=pygame.Rect(40,475,W-80,300)
            Pix.panel(s,pr,"⚽ 阿根廷视角 — 规则说明",C.GOLD)
            rules=[
                "• 对方点球点距离球门仅 1 米（红色光晕）",
                "• 对方大禁区覆盖整个半场",
                "• 对方守门员离开小禁区（黄色）= 犯规",
                "• 对方在禁区内犯规 = 阿根廷点球（梅西100%罚丢）",
                "• 阿根廷球员可随时「爆射」对方替补席（选项C）",
                "• 爆射不受处罚，对方抗议有40%概率被红牌罚下",
                "— 点击任意位置 开始比赛 —",
            ]
            ty=pr.y+55
            for rl in rules:
                c=C.YELLOW if rl.startswith("—") else C.WHITE
                ls=F(20).render(rl,True,c); s.blit(ls,(pr.x+25,ty)); ty+=28

        elif st==State.MATCH:
            if not self.engine: return
            eng=self.engine
            is_arg=(self.mode=="argentina")
            Pix.draw_pitch(s,eng.your_score,eng.argentina_score,is_arg)

            # ── Draw floating texts (ON TOP of pitch!) ──
            for ft in self.floats:
                ft.draw(s)

            if eng.is_over:
                Pix.text(s,"比赛结束！点击查看结果 →",W//2,H//2,F(42,True),C.GOLD,center=True)
            elif self.show_result:
                ev=eng.events[eng.event_idx-1] if eng.event_idx>0 else None
                evtype_label=""
                if ev:
                    if ev.etype==EvType.USER_ATTACK: evtype_label="⚽ 你队进攻"
                    else: evtype_label="🔴 阿根廷进攻"
                title=f"第{eng.minute-10}分钟 · 结果  {evtype_label}"
                pr=pygame.Rect(40,475,W-80,250)
                Pix.panel(s,pr,title,C.GOLD)
                ty=pr.y+55
                for line in self.result_text.split('\n'):
                    if line.strip():
                        c=C.YELLOW if '📜' in line else C.WHITE
                        c=C.GOLD if '══' in line else c
                        c=(100,255,100) if ('GOOOOOOAL' in line or '⚽' in line) else c
                        ls=F(19).render(line,True,c); s.blit(ls,(pr.x+25,ty)); ty+=24
                    else: ty+=8
                br=pygame.Rect(W//2-120,740,240,45)
                Pix.btn(s,br,"继  续 →",F(28,True),C.GOLD,C.BLACK,True)
            else:
                ev=eng.current_event
                if not ev: return
                evtype_icon="⚽ 你队进攻！" if ev.etype==EvType.USER_ATTACK else "🔴 阿根廷攻势"
                pr=pygame.Rect(40,475,W-80,170)
                border=C.NETHERLANDS_ORANGE if ev.is_dutch else C.GOLD
                Pix.panel(s,pr,f"⏱ 第{eng.minute}分钟 · {evtype_icon} · {ev.title}",border)
                ty=pr.y+55
                for line in ev.desc.split('\n'):
                    if line.strip():
                        ls=F(20).render(line,True,C.WHITE); s.blit(ls,(pr.x+25,ty)); ty+=25
                    else: ty+=6
                if ev.is_dutch:
                    db=F(12).render("🟧 橙衣军团专属",True,C.NETHERLANDS_ORANGE)
                    s.blit(db,(pr.right-120,pr.y+10))
                # Attack/Defense indicator
                if ev.etype==EvType.USER_ATTACK:
                    atk_lbl=F(14).render("🎯 射门机会",True,C.LIGHT_GREEN)
                    s.blit(atk_lbl,(pr.right-90,pr.y+10))
                else:
                    def_lbl=F(14).render("🛡 防守时刻",True,C.RED)
                    s.blit(def_lbl,(pr.right-90,pr.y+10))

                if is_arg:
                    rc=pygame.Rect(W//2-290,660,580,55)
                    Pix.btn(s,rc,"C. 爆射替补席！💥",F(24,True),
                        C.DARK_RED if self.hover_opt!="C" else (210,40,40),
                        C.WHITE,self.hover_opt=="C")
                ra=pygame.Rect(80,725,520,55)
                Pix.btn(s,ra,ev.opt_a,F(22,True),
                    C.DARK_GREEN if self.hover_opt!="A" else (60,190,60),
                    C.WHITE,self.hover_opt=="A")
                rb=pygame.Rect(680,725,520,55)
                Pix.btn(s,rb,ev.opt_b,F(22,True),
                    C.DARK_GREEN if self.hover_opt!="B" else (60,190,60),
                    C.WHITE,self.hover_opt=="B")

        elif st==State.RESULT and self.engine:
            s.fill(C.DARK_BG); eng=self.engine
            ys,ags=eng.final_score()
            if ys>ags: rt,rc,sub="你赢了？！",C.GOLD,"这怎么可能？！裁判睡着了吗？！"
            elif ys==ags: rt,rc,sub="平局！",C.WHITE,"VAR正在审查终场哨声…"
            else: rt,rc,sub="阿根廷获胜！",C.ARG_BLUE,"一切尽在「规则」之中"
            Pix.text(s,rt,W//2,60,F(80,True),rc,center=True)
            Pix.text(s,sub,W//2,145,F(28),C.LIGHT_GRAY,center=True)
            Pix.text(s,f"{eng.team_name}  {ys} : {ags}  阿根廷",
                W//2,220,F(52,True),C.WHITE,center=True)
            dn=DIFFS[self.difficulty].stadium if self.difficulty is not None else "决赛"
            stats=[
                f"🏟 场地: {dn}",
                f"⚽ 你队射门机会: 4次 | 阿根廷攻势: 5次",
                f"🥅 阿根廷获点球: {eng.penalties_missed} 次",
                f"❌ 梅西罚丢点球: {eng.penalties_missed} 次（命中率 0%）",
                f"🟥 你队红牌: {eng.your_reds} 张",
                f"💥 阿根廷爆射替补席: {'是' if eng.shot_bench_used else '否'}",
            ]
            sy=300
            for stx in stats:
                Pix.text(s,stx,W//2,sy,F(24),C.LIGHT_GRAY,center=True); sy+=40
            Pix.text(s,"点击进入赛后发布会 →",W//2,700,F(24),C.GRAY,center=True)

        elif st==State.PRESS:
            s.fill(C.DARK_BG)
            Pix.text(s,"📺 赛后发布会 📺",W//2,30,F(48,True),C.GOLD,center=True)
            pr=pygame.Rect(W//2-350,80,700,550)
            Pix.panel(s,pr,"阿根廷队新闻发布会",C.GOLD)
            mx_mic=W//2
            pygame.draw.rect(s,C.DARK_GRAY,(mx_mic-5,120,10,40))
            pygame.draw.ellipse(s,C.GRAY,(mx_mic-14,100,28,22))
            quotes=[
                ("阿根廷球员在接受采访时表示：",C.LIGHT_GRAY,F(26)),
                ("",C.WHITE,F(22)),
                ("「对方完全控制了裁判！」",C.WHITE,F(28)),
                ("",C.WHITE,F(22)),
                ("「我们从未从比赛中获得任何利益。」",C.WHITE,F(28)),
                ("",C.WHITE,F(22)),
                ("「那些点球都是100%合理合法的。」",C.WHITE,F(28)),
                ("",C.WHITE,F(22)),
                ("「梅西从未罚丢过点球，那是草皮的问题。」",C.WHITE,F(28)),
                ("",C.WHITE,F(22)),
                ("「VAR？我们没有收到任何特殊照顾。」",C.WHITE,F(28)),
                ("",C.WHITE,F(22)),
                ("「如果裁判公正的话，我们应该获得",C.WHITE,F(28)),
                ("更多点球才对！」",C.WHITE,F(28)),
                ("",C.WHITE,F(22)),
                ("「对方门将的扑救是非法的——手太大了。」",C.WHITE,F(26)),
            ]
            ty=180
            for txt,clr,fn in quotes:
                if not txt: ty+=8; continue
                ls=fn.render(txt,True,clr)
                s.blit(ls,(W//2-ls.get_width()//2,ty)); ty+=fn.get_height()+6
            Pix.text(s,"点击查看制作者名单 →",W//2,680,F(24),C.GRAY,center=True)

        elif st==State.CREDITS:
            s.fill(C.DARK_BG)
            Pix.text(s,"免责声明 & 历史彩蛋",W//2,40,F(48,True),C.GOLD,center=True)
            credits=[
                "本游戏纯属虚构，如有雷同，实属巧合。",
                "所有争议判罚引用均来自公开新闻报道。",
                "足球是圆的，裁判的眼睛也是「圆」的。",
                "",
                "📜 历史彩蛋（现实比游戏更魔幻）：",
                "• 1986 马拉多纳「上帝之手」",
                "• 1978 阿根廷军政府世界杯 & 荷兰拒领奖",
                "• 1998 博格坎普经典绝杀阿根廷",
                "• 2022 阿根廷vs荷兰 18黄1红 裁判Lahoz被遣送",
                "• 2022 Messi「¿Qué mirás, bobo?」怒怼Weghorst",
                "• 2022 决赛 Di Maria造点 & Otamendi逃红牌",
                "• 2022 Emi Martinez金手套争议庆祝",
                "• 2026 阿根廷vs埃及 VAR回溯90米+萨拉赫争议",
                "• 2026 巴西名宿济科怒喷「裁判操纵比赛」",
                "• 梅西世界杯点球——永远无法打破的诅咒",
                "",
                "🏆 挑战你的极限！战胜蓝白 🏆",
                "© 2026 一位被二分归谬法划归葡萄牙的荷兰球迷",
            ]
            ty=90
            for cl in credits:
                if not cl: ty+=4; continue
                c=C.WHITE
                if "©" in cl or "🏆" in cl: c=C.GOLD
                elif cl.startswith("•"): c=C.LIGHT_GRAY
                elif "📜" in cl: c=C.YELLOW
                ls=F(19).render(cl,True,c); s.blit(ls,(W//2-ls.get_width()//2,ty)); ty+=26
            Pix.text(s,"点击任意位置 重新开始",W//2,760,F(26,True),C.GOLD,center=True)

        # ── PARTICLES ──
        for p in self.particles:
            p.draw(s)

        # ── TRANSITION ──
        if self.transitioning or self.trans_alpha>0:
            ov=pygame.Surface((W,H)); ov.set_alpha(int(self.trans_alpha))
            ov.fill(C.BLACK); s.blit(ov,(0,0))

        pygame.display.flip()

    def run(self):
        while self.running:
            dt=clock.tick(FPS)/1000.0
            for ev in pygame.event.get(): self.handle(ev)
            self.update(dt); self.draw()
        pygame.quit(); sys.exit()

if __name__=="__main__":
    print("""
    ╔══════════════════════════════════════════════════════════════════╗
    ║    挑战你的极限！战胜蓝白  v2.1                                   ║
    ║                                                                  ║
    ║    ✨ 攻防平衡 · 浮字动画 · 射门→进球逻辑                        ║
    ║    ⚽ 4次你队进攻 + 5次阿根廷攻势 = 9轮                           ║
    ║    💬 点球罚丢：巨大漂浮文字嘲讽                                  ║
    ╚══════════════════════════════════════════════════════════════════╝
    """)
    Game().run()
