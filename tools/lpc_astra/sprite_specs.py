# 셀레네·보스 LPC 조합. L(z, 폴더, 정의json, 재질, 색, base, over={구간:(폴더, 애니메이션)})
from build_astra_sprites import L

BODY = 'body/body.json'
def body(kind='male', color='light'):
    return L(10, f'body/bodies/{kind}/', BODY, 'body', color)
def head(path, defn, color='light', z=100):
    return L(z, path, defn, 'body', color)
def longsword(z=140):
    return [L(z, 'weapon/sword/longsword/', 'weapons/sword/weapon_sword_longsword.json', over={'atk': ('weapon/sword/longsword/', 'attack_slash')}),
            L(9, 'weapon/sword/longsword/universal_behind/', None, over={'atk': ('weapon/sword/longsword/attack_slash/', 'behind')})]
def mace():
    return [L(140, 'weapon/blunt/mace/', 'weapons/blunt/weapon_blunt_mace.json', over={'atk': ('weapon/blunt/mace/', 'attack_slash')}),
            L(9, 'weapon/blunt/mace/universal_behind/', None, over={'atk': ('weapon/blunt/mace/attack_slash/', 'behind')})]
def glowsword(color):
    return [L(140, 'weapon/sword/glowsword/', 'weapons/sword/weapon_sword_glowsword.json', variant=color, over={'atk': ('weapon/sword/glowsword/', 'attack_slash')}),
            L(9, 'weapon/sword/glowsword/universal_behind/', None, variant=color, over={'atk': ('weapon/sword/glowsword/attack_slash/', 'behind')})]
def cape(color, trim=None):
    out = [L(85, 'cape/solid/fg/', 'torso/cape/cape_solid.json', 'cloth', color), L(5, 'cape/solid/bg/', None, 'cloth', color)]
    if trim:
        out.append(L(90, 'cape/trim/', 'torso/cape/cape_trim.json', 'cloth', trim, base='brown'))
    return out

SPECS = {
 # 셀레네: 달빛 정찰자. 은발 긴 머리, 남색 망토, 가죽 갑옷, 단검
 'me': dict(atk='slash', cast='spellcast', cs=64, layers=[
    body('female'), head('head/heads/human/female/', 'head/heads/human/heads_human_female.json'),
    L(20, 'legs/pants/thin/', 'legs/pants/legs_pants.json', 'cloth', 'charcoal'),
    L(25, 'feet/boots/revised/thin/', 'feet/boots/feet_boots_revised.json', 'cloth', 'black'),
    L(35, 'torso/clothes/longsleeve/longsleeve2/female/', 'torso/shirts/longsleeve/torso_clothes_longsleeve2.json', 'cloth', 'sky'),
    L(60, 'torso/armour/leather/female/', 'torso/armour/torso_armour_leather.json', 'cloth', 'navy', base='leather'),
    *cape('navy'),
    L(120, 'hair/long_straight/adult/', 'hair/long/hair_long_straight.json', 'hair', 'platinum'),
    L(140, 'weapon/sword/dagger/', 'weapons/sword/weapon_sword_dagger.json'), L(9, 'weapon/sword/dagger/behind/', None),
 ]),
 # 1장 균열집행관: 검은 판금, 그레이트헬름, 붉은 망토, 롱소드
 'b1': dict(atk='slash', cs=192, layers=[
    body('male'), head('head/heads/human/male/', 'head/heads/human/heads_human_male.json'),
    L(20, 'legs/pants/male/', 'legs/pants/legs_pants.json', 'cloth', 'black'),
    L(25, 'feet/armour/plate/male/', 'feet/feet_armour.json', 'metal', 'iron'),
    L(60, 'torso/armour/plate/male/', 'torso/armour/torso_armour_plate.json', 'metal', 'iron'),
    *cape('maroon'),
    L(130, 'hat/helmet/greathelm/male/', 'headwear/helmets/helmets/hat_helmet_greathelm.json', 'metal', 'iron'),
    *longsword(),
 ]),
}

def legs_plate(c): return L(20, 'legs/armour/plate/male/', 'legs/legs_armour.json', 'metal', c)
def feet_plate(c): return L(15, 'feet/armour/plate/male/', 'feet/feet_armour.json', 'metal', c)
def torso_plate(c): return L(60, 'torso/armour/plate/male/', 'torso/armour/torso_armour_plate.json', 'metal', c)
def arms_plate(c): return L(61, 'arms/armour/plate/male/', 'arms/arms_armour.json', 'metal', c)
def pants(c): return L(20, 'legs/pants/male/', 'legs/pants/legs_pants.json', 'cloth', c)
def tcape(c): return [L(85, 'cape/tattered/fg/', 'torso/cape/cape_tattered.json', 'cloth', c), L(5, 'cape/tattered/bg/', None, 'cloth', c)]
def helm(name, c, defn): return L(130, f'hat/helmet/{name}/', defn, 'metal', c)
HUM = ('head/heads/human/male/', 'head/heads/human/heads_human_male.json')
def club():
    return [L(140, 'weapon/blunt/club/', 'weapons/blunt/weapon_blunt_club.json', over={'atk': ('weapon/blunt/club/', 'club')}),
            L(9, 'weapon/blunt/club/background/', None, over={'atk': ('weapon/blunt/club/background/', 'club')})]
def gnarled():
    return [L(140, 'weapon/magic/gnarled/universal/', 'weapons/magic/weapon_magic_gnarled.json', variant='foreground', over={'atk': ('weapon/magic/gnarled/', 'thrust')}),
            L(9, 'weapon/magic/gnarled/universal/', None, variant='background', over={'atk': ('weapon/magic/gnarled/thrust/', 'background')})]
def crossbow():
    return [L(140, 'weapon/ranged/crossbow/foreground/', 'weapons/ranged/weapon_ranged_crossbow.json'), L(9, 'weapon/ranged/crossbow/background/', None)]
def dagger():
    return [L(140, 'weapon/sword/dagger/', 'weapons/sword/weapon_sword_dagger.json'), L(9, 'weapon/sword/dagger/behind/', None)]

SPECS.update({
 # 2장 절벽감시자: 박쥐 날개를 단 도마뱀 감시병, 사슬 갑옷, 철퇴
 'b2': dict(atk='slash', cs=160, layers=[body('male', 'dark_green'), head('head/heads/lizard/male/', 'head/heads/reptile/heads_lizard_male.json', 'dark_green'),
    pants('forest'), L(50, 'torso/chainmail/male/', 'torso/torso_chainmail.json', 'metal', 'iron'),
    L(60, 'torso/armour/leather/male/', 'torso/armour/torso_armour_leather.json', 'cloth', 'forest', base='leather'),
    L(105, 'body/wings/bat/lizard/adult/fg/', 'body/lizard/wings_lizard_bat.json', 'body', 'dark_green'), L(5, 'body/wings/bat/lizard/adult/bg/', None, 'body', 'dark_green'),
    *mace()]),
 # 3장 잿빛 포식자: 잿빛 털의 황소 머리 짐승, 몽둥이
 'b3': dict(atk='slash', cs=160, layers=[body('male', 'fur_grey'), head('head/heads/wartotaur/adult/', 'head/heads/beast/heads_wartotaur.json', 'fur_grey'),
    pants('charcoal'), L(65, 'shoulders/bauldron/male/', 'arms/bauldron.json', 'cloth', 'black'), *club()]),
 # 4장 봉인 수문장: 금빛 판금 기사, 흰 망토, 롱소드
 'b4': dict(atk='slash', cs=160, layers=[body('male'), head(*HUM), legs_plate('gold'), feet_plate('gold'), torso_plate('gold'), arms_plate('gold'),
    *cape('white'), helm('armet/adult', 'gold', 'headwear/helmets/helmets/hat_helmet_armet.json'), *longsword()]),
 # 5장 전선사령관: 뿔 달린 흡혈귀 지휘관, 흑철 판금, 검붉은 망토, 붉은 광선검
 'b5': dict(atk='slash', cs=160, layers=[body('male', 'light'), head('head/heads/vampire/adult/', 'head/heads/undead/heads_vampire.json', 'light'),
    legs_plate('iron'), feet_plate('iron'), torso_plate('iron'), arms_plate('iron'), *tcape('maroon'),
    L(139, 'hat/accessory/horns_upward/fg/adult/', 'headwear/helmets/accessories/hat_accessory_horns_upward.json', 'metal', 'iron'),
    L(95, 'hat/accessory/horns_upward/bg/adult/', None, 'metal', 'iron'), *glowsword('red')]),
 # 1-10 파쇄 방패대장 / 1-20 집행병 대장
 'm11': dict(atk='slash', cs=160, layers=[body('male'), head(*HUM), pants('bluegray'), L(50, 'torso/chainmail/male/', 'torso/torso_chainmail.json', 'metal', 'steel'),
    L(60, 'shoulders/pauldrons/male/', 'arms/shoulders/shoulders_pauldrons.json', 'cloth', 'slate'), helm('kettle/adult', 'steel', 'headwear/helmets/helmets/hat_helmet_kettle.json'), *mace()]),
 'm12': dict(atk='slash', cs=160, layers=[body('male', 'olive'), head('head/heads/orc/male/', 'head/heads/fantasy/heads_orc_male.json', 'olive'), pants('maroon'),
    L(35, 'torso/clothes/longsleeve/longsleeve2/male/', 'torso/shirts/longsleeve/torso_clothes_longsleeve2.json', 'cloth', 'red'),
    L(139, 'hat/accessory/horns_upward/fg/adult/', 'headwear/helmets/accessories/hat_accessory_horns_upward.json', 'metal', 'iron'), L(95, 'hat/accessory/horns_upward/bg/adult/', None, 'metal', 'iron'),
    *longsword()]),
 # 2-10 추적자 우두머리 / 2-20 수문병 대장
 'm21': dict(atk='slash', cs=64, layers=[body('male'), head(*HUM), pants('black'), L(60, 'torso/armour/leather/male/', 'torso/armour/torso_armour_leather.json', 'cloth', 'black', base='leather'),
    L(130, 'hat/cloth/hood/adult/', 'headwear/coverings/hoods/hat_hood_cloth.json', 'cloth', 'charcoal'), *tcape('charcoal'), *dagger()]),
 'm22': dict(atk='slash', cs=160, layers=[body('male'), head(*HUM), legs_plate('steel'), feet_plate('steel'), torso_plate('steel'), arms_plate('steel'),
    helm('sugarloaf/male', 'steel', 'headwear/helmets/helmets/hat_helmet_sugarloaf.json'), *mace()]),
 # 3-10 포자 군락왕 / 3-20 고사목 수호왕
 'm31': dict(atk='thrust', cs=160, layers=[L(10, 'body/bodies/zombie/', 'body/special/body_zombie.json'), head('head/heads/frankenstein/adult/', 'head/heads/undead/heads_frankenstein.json', 'pale_green'),
    *tcape('forest'), *gnarled()]),
 'm32': dict(atk='slash', cs=160, layers=[body('male', 'olive'), head('head/heads/troll/adult/', 'head/heads/fantasy/heads_troll.json', 'olive'), pants('walnut'),
    L(65, 'shoulders/bauldron/male/', 'arms/bauldron.json', 'cloth', 'leather'), *club()]),
 # 4-10 봉인 궁수장 / 4-20 봉인기사단장
 'm41': dict(atk='thrust', cs=64, layers=[L(10, 'body/bodies/skeleton/', 'body/special/body_skeleton.json'), L(100, 'head/heads/skeleton/adult/', 'head/heads/undead/heads_skeleton.json'),
    helm('legion/adult', 'bronze', 'headwear/helmets/helmets/hat_helmet_legion.json'), *crossbow()]),
 'm42': dict(atk='slash', cs=160, layers=[body('male'), head(*HUM), legs_plate('silver'), feet_plate('silver'), torso_plate('silver'), arms_plate('silver'),
    helm('armet/adult', 'silver', 'headwear/helmets/helmets/hat_helmet_armet.json'), L(139, 'hat/accessory/plumage/adult/', 'headwear/helmets/accessories/hat_accessory_plumage.json', 'cloth', 'white'),
    *cape('navy'), *longsword()]),
 # 5-10 균열창병 대장 / 5-20 집행기사 선봉장
 'm51': dict(atk='slash', cs=160, layers=[body('male', 'bronze'), head(*HUM, color='bronze'), L(20, 'legs/skirts/legion/male/', 'legs/skirts/legs_skirts_legion.json', 'cloth', 'red'),
    L(60, 'torso/armour/legion/male/', 'torso/armour/torso_armour_legion.json', 'metal', 'bronze'), L(61, 'shoulders/legion/male/', 'arms/shoulders/shoulders_legion.json', 'metal', 'bronze'),
    helm('legion/adult', 'bronze', 'headwear/helmets/helmets/hat_helmet_legion.json'), *mace()]),
 'm52': dict(atk='slash', cs=160, layers=[body('male', 'bronze'), head('head/heads/orc/male/', 'head/heads/fantasy/heads_orc_male.json', 'bronze'),
    legs_plate('iron'), feet_plate('iron'), torso_plate('iron'), arms_plate('iron'), *tcape('red'),
    L(139, 'hat/accessory/horns_upward/fg/adult/', 'headwear/helmets/accessories/hat_accessory_horns_upward.json', 'metal', 'iron'), L(95, 'hat/accessory/horns_upward/bg/adult/', None, 'metal', 'iron'),
    *glowsword('blue')]),
})
SPECS['b1']['cs'] = 160
SPECS['b1']['layers'] += [legs_plate('iron'), arms_plate('iron')]
SPECS['me']['layers'][-4] = L(120, 'hair/long_straight/adult/', 'hair/long/hair_long_straight.json', 'hair', 'white')
