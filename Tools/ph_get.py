# Fetch CC0 assets from Poly Haven: textures -> Assets/Gloam/Art/Tex/<id>/, models -> Tools/dl/models/<id>/
import json,urllib.request,os,sys,concurrent.futures as cf
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); UA={'User-Agent':'GloamreachGame/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
def save(u,p):
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p),exist_ok=True); d=get(u); open(p+'.part','wb').write(d); os.rename(p+'.part',p)
TEX={'snow_field_aerial':'4k','snow_02':'2k','snow_03':'2k','rock_face_03':'4k','cliff_side':'4k','dark_rock_02':'2k','forrest_ground_01':'2k','brown_mud_leaves_01':'2k','winter_leaves':'2k','rocky_trail':'2k','burned_ground_01':'2k','gravel_floor_02':'2k','aerial_grass_rock':'2k',
 'medieval_blocks_02':'2k','medieval_blocks_05':'2k','castle_wall_slates':'2k','stone_tiles_03':'2k','monastery_stone_floor':'2k','rough_block_wall':'2k','medieval_wood':'2k','worn_planks':'2k','bark_brown_02':'2k','pine_bark':'2k',
 'rusty_metal_02':'2k','metal_plate':'2k','rust_coarse_01':'2k','brown_leather':'2k','fabric_leather_02':'2k','rough_linen':'2k','hessian_230':'2k','wool_boucle':'2k','velour_velvet':'2k','curly_teddy_natural':'2k','poly_wool_herringbone':'2k','marble_cliff_01':'2k','rock_boulder_cracked':'2k','mossy_rock':'2k'}
MOD=['boulder_01','rock_07','rock_09','rock_face_01','rock_face_02','rock_moss_set_01','rock_moss_set_02','stone_01','namaqualand_cliff_02','namaqualand_boulder_04','coastal_cliff_01','fir_sapling','fir_tree_01','fern_02','dead_tree_trunk','dead_tree_trunk_02','tree_stump_01','tree_stump_02','pine_roots','dry_branches_medium_01','shrub_03','shrub_04','grass_medium_01','kite_shield','ornate_medieval_mace','ornate_medieval_dagger','wooden_axe_03','treasure_chest','wooden_barrels_01','wine_barrel_01','wooden_crate_01','wooden_crate_02','wooden_bucket_01','wooden_lantern_01','stone_fire_pit','gothic_statue','horse_statue_01','ceramic_vase_03','planter_pot_clay','brass_candleholders','moss_01','island_tree_02']
def tex(i):
    n,res=i; f=json.loads(get('https://api.polyhaven.com/files/'+n))
    for k,s in (('Diffuse','albedo'),('nor_gl','normal'),('arm','arm'),('Displacement','height')):
        if k not in f: continue
        r=f[k].get(res) or f[k].get('2k'); fm='jpg' if 'jpg' in r else 'png'
        save(r[fm]['url'],f'{ROOT}/Assets/Gloam/Art/Tex/{n}/{n}_{s}.{fm}')
    return n
def mod(n):
    f=json.loads(get('https://api.polyhaven.com/files/'+n)); r=f['blend'].get('2k') or f['blend'].get('1k') or list(f['blend'].values())[0]; b=r['blend']; d=f'{ROOT}/Tools/dl/models/{n}'
    save(b['url'],f'{d}/{n}.blend')
    for k,v in b.get('include',{}).items(): save(v['url'],os.path.join(d,k))
    return n
with cf.ThreadPoolExecutor(8) as ex:
    fs={ex.submit(tex,i):i[0] for i in TEX.items()}; fs.update({ex.submit(mod,n):n for n in MOD})
    for q in cf.as_completed(fs):
        try: q.result(); print('ok',fs[q],flush=True)
        except Exception as e: print('FAIL',fs[q],repr(e)[:160],flush=True)
print('DONE',flush=True)
