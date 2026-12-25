"""id -> (folder, Traditional-Chinese title, loop, kind, partner)"""
REG = dict(highway='折旗古道', marsh='沉鐘沼', crystal='紫晶裂谷', factory='不熄爐', metropolis='白塔廢都', facility='深閘')
C = {}
def m(i, t, loop=True, partner=None, folder='music'): C[i] = dict(folder=folder, title=t, loop=loop, partner=partner or [])
m('title', '標題：乾涸之井'); m('prologue', '序章')
V = ['village_0', 'village_1', 'village_2']
for i, t in zip(V, ('村莊・乾涸', '村莊・細流', '村莊・水歸')): m(i, t, partner=[x for x in V if x != i])
m('guild', '公會')
for k, t in REG.items(): m(k+'_explore', t+'・探索', partner=[k+'_combat']); m(k+'_combat', t+'・戰鬥', partner=[k+'_explore'])
m('boss_1', '頭目・第一階段', partner=['boss_2']); m('boss_2', '頭目・第二階段', partner=['boss_1']); m('ending', '終章：水閘開啟', loop=False)
for i, t in dict(sting_death='死亡', sting_return='平安歸村', sting_boss_intro='頭目登場', sting_boss_felled='頭目倒下', sting_contract='契約完成', sting_discovery='發現', sting_stance_break='架勢崩解', sting_region='進入區域').items(): m(i, t, False, folder='stingers')
for i, t in dict(amb_wind_road='古道之風', amb_marsh='沼澤', amb_crystal='水晶', amb_furnace='熔爐', amb_city_wind='廢都之風', amb_deep_water='深水', amb_village='村莊').items(): m(i, t, folder='ambience')
SFX = 'sword_swing sword_hit_flesh sword_hit_armor hammer_swing hammer_hit crossbow handgonne coil acid mortar dodge player_hurt knockdown getup drink stance_break critical step_stone step_mud step_metal beast_growl beast_death ui_move ui_confirm ui_paper pickup gate'.split()
for s in SFX:
    for v in (1, 2, 3): m(f'sfx_{s}_{v}', s, False, folder='sfx')
